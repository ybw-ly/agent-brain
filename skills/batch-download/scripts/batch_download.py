#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量下载 skill 的入口脚本。

用法：
  python batch_download.py <url1> <url2> ... [--out DIR] [--ext-only]
                           [--page-workers N] [--down-workers N] [--max-pages N]

把网址逐个传给主脚本（word_link_downloader.py，位于 <WORKSPACE>\agentworkplace2\tools）的 CLI 模式执行。
"""

import subprocess
import sys

PYTHON = r"C:\py\python.exe"
SCRIPT = r"<WORKSPACE>\agentworkplace2\tools\word_link_downloader.py"
DEFAULT_OUT = r"<WORKSPACE>\agentworkplace2\tools\批量下载"

NO_VALUE_FLAGS = {"--ext-only"}


def main():
    args = sys.argv[1:]
    urls = []
    passthrough = ["--out", DEFAULT_OUT]
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--out", "--page-workers", "--down-workers", "--max-pages"):
            if i + 1 < len(args):
                passthrough += [a, args[i + 1]]
                i += 2
            else:
                print(f"✗ 参数 {a} 缺少值"); return 1
        elif a in NO_VALUE_FLAGS:
            passthrough.append(a)
            i += 1
        elif a.startswith("http://") or a.startswith("https://"):
            urls.append(a)
            i += 1
        else:
            i += 1

    if not urls:
        print("✗ 未提供任何 http/https 网址")
        return 1

    cmd = [PYTHON, SCRIPT, "--urls", " ".join(urls)] + passthrough
    print("运行:", " ".join(cmd), flush=True)
    return subprocess.call(cmd)


if __name__ == "__main__":
    sys.exit(main())
