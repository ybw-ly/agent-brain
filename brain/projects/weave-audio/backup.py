# -*- coding: utf-8 -*-
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STAMP = datetime.now().strftime("%Y%m%d-%H%M%S")
DEST = ROOT / STAMP
TEXT_SUFFIXES = {
    ".py", ".ts", ".tsx", ".js", ".cjs", ".json", ".md", ".txt", ".html",
    ".css", ".toml", ".ps1", ".vbs", ".bat", ".gitignore",
}
SKIP_DIRS = {".git", "node_modules", "dist", "__pycache__", ".trash", ".backup"}
SECRET_PARTS = (
    "password", "secret", "cookie", "token", "api_key", "apikey", "private",
    "email", "admin", "_newproxy", "pending", "web_password", "访问密码", "外网访问",
)
manifest = []
skipped = []


def safe_audio_file(path: Path) -> bool:
    lower = path.name.lower()
    if lower in {"briefing.local.json", "tunnel.json", "secret.txt"}:
        return False
    if any(part in lower for part in SECRET_PARTS):
        return False
    if "web_auth" in path.parts and path.suffix.lower() == ".txt":
        return False
    return True


def copy_tree(source: Path, target: Path, *, audio=False, allowed_names=None,
              cache_tests=False) -> None:
    source = source.resolve()
    for current, dirs, files in os.walk(source):
        current_path = Path(current)
        kept_dirs = []
        for name in dirs:
            rel_dir = current_path / name
            if name in SKIP_DIRS or name.startswith("_backup"):
                skipped.append({"path": str(rel_dir), "reason": "generated_or_old_backup"})
            elif audio and name in {"cache", "data"}:
                skipped.append({"path": str(rel_dir), "reason": "handled_separately"})
            elif cache_tests:
                skipped.append({"path": str(rel_dir), "reason": "cache_content"})
            elif name in {"output", "导出", "reports", "oauth2-proxy", "tools"}:
                skipped.append({"path": str(rel_dir), "reason": "runtime_or_private_output"})
            else:
                kept_dirs.append(name)
        dirs[:] = kept_dirs
        for name in files:
            src = current_path / name
            rel = src.relative_to(source)
            if allowed_names is not None and name not in allowed_names:
                continue
            if cache_tests and not (name.startswith("_") and name.endswith(".py")):
                continue
            if audio and not safe_audio_file(src):
                skipped.append({"path": str(src.relative_to(source)), "reason": "credential_or_private_config"})
                continue
            if name not in TEXT_SUFFIXES and src.suffix.lower() not in TEXT_SUFFIXES:
                skipped.append({"path": str(src), "reason": "binary_or_non_text"})
                continue
            data = src.read_bytes()
            dst = target / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            manifest.append({
                "backupPath": str(dst.relative_to(DEST)).replace("\\", "/"),
                "sourcePath": str(src),
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            })


def run_text(command: list[str], env=None) -> str:
    merged_env = dict(os.environ)
    merged_env.update({"PYTHONIOENCODING": "utf-8", "PYGAME_HIDE_SUPPORT_PROMPT": "1"})
    if env:
        merged_env.update(env)
    result = subprocess.run(command, check=True, capture_output=True, text=True,
                            encoding="utf-8", errors="replace", env=merged_env)
    return result.stdout.strip()


def write_text(relative: str, content: str) -> None:
    path = DEST / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def main() -> None:
    if DEST.exists():
        raise SystemExit(f"备份目录已存在，拒绝覆盖：{DEST}")
    DEST.mkdir(parents=True)

    weave = Path(r"<WORKSPACE>\agentworkplace3\weave")
    audio = Path(r"<DRIVE>\有声书阅读器")
    notes = Path(r"<WORKSPACE>\NoteVault")
    for path in (weave, audio, notes, Path(r"C:\py\python.exe"), Path(r"C:\nodejs\node.exe")):
        if not path.exists():
            raise FileNotFoundError(path)

    copy_tree(weave, DEST / "source" / "weave")
    copy_tree(audio, DEST / "source" / "audiobook", audio=True)
    copy_tree(audio / "cache", DEST / "source" / "audiobook" / "cache",
              audio=True, cache_tests=True)
    copy_tree(audio / "data", DEST / "source" / "audiobook" / "data",
              audio=True, allowed_names={
                  "config.json", "progress.json", "book_lang.json", "book_meta.json",
                  "library_cache.json",
              })
    copy_tree(notes, DEST / "notes" / "NoteVault")

    write_text("runtime/python/runtime.json", json.dumps({
        "version": sys.version,
        "executable": r"C:\py\python.exe",
        "prefix": r"C:\py",
        "sitePackages": r"C:\py\Lib\site-packages",
        "platform": platform.platform(),
        "architecture": "AMD64",
    }, ensure_ascii=False, indent=2))
    write_text("runtime/python/pip-freeze.txt", run_text([
        r"C:\py\python.exe", "-m", "pip", "freeze", "--all"
    ]))
    modules = [
        "pyttsx3", "edge_tts", "pypdf", "ebooklib", "bs4", "docx", "comtypes",
        "PIL", "pygame", "pygame.mixer", "playwright", "requests",
    ]
    import_rows = []
    for name in modules:
        try:
            spec = importlib.util.find_spec(name)
            import_rows.append({"module": name, "found": bool(spec)})
        except (ImportError, AttributeError, ValueError) as exc:
            import_rows.append({"module": name, "found": False, "error": str(exc)})
    write_text("runtime/python/import-check.json", json.dumps(import_rows, ensure_ascii=False, indent=2))
    write_text("runtime/node/runtime.json", json.dumps({
        "version": run_text([r"C:\nodejs\node.exe", "--version"]),
        "executable": r"C:\nodejs\node.exe",
        "architecture": "x64",
        "platform": "win32",
    }, ensure_ascii=False, indent=2))
    write_text("runtime/structure.json", json.dumps({
        "createdAt": datetime.now().isoformat(timespec="seconds"),
        "python": {"path": r"C:\py", "version": "3.12.10"},
        "node": {"path": r"C:\nodejs", "version": run_text([r"C:\nodejs\node.exe", "--version"])},
        "projects": {
            "weave": str(weave),
            "audiobook": str(audio),
            "notes": str(notes),
        },
        "backupRoot": str(DEST),
        "policy": "text-only; no credentials; no generated binaries",
    }, ensure_ascii=False, indent=2))

    write_text("MANIFEST.json", json.dumps({
        "createdAt": datetime.now().isoformat(timespec="seconds"),
        "files": manifest,
        "skipped": skipped,
    }, ensure_ascii=False, indent=2))
    write_text("SUMMARY.json", json.dumps({
        "backupRoot": str(DEST),
        "textFiles": len(manifest),
        "bytes": sum(item["bytes"] for item in manifest),
        "skippedEntries": len(skipped),
        "pythonPackages": len(run_text([r"C:\py\python.exe", "-m", "pip", "freeze", "--all"]).splitlines()),
        "includes": ["weave_source", "audiobook_source", "notes", "runtime_manifests"],
        "credentialsIncluded": False,
        "binariesIncluded": False,
    }, ensure_ascii=False, indent=2))
    print(json.dumps({"backupRoot": str(DEST), "files": len(manifest),
                      "bytes": sum(item["bytes"] for item in manifest)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
