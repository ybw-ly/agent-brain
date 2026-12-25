#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""视频工作台（video-studio）命令行封装。

把 <WORKSPACE>\\agentworkplace1\\video-studio 的能力暴露给 Agent：
下载网页视频 / 提取音频 / 拆帧 / 带时间戳转写 / 台词↔帧匹配 / 本地识图。

用法示例：
    C:\\py\\python.exe video_studio.py doctor
    C:\\py\\python.exe video_studio.py new 项目名
    C:\\py\\python.exe video_studio.py download 项目名 "https://..." --proxy http://127.0.0.1:7897
    C:\\py\\python.exe video_studio.py prepare 项目名 --fps 1 --width 960
    C:\\py\\python.exe video_studio.py transcribe 项目名 --model base --language zh
    C:\\py\\python.exe video_studio.py match 项目名 --fps 1
    C:\\py\\python.exe video_studio.py manifest 项目名 --json
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

STUDIO_DIR = Path(os.environ.get("VIDEO_STUDIO_HOME", r"<WORKSPACE>\agentworkplace1\video-studio"))
if not STUDIO_DIR.is_dir():
    sys.exit(f"找不到视频工作台目录：{STUDIO_DIR}")

sys.path.insert(0, str(STUDIO_DIR))

import config as studio_config  # noqa: E402
import downloader  # noqa: E402
import ffmpeg_utils  # noqa: E402
import library  # noqa: E402
import transcriber  # noqa: E402
import vision  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


def _err(msg):
    print(msg, file=sys.stderr, flush=True)


def _apply_root(root: str | None):
    """覆盖素材库根目录。config 与 library 各持一份 MEDIA_ROOT，必须都改。"""
    if root:
        root = os.path.expandvars(os.path.expanduser(root))
    else:
        root = os.environ.get("VIDEO_MEDIA_ROOT") or studio_config.MEDIA_ROOT
    studio_config.MEDIA_ROOT = root
    library.MEDIA_ROOT = root
    return Path(root)


def _project_paths(root: Path, project: str):
    lib_root = library.project_dir(project)  # 会创建 video/audio/frames/transcript/matched
    return {
        "root": str(root),
        "project_dir": lib_root,
        "video_dir": os.path.join(lib_root, "video"),
        "audio_dir": os.path.join(lib_root, "audio"),
        "frames_dir": os.path.join(lib_root, "frames"),
        "transcript_dir": os.path.join(lib_root, "transcript"),
        "matched_dir": os.path.join(lib_root, "matched"),
    }


def _videos_in(video_dir: str):
    p = Path(video_dir)
    if not p.is_dir():
        return []
    return sorted(
        (f for f in p.iterdir()
         if f.is_file() and f.suffix.lower() in studio_config.VIDEO_EXTS),
        key=lambda f: f.stat().st_mtime,
        reverse=True,
    )


def _pick_video(paths, explicit=None):
    if explicit:
        p = Path(os.path.expandvars(explicit))
        if not p.is_absolute():
            cand = Path(paths["project_dir"]) / explicit
            p = cand if cand.exists() else Path(paths["video_dir"]) / explicit
        if not p.is_file():
            sys.exit(f"视频不存在：{p}")
        return str(p)
    vids = _videos_in(paths["video_dir"])
    if not vids:
        sys.exit(f"{paths['video_dir']} 里没有视频；先 download，或用 --video 指定。")
    return str(vids[0])


def _newest_file(directory: str, suffix: str):
    p = Path(directory)
    if not p.is_dir():
        return None
    files = [f for f in p.iterdir() if f.is_file() and f.suffix.lower() == suffix]
    if not files:
        return None
    return str(max(files, key=lambda f: f.stat().st_mtime))


def _download_progress(d):
    pct = d.get("percent") or 0
    key = "_dl_last"
    last = getattr(_download_progress, key, -100)
    if pct >= 100 or pct - last >= 10:
        setattr(_download_progress, key, pct)
        _err(f"  下载 {pct:.0f}%")


def _transcribe_progress(percent):
    key = "_tr_last"
    last = getattr(_transcribe_progress, key, -100)
    if percent >= 100 or percent - last >= 10:
        setattr(_transcribe_progress, key, percent)
        _err(f"  转写 {percent}%")


def _parse_indices(spec: str):
    """'1,3,5-10' -> [1,3,5,6,7,8,9,10]"""
    out = []
    for part in spec.replace(" ", "").split(","):
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    seen, uniq = set(), []
    for i in out:
        if i > 0 and i not in seen:
            seen.add(i)
            uniq.append(i)
    return uniq


def _frame_paths(frames_dir: str, indexes):
    return [os.path.join(frames_dir, f"frame_{i:06d}.jpg") for i in indexes]


def emit(obj, as_json):
    if as_json:
        print(json.dumps(obj, ensure_ascii=False, indent=2))
    else:
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                print(f"{k}: {json.dumps(v, ensure_ascii=False)}")
            else:
                print(f"{k}: {v}")


# ---------------- 子命令 ----------------

def cmd_doctor(args):
    checks = {
        "studio_dir": str(STUDIO_DIR),
        "studio_exists": STUDIO_DIR.is_dir(),
        "media_root": studio_config.MEDIA_ROOT,
        "media_root_exists": os.path.isdir(studio_config.MEDIA_ROOT),
        "python": sys.executable,
        "ffmpeg": None,
        "yt_dlp": None,
        "faster_whisper": None,
        "torch_cuda": None,
        "ctranslate2_cuda_devices": None,
        "ollama": None,
    }
    try:
        checks["ffmpeg"] = studio_config.get_ffmpeg_path()
    except Exception as e:
        checks["ffmpeg"] = f"error: {e}"
    try:
        import yt_dlp
        checks["yt_dlp"] = getattr(getattr(yt_dlp, "version", None), "__version__", "ok")
    except Exception as e:
        checks["yt_dlp"] = f"error: {e}"
    try:
        import faster_whisper  # noqa: F401
        checks["faster_whisper"] = "ok"
    except Exception as e:
        checks["faster_whisper"] = f"error: {e}"
    try:
        import torch
        checks["torch_cuda"] = bool(torch.cuda.is_available())
    except Exception as e:
        checks["torch_cuda"] = f"error: {e}"
    try:
        import ctranslate2
        checks["ctranslate2_cuda_devices"] = ctranslate2.get_cuda_device_count()
    except Exception as e:
        checks["ctranslate2_cuda_devices"] = f"error: {e}"
    checks["ollama"] = vision.ollama_available()
    emit(checks, args.json)


def cmd_projects(args):
    root = Path(studio_config.MEDIA_ROOT)
    items = []
    if root.is_dir():
        for d in sorted(root.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
            if not d.is_dir():
                continue
            n_frames = len(list((d / "frames").glob("frame_*.jpg"))) if (d / "frames").is_dir() else 0
            items.append({
                "project": d.name,
                "path": str(d),
                "videos": [v.name for v in _videos_in(str(d / "video"))],
                "frames": n_frames,
                "has_audio": (d / "audio" / "audio.wav").exists(),
                "has_transcript": (d / "transcript" / "transcript.json").exists(),
                "has_match": (d / "matched" / "match.json").exists(),
            })
    emit({"root": str(root), "projects": items}, args.json)


def cmd_new(args):
    paths = _project_paths(Path(studio_config.MEDIA_ROOT), args.project)
    emit({"ok": True, "project": args.project, **paths}, args.json)


def cmd_download(args):
    paths = _project_paths(Path(studio_config.MEDIA_ROOT), args.project)
    t0 = time.time()
    ok, path, msg = downloader.fetch_video(
        args.url,
        paths["video_dir"],
        progress_cb=_download_progress,
        log_cb=_err,
        proxy=args.proxy,
        cookiefile=args.cookies,
        force_generic=args.generic,
        impersonate=args.impersonate,
    )
    if not ok:
        _err("下载失败：\n" + msg)
        sys.exit(1)
    emit({
        "ok": True,
        "project": args.project,
        "video": path,
        "seconds": round(time.time() - t0, 1),
    }, args.json)


def cmd_audio(args):
    paths = _project_paths(Path(studio_config.MEDIA_ROOT), args.project)
    video = _pick_video(paths, args.video)
    out = os.path.join(paths["audio_dir"], "audio.wav")
    ok, msg = ffmpeg_utils.extract_audio(video, out, log_cb=_err)
    if not ok:
        _err("提取音频失败：\n" + msg)
        sys.exit(1)
    emit({"ok": True, "project": args.project, "video": video, "audio": out}, args.json)


def cmd_frames(args):
    paths = _project_paths(Path(studio_config.MEDIA_ROOT), args.project)
    video = _pick_video(paths, args.video)
    ok, count, msg = ffmpeg_utils.extract_frames(
        video, paths["frames_dir"], fps=args.fps, max_width=args.width, log_cb=_err)
    if not ok:
        _err("拆帧失败：\n" + msg)
        sys.exit(1)
    emit({
        "ok": True,
        "project": args.project,
        "video": video,
        "frames_dir": paths["frames_dir"],
        "fps": args.fps,
        "max_width": args.width,
        "count": count,
    }, args.json)


def cmd_prepare(args):
    paths = _project_paths(Path(studio_config.MEDIA_ROOT), args.project)
    video = _pick_video(paths, args.video)
    audio = os.path.join(paths["audio_dir"], "audio.wav")
    ok_a, msg_a = ffmpeg_utils.extract_audio(video, audio, log_cb=_err)
    ok_f, count, msg_f = ffmpeg_utils.extract_frames(
        video, paths["frames_dir"], fps=args.fps, max_width=args.width, log_cb=_err)
    result = {
        "ok": ok_a and ok_f,
        "project": args.project,
        "video": video,
        "audio": audio if ok_a else None,
        "audio_error": None if ok_a else msg_a,
        "frames_dir": paths["frames_dir"],
        "frames": count if ok_f else 0,
        "frames_error": None if ok_f else msg_f,
        "fps": args.fps,
        "max_width": args.width,
    }
    emit(result, args.json)
    if not result["ok"]:
        sys.exit(1)


def cmd_transcribe(args):
    paths = _project_paths(Path(studio_config.MEDIA_ROOT), args.project)
    audio = args.audio or os.path.join(paths["audio_dir"], "audio.wav")
    if not os.path.isfile(audio):
        sys.exit(f"音频不存在：{audio}；先运行 audio 或 prepare。")
    out = args.out or os.path.join(paths["transcript_dir"], "transcript.json")
    t0 = time.time()
    segs = transcriber.transcribe(
        audio,
        out_json=out,
        progress_cb=_transcribe_progress,
        model=args.model,
        device=args.device,
        language=args.language,
    )
    emit({
        "ok": True,
        "project": args.project,
        "audio": audio,
        "transcript": out,
        "segments": len(segs),
        "model": args.model,
        "language": args.language or "auto",
        "seconds": round(time.time() - t0, 1),
    }, args.json)


def _load_segments(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data.get("segments", data if isinstance(data, list) else [])


def cmd_match(args):
    paths = _project_paths(Path(studio_config.MEDIA_ROOT), args.project)
    tp = args.transcript or os.path.join(paths["transcript_dir"], "transcript.json")
    if not os.path.isfile(tp):
        sys.exit(f"转写结果不存在：{tp}；先运行 transcribe。")
    segments = _load_segments(tp)
    matched = library.match_segments_to_frames(segments, args.fps, args.tolerance)
    library.save_matched(args.project, matched, args.fps)
    out = os.path.join(paths["matched_dir"], "match.json")
    emit({
        "ok": True,
        "project": args.project,
        "transcript": tp,
        "match": out,
        "entries": len(matched),
        "fps": args.fps,
        "tolerance": args.tolerance,
    }, args.json)


def cmd_describe(args):
    paths = _project_paths(Path(studio_config.MEDIA_ROOT), args.project)
    idx = _parse_indices(args.frames)
    files = _frame_paths(paths["frames_dir"], idx)
    missing = [p for p in files if not os.path.isfile(p)]
    files = [p for p in files if os.path.isfile(p)]
    if not files:
        sys.exit(f"没有可用帧；先 frames。缺失：{missing[:5]}")
    out = vision.describe_many(files, prompt=args.prompt, log_cb=_err)
    emit({
        "ok": True,
        "project": args.project,
        "model": vision.DEFAULT_MODEL,
        "descriptions": {Path(k).name: v for k, v in out.items()},
        "missing": [Path(p).name for p in missing],
    }, args.json)


def cmd_export(args):
    paths = _project_paths(Path(studio_config.MEDIA_ROOT), args.project)
    idx = _parse_indices(args.frames)
    dest = args.dest or os.path.join(paths["project_dir"], "export")
    n = library.export_frames(args.project, idx, dest)
    emit({
        "ok": n == len(idx),
        "project": args.project,
        "dest": dest,
        "requested": len(idx),
        "copied": n,
    }, args.json)


def cmd_manifest(args):
    paths = _project_paths(Path(studio_config.MEDIA_ROOT), args.project)
    frames = sorted((Path(paths["frames_dir"]).glob("frame_*.jpg")) if Path(paths["frames_dir"]).is_dir() else [])
    transcript = os.path.join(paths["transcript_dir"], "transcript.json")
    match = os.path.join(paths["matched_dir"], "match.json")
    info = {
        "project": args.project,
        "project_dir": paths["project_dir"],
        "videos": [str(v) for v in _videos_in(paths["video_dir"])],
        "audio": os.path.join(paths["audio_dir"], "audio.wav") if os.path.isfile(os.path.join(paths["audio_dir"], "audio.wav")) else None,
        "frames_count": len(frames),
        "frames_first": str(frames[0]) if frames else None,
        "frames_last": str(frames[-1]) if frames else None,
        "transcript": transcript if os.path.isfile(transcript) else None,
        "matched": match if os.path.isfile(match) else None,
    }
    if info["transcript"]:
        try:
            info["segments"] = len(_load_segments(info["transcript"]))
        except Exception:
            info["segments"] = None
    emit(info, args.json)


def main():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", help="素材库根目录（默认 <DRIVE>\\01-Media\\G-视频素材库 或 VIDEO_MEDIA_ROOT）")
    common.add_argument("--json", action="store_true", help="只输出 JSON")

    ap = argparse.ArgumentParser(description="视频工作台 CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("doctor", help="检查依赖/GPU/Ollama", parents=[common])
    p.set_defaults(func=cmd_doctor)

    p = sub.add_parser("projects", help="列出素材库项目", parents=[common])
    p.set_defaults(func=cmd_projects)

    p = sub.add_parser("new", help="创建项目目录", parents=[common])
    p.add_argument("project")
    p.set_defaults(func=cmd_new)

    p = sub.add_parser("download", help="用 yt-dlp 下载网页视频", parents=[common])
    p.add_argument("project")
    p.add_argument("url")
    p.add_argument("--proxy")
    p.add_argument("--cookies", help="Netscape cookies.txt")
    p.add_argument("--generic", action="store_true", help="跳过站点 extractor")
    p.add_argument("--impersonate", help="如 chrome；需 curl_cffi")
    p.set_defaults(func=cmd_download)

    p = sub.add_parser("audio", help="提取 16kHz 单声道 wav", parents=[common])
    p.add_argument("project")
    p.add_argument("--video")
    p.set_defaults(func=cmd_audio)

    p = sub.add_parser("frames", help="按 fps 拆帧", parents=[common])
    p.add_argument("project")
    p.add_argument("--video")
    p.add_argument("--fps", type=float, default=studio_config.DEFAULT_FPS)
    p.add_argument("--width", type=int, default=studio_config.DEFAULT_FRAME_WIDTH,
                   help="帧图最长边，0=原始分辨率")
    p.set_defaults(func=cmd_frames)

    p = sub.add_parser("prepare", help="提取音频 + 拆帧", parents=[common])
    p.add_argument("project")
    p.add_argument("--video")
    p.add_argument("--fps", type=float, default=studio_config.DEFAULT_FPS)
    p.add_argument("--width", type=int, default=studio_config.DEFAULT_FRAME_WIDTH)
    p.set_defaults(func=cmd_prepare)

    p = sub.add_parser("transcribe", help="faster-whisper 带时间戳转写", parents=[common])
    p.add_argument("project")
    p.add_argument("--audio")
    p.add_argument("--out")
    p.add_argument("--model", default=studio_config.WHISPER_MODEL,
                   choices=["tiny", "base", "small", "medium", "large-v3"])
    p.add_argument("--device", default=studio_config.WHISPER_DEVICE,
                   choices=["auto", "cuda", "cpu"])
    p.add_argument("--language", help="auto 留空；zh/en/ja/ko...")
    p.set_defaults(func=cmd_transcribe)

    p = sub.add_parser("match", help="台词↔帧匹配", parents=[common])
    p.add_argument("project")
    p.add_argument("--transcript")
    p.add_argument("--fps", type=float, default=studio_config.DEFAULT_FPS)
    p.add_argument("--tolerance", type=float, default=studio_config.FRAME_MATCH_TOLERANCE)
    p.set_defaults(func=cmd_match)

    p = sub.add_parser("describe", help="本地 qwen3-vl 描述指定帧", parents=[common])
    p.add_argument("project")
    p.add_argument("--frames", required=True, help="如 1,3,5-10")
    p.add_argument("--prompt")
    p.set_defaults(func=cmd_describe)

    p = sub.add_parser("export", help="把指定帧复制到目录", parents=[common])
    p.add_argument("project")
    p.add_argument("--frames", required=True)
    p.add_argument("--dest")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("manifest", help="汇总项目产物", parents=[common])
    p.add_argument("project")
    p.set_defaults(func=cmd_manifest)

    args = ap.parse_args()
    _apply_root(args.root)
    args.func(args)


if __name__ == "__main__":
    main()
