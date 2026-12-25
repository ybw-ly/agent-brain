#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""codex_run.py —— 把本机 OpenAI Codex 当作外部执行器调用。

以下要点全部为本机实测结论，改动前请先复测：

* prompt 走位置参数，stdin 固定 DEVNULL —— 否则 codex 会打印
  "Reading additional input from stdin..." 并阻塞等输入
* 必须带 --skip-git-repo-check —— 在非 git 目录（如 <WORKSPACE>\\agentworkplace3）
  下不带它会被直接拒绝："Not inside a trusted directory"
* 结果一律用 -o <临时文件> 回收 —— stdout 里混着 "tokens used / N / N"
  这类噪声，直接抓 stdout 会脏
* 启用 --output-schema 时，-o 文件里就是符合 schema 的纯 JSON
* 外部 MCP 用 -c mcp_servers.<name>.* 运行时注入，不碰用户的 config.toml
  stdio:  mcp_servers.<n>.command="..."  +  mcp_servers.<n>.args=[...]
  remote: mcp_servers.<n>.url="https://..."

用法：
    python codex_run.py --prompt "用一句话解释 LZ4"
    python codex_run.py --prompt "抽取元数据" --schema schema.json --out r.json
    python codex_run.py --prompt "列目录" --mcp fs=mcp_fs.json
    python codex_run.py --prompt "搜一下" --mcp-url 'exa=https://mcp.exa.ai/mcp?exaApiKey=xxx'
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# 控制台可能是 GBK，中文/表情直接 print 会炸；强制 UTF-8 输出
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def find_codex() -> str:
    """按可靠性排序找 codex.exe。"""
    # 1) 环境变量
    env = os.environ.get("CODEX_CLI_PATH")
    if env and Path(env).is_file():
        return env

    # 2) config.toml 里 node_repl.env.CODEX_CLI_PATH
    cfg = Path.home() / ".codex" / "config.toml"
    if cfg.is_file():
        try:
            text = cfg.read_text(encoding="utf-8", errors="replace")
        except Exception:
            text = ""
        if text:
            try:
                import tomllib  # py3.11+
                data = tomllib.loads(text)
                p = (
                    data.get("mcp_servers", {})
                    .get("node_repl", {})
                    .get("env", {})
                    .get("CODEX_CLI_PATH")
                )
                if p and Path(p).is_file():
                    return p
            except Exception:
                # 退路：正则粗抓
                import re
                m = re.search(r'CODEX_CLI_PATH\s*=\s*[\'"]([^\'"]+)[\'"]', text)
                if m and Path(m.group(1)).is_file():
                    return m.group(1)

    # 3) 标准安装位置（版本号目录会变，用 glob）
    local = os.environ.get("LOCALAPPDATA", "")
    if local:
        hits = glob.glob(str(Path(local) / "OpenAI" / "Codex" / "bin" / "*" / "codex.exe"))
        if hits:
            return max(hits, key=lambda p: Path(p).stat().st_mtime)

    # 4) PATH
    w = shutil.which("codex")
    if w:
        return w

    sys.exit("[codex_run] 找不到 codex.exe —— 检查 Codex 桌面版是否已安装")


def build_mcp_flags(args) -> list[str]:
    """把 --mcp / --mcp-url 转成 -c 参数对。"""
    flags: list[str] = []

    for item in args.mcp or []:
        # 形如  name=/path/to/spec.json
        if "=" not in item:
            sys.exit(f"[codex_run] --mcp 需要 name=spec.json 形式，收到：{item}")
        name, spec_path = item.split("=", 1)
        spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
        if "url" in spec:
            flags += ["-c", f'mcp_servers.{name}.url={json.dumps(spec["url"])}']
        else:
            if not spec.get("command"):
                sys.exit(f"[codex_run] {spec_path} 缺少 command 字段")
            flags += ["-c", f'mcp_servers.{name}.command={json.dumps(spec["command"])}']
            if spec.get("args"):
                flags += ["-c", f'mcp_servers.{name}.args={json.dumps(spec["args"])}']
            if spec.get("env"):
                for k, v in spec["env"].items():
                    flags += ["-c", f'mcp_servers.{name}.env.{k}={json.dumps(str(v))}']

    for item in args.mcp_url or []:
        if "=" not in item:
            sys.exit(f"[codex_run] --mcp-url 需要 name=URL 形式，收到：{item}")
        name, url = item.split("=", 1)
        flags += ["-c", f"mcp_servers.{name}.url={json.dumps(url)}"]

    return flags


def main() -> int:
    ap = argparse.ArgumentParser(description="调用本机 Codex 作为外部执行器")
    ap.add_argument("--prompt", required=True, help="交给 Codex 的任务描述")
    ap.add_argument("--schema", help="JSON Schema 文件路径（强制结构化输出）")
    ap.add_argument("--schema-json", help="直接内联 JSON Schema 字符串")
    ap.add_argument("--model", help="模型 slug，如 gpt-6-luna / gpt-5.6-terra")
    ap.add_argument(
        "--sandbox",
        default="read-only",
        choices=["read-only", "workspace-write", "danger-full-access"],
        help="沙箱策略，默认 read-only（最安全）",
    )
    ap.add_argument("--cwd", help="工作目录，默认当前目录")
    ap.add_argument("--mcp", action="append", metavar="NAME=SPEC.JSON",
                    help="注入 stdio MCP（可重复）")
    ap.add_argument("--mcp-url", action="append", metavar="NAME=URL",
                    help="注入远程 MCP（可重复）")
    ap.add_argument("--timeout", type=int, default=600, help="超时秒数，默认 600")
    ap.add_argument("--out", help="把最终结果另存到该文件")
    ap.add_argument("--raw", action="store_true", help="同时打印 Codex 的原始 stdout")
    args = ap.parse_args()

    codex = find_codex()

    schema_path = None
    tmp_schema = None
    if args.schema:
        schema_path = args.schema
    elif args.schema_json:
        tmp_schema = tempfile.NamedTemporaryFile(
            "w", suffix=".json", delete=False, encoding="utf-8"
        )
        tmp_schema.write(args.schema_json)
        tmp_schema.close()
        schema_path = tmp_schema.name

    out_fd, out_path = tempfile.mkstemp(suffix=".txt", prefix="codex_out_")
    os.close(out_fd)

    cmd = [
        codex, "exec",
        "--skip-git-repo-check",
        "-s", args.sandbox,
        "-o", out_path,
    ]
    if schema_path:
        cmd += ["--output-schema", schema_path]
    if args.model:
        cmd += ["-m", args.model]
    cmd += build_mcp_flags(args)
    cmd.append(args.prompt)

    cwd = args.cwd or os.getcwd()

    try:
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            stdin=subprocess.DEVNULL,          # 关键：别让 codex 去读 stdin
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=args.timeout,
            encoding="utf-8",
            errors="replace",
        )
    except subprocess.TimeoutExpired:
        print(f"[codex_run] 超时（{args.timeout}s）", file=sys.stderr)
        return 124

    if args.raw:
        print(proc.stdout, file=sys.stderr)

    result = ""
    try:
        result = Path(out_path).read_text(encoding="utf-8", errors="replace").strip()
    except Exception:
        pass

    if not result:
        # 没拿到 -o 文件（崩了 / 被沙箱拒了），把 stdout 尾部当诊断信息
        tail = "\n".join((proc.stdout or "").strip().splitlines()[-15:])
        print(f"[codex_run] 未取得结果，exit={proc.returncode}", file=sys.stderr)
        if tail:
            print(tail, file=sys.stderr)
        return proc.returncode or 1

    if args.out:
        Path(args.out).write_text(result, encoding="utf-8")

    # 结构化输出时校验一下确实是合法 JSON，早点暴露问题
    if schema_path:
        try:
            json.loads(result)
        except json.JSONDecodeError as e:
            print(f"[codex_run] 警告：schema 模式下结果不是合法 JSON：{e}", file=sys.stderr)

    print(result)
    return 0 if proc.returncode == 0 else proc.returncode


if __name__ == "__main__":
    sys.exit(main())
