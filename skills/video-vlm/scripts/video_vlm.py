# -*- coding: utf-8 -*-
"""视频理解 —— 用 OpenCV 抽帧，交给本地 Ollama qwen3-vl:8b 逐段理解并合成时间轴摘要。

本机没有 ffmpeg，故走 OpenCV（cv2）。全程本地，视频不出本机。

用法：
  C:\\py\\python.exe video_vlm.py <视频路径> [--interval 5] [--max-frames 48]
                                  [--batch 6] [--mode summary|ocr] [--prompt "..."]
                                  [--max-width 1280] [--out 输出.md]

  --interval   每隔多少秒抽一帧（默认 5）
  --max-frames 最多抽多少帧（默认 48，防止超长视频爆上下文）
  --batch      每次调用送几帧（默认 6）
  --mode       summary=概述发生了什么（默认）；ocr=逐段抄录画面文字
  --prompt     自定义提问（覆盖 mode 的默认问题；用于分段的提问）

输出：逐段摘要 + 最终时间轴总结，打印到 stdout（UTF-8）。
"""
import sys, os, json, base64, shutil, argparse, tempfile, urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def _ascii_safe(path):
    """cv2 在 Windows 上对非 ASCII 路径不稳，遇到中文路径时复制到临时 ASCII 路径。"""
    try:
        path.encode("ascii")
        return path, None
    except UnicodeEncodeError:
        tmp = os.path.join(tempfile.gettempdir(), "vv_" + str(abs(hash(path)))[:8] + os.path.splitext(path)[1])
        shutil.copy2(path, tmp)
        return tmp, tmp


def call_chat(server, model, content, images=None, timeout=300, keep_alive="10m"):
    payload = {"model": model, "stream": False, "think": False,
               "keep_alive": keep_alive,
               "messages": [{"role": "user", "content": content}]}
    if images:
        payload["messages"][0]["images"] = images
    req = urllib.request.Request(server.rstrip("/") + "/api/chat",
                                 data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.loads(r.read().decode("utf-8"))
    return (d.get("message", {}) or {}).get("content", "")


def mmss(s):
    return f"{int(s)//60:02d}:{int(s)%60:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--interval", type=float, default=5.0)
    ap.add_argument("--max-frames", type=int, default=48)
    ap.add_argument("--batch", type=int, default=6)
    ap.add_argument("--mode", default="summary", choices=["summary", "ocr"])
    ap.add_argument("--prompt", default="")
    ap.add_argument("--max-width", type=int, default=1280)
    ap.add_argument("--model", default="qwen3-vl:8b")
    ap.add_argument("--server", default="http://127.0.0.1:11434")
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    if not os.path.isfile(a.video):
        print(f"✗ 找不到视频：{a.video}", file=sys.stderr); sys.exit(2)
    try:
        import cv2
    except Exception as e:
        print(f"✗ 需要 opencv(cv2)：{e}", file=sys.stderr); sys.exit(2)

    vpath, tmp = _ascii_safe(a.video)
    cap = cv2.VideoCapture(vpath)
    if not cap.isOpened():
        print("✗ 打不开视频（格式不支持？）", file=sys.stderr); sys.exit(2)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    dur = total / fps if fps else 0
    step = max(1, int(round(a.interval * fps)))

    frames = []   # (秒, base64 jpg)
    idx = 0
    while True:
        ok = cap.grab()
        if not ok:
            break
        if idx % step == 0 and len(frames) < a.max_frames:
            ok, frame = cap.retrieve()
            if ok and frame is not None:
                h, w = frame.shape[:2]
                if w > a.max_width:
                    frame = cv2.resize(frame, (a.max_width, int(h * a.max_width / w)))
                ok2, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                if ok2:
                    frames.append((idx / fps, base64.b64encode(buf.tobytes()).decode("ascii")))
        idx += 1
    cap.release()
    if tmp:
        try: os.remove(tmp)
        except Exception: pass
    if not frames:
        print("✗ 没能抽出任何帧", file=sys.stderr); sys.exit(1)

    print(f"# 视频理解：{os.path.basename(a.video)}", flush=True)
    print(f"时长 {mmss(dur)} · 约 {fps:.0f}fps · 抽帧 {len(frames)} 张（每 {a.interval:g}s）\n", flush=True)

    q = a.prompt or ("这是视频中的连续若干帧，请概述这一段发生了什么（若有可见文字，请一并抄录）。"
                     if a.mode == "summary" else
                     "这是视频中的连续若干帧，请逐帧抄录画面里出现的所有文字（字幕/标语/界面文字）。")
    segs = []
    for i in range(0, len(frames), a.batch):
        grp = frames[i:i + a.batch]
        t0, t1 = grp[0][0], grp[-1][0]
        imgs = [g[1] for g in grp]
        try:
            txt = call_chat(a.server, a.model,
                            f"时间范围约 {mmss(t0)}–{mmss(t1)}。{q}", images=imgs)
        except Exception as e:
            txt = f"(该段调用失败：{type(e).__name__}: {e})"
        segs.append((t0, t1, txt.strip()))
        print(f"## [{mmss(t0)} – {mmss(t1)}]\n{txt.strip()}\n", flush=True)

    # 合成时间轴总摘要（纯文本，不再送图）
    joined = "\n".join(f"[{mmss(t0)}-{mmss(t1)}] {t}" for t0, t1, t in segs)
    try:
        final = call_chat(a.server, a.model,
                          "下面是一段视频按时序的分段记录。请把它整理成一份带时间轴的总结"
                          "（按时间顺序、保留关键时间点、有文字内容则保留要点），只输出总结：\n\n" + joined)
        print("---\n## 时间轴总结\n" + final.strip())
        body = "\n".join(f"## [{mmss(t0)} – {mmss(t1)}]\n{t}\n" for t0, t1, t in segs) + \
               "\n---\n## 时间轴总结\n" + final.strip()
    except Exception as e:
        print(f"（总摘要失败：{e}）")
        body = joined

    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(f"# 视频理解：{os.path.basename(a.video)}\n\n" + body + "\n")


if __name__ == "__main__":
    main()
