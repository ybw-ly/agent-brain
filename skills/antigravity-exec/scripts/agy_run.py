#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agy_run.py - run Google Antigravity CLI (agy) non-interactively.

Why this wrapper exists:
  * `agy -p` inherits stdin by default and can hang waiting for input.
  * Headless JSON output may be preceded by log lines in some versions.
  * We want one stable JSON envelope for orchestrators (Cherry, scripts, MCP).

Typical use:
  python agy_run.py --prompt "review this repo" --cwd <WORKSPACE>\\repo --mode plan
  python agy_run.py --prompt "extract fields" --schema schema.json --text

Exit codes:
  0    success
  1    agy failed / protocol error
  3    agy reported AGY_ERROR
  124  hard timeout
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0
ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def eprint(*args: object) -> None:
    print(*args, file=sys.stderr)


def find_agy(explicit: str | None) -> str:
    candidates: list[str] = []
    if explicit:
        candidates.append(explicit)
    env_path = os.environ.get("AGY_PATH")
    if env_path:
        candidates.append(env_path)
    found = shutil.which("agy")
    if found:
        candidates.append(found)
    candidates.extend(
        [
            r"<WORKSPACE>\tools\agy\bin\agy.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\agy\bin\agy.exe"),
        ]
    )
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return str(Path(candidate))
    raise SystemExit(
        "agy not found. Install Antigravity CLI first, or pass --agy PATH / set AGY_PATH."
    )


def read_value(value: str | None, file_value: str | None, label: str) -> str | None:
    if value and file_value:
        raise SystemExit(f"Use only one of --{label} and --{label}-file.")
    if file_value:
        return Path(file_value).read_text(encoding="utf-8")
    return value


def parse_json_payload(text: str) -> dict | None:
    """Return the first parseable JSON object/array in text, preferring the last line."""
    stripped = text.strip()
    if not stripped:
        return None
    try:
        value = json.loads(stripped)
        return value if isinstance(value, (dict, list)) else None
    except json.JSONDecodeError:
        pass
    for line in reversed(stripped.splitlines()):
        line = line.strip()
        if not line or line[0] not in "{[":
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(value, (dict, list)):
            return value
    return None


def normalize(stdout: str) -> dict:
    payload = parse_json_payload(stdout)
    if payload is None:
        cleaned = ANSI_RE.sub("", stdout).strip()
        return {"ok": True, "response": cleaned, "raw": stdout}

    if isinstance(payload, list):
        return {
            "ok": True,
            "response": json.dumps(payload, ensure_ascii=False),
            "raw": stdout,
        }

    response = None
    for key in ("response", "result", "text", "content", "message", "output"):
        if key in payload and payload[key] is not None:
            response = payload[key]
            break
    if response is None:
        response = payload
    if not isinstance(response, str):
        response = json.dumps(response, ensure_ascii=False)

    result: dict = {"ok": True, "response": response, "raw": stdout}
    for key in ("stats", "usage", "error", "session_id", "model", "stop_reason"):
        if key in payload:
            result[key] = payload[key]
    if result.get("error"):
        result["ok"] = False
    return result


def build_command(args: argparse.Namespace, agy: str) -> list[str]:
    if args.models:
        return [agy, "models"]
    if args.version:
        return [agy, "--version"]

    prompt = read_value(args.prompt, args.prompt_file, "prompt")
    if args.stdin:
        if prompt:
            raise SystemExit("Use only one of --prompt/--prompt-file/--stdin.")
        prompt = sys.stdin.read()
    if not prompt or not prompt.strip():
        raise SystemExit("A prompt is required (--prompt, --prompt-file, or --stdin).")

    cmd = [agy, "-p", prompt, "--output-format", "text" if args.text else "json"]
    schema = read_value(args.schema_json, args.schema, "schema-json")
    if schema:
        # agy accepts either a raw JSON string or a path to a schema file.
        cmd.extend(["--json-schema", schema])
    if args.model:
        cmd.extend(["--model", args.model])
    if args.effort:
        cmd.extend(["--effort", args.effort])
    if args.mode:
        cmd.extend(["--mode", args.mode])
    for directory in args.add_dir:
        cmd.extend(["--add-dir", directory])
    if args.timeout:
        cmd.extend(["--print-timeout", f"{args.timeout}s"])
    if args.dangerously_skip_permissions:
        cmd.append("--dangerously-skip-permissions")
    if args.sandbox:
        cmd.append("--sandbox")
    if args.disable_slash_commands:
        cmd.append("--disable-slash-commands")
    return cmd


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Antigravity CLI headlessly.")
    parser.add_argument("--prompt")
    parser.add_argument("--prompt-file")
    parser.add_argument("--stdin", action="store_true", help="Read prompt from stdin.")
    parser.add_argument("--schema", help="Path to a JSON schema file.")
    parser.add_argument("--schema-json", help="Raw JSON schema string.")
    parser.add_argument("--model", help='e.g. "Gemini 4 Argon" or "Claude Sonnet 5.5 (thinking)".')
    parser.add_argument("--effort", choices=["low", "medium", "high", "max"])
    parser.add_argument("--mode", choices=["plan", "default", "accept-edits", "auto"])
    parser.add_argument("--cwd", default=os.getcwd())
    parser.add_argument("--add-dir", action="append", default=[])
    parser.add_argument("--timeout", type=int, default=900, help="print-timeout seconds (0 = no limit).")
    parser.add_argument("--hard-timeout", type=int, default=0, help="Kill after N seconds (default timeout+180).")
    parser.add_argument("--dangerously-skip-permissions", action="store_true")
    parser.add_argument("--sandbox", action="store_true")
    parser.add_argument("--disable-slash-commands", action="store_true")
    parser.add_argument("--text", action="store_true", help="Ask agy for plain text instead of JSON.")
    parser.add_argument("--models", action="store_true", help="Run `agy models` and exit.")
    parser.add_argument("--version", action="store_true", help="Print agy version and exit.")
    parser.add_argument("--out", help="Also write the JSON envelope to this file.")
    parser.add_argument("--raw", action="store_true", help="Echo raw stdout/stderr to stderr.")
    parser.add_argument("--agy", help="Explicit path to agy.exe.")
    args = parser.parse_args()

    agy = find_agy(args.agy)
    cmd = build_command(args, agy)

    hard_timeout = args.hard_timeout or ((args.timeout + 180) if args.timeout else 0) or None
    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")
    no_proxy = env.get("NO_PROXY", "")
    for host in ("localhost", "127.0.0.1", "::1"):
        if host not in no_proxy.split(","):
            no_proxy = f"{no_proxy},{host}" if no_proxy else host
    env["NO_PROXY"] = no_proxy

    try:
        proc = subprocess.run(
            cmd,
            cwd=args.cwd,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=hard_timeout,
            env=env,
            creationflags=CREATE_NO_WINDOW,
        )
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""
        if isinstance(stdout, bytes):
            stdout = stdout.decode("utf-8", "replace")
        if isinstance(stderr, bytes):
            stderr = stderr.decode("utf-8", "replace")
        result = {
            "ok": False,
            "exit_code": 124,
            "error": f"agy timed out after {hard_timeout}s",
            "response": "",
            "stdout": stdout,
            "stderr": stderr,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 124

    stdout = proc.stdout or ""
    stderr = proc.stderr or ""
    if args.raw:
        eprint("----- agy stdout -----")
        eprint(stdout)
        eprint("----- agy stderr -----")
        eprint(stderr)

    if args.models or args.version:
        print(stdout.rstrip() or stderr.rstrip())
        return proc.returncode

    result = normalize(stdout)
    result["exit_code"] = proc.returncode
    if stderr.strip():
        result["stderr"] = ANSI_RE.sub("", stderr).strip()
    if proc.returncode != 0:
        result["ok"] = False
        error_line = next(
            (line.strip() for line in stderr.splitlines() if "AGY_ERROR" in line),
            None,
        )
        if error_line:
            result["agy_error"] = error_line
        if not result.get("error"):
            result["error"] = result.get("agy_error") or (result.get("stderr") or "agy failed")

    envelope = json.dumps(result, ensure_ascii=False, indent=2)
    print(envelope)
    if args.out:
        Path(args.out).write_text(envelope, encoding="utf-8")

    if proc.returncode == 0 and result.get("ok", True):
        return 0
    return proc.returncode or 1


if __name__ == "__main__":
    sys.exit(main())
