# -*- coding: utf-8 -*-
"""本机资料规模粗扫（文本类）：各根目录的 md/txt/json/jsonl/weave 文件数+字节。"""
import os, sys, collections, time

ROOTS = [r"<WORKSPACE>\brain", r"<WORKSPACE>\NoteVault", r"<WORKSPACE>\agentworkplace1", r"<WORKSPACE>\agentworkplace2",
         r"<WORKSPACE>\agentworkplace3", r"<WORKSPACE>\CodexData", r"<WORKSPACE>\KimiData", r"<WORKSPACE>\epub-conversion",
         r"<WORKSPACE>\有声书阅读器", r"<WORKSPACE>\AI", r"<WORKSPACE>\ai-tts"]
SKIP_DIRS = {"node_modules", ".venv", "venv", "__pycache__", ".git", ".pnpm-store", "venvs", "hf-cache", ".cache", "models"}
EXTS = (".md", ".txt", ".jsonl", ".weave.json")


def scan(root):
    cnt = collections.Counter()
    size = collections.Counter()
    t0 = time.time()
    if not os.path.isdir(root):
        return None
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d.lower() not in SKIP_DIRS]
        for f in fn:
            low = f.lower()
            if low.endswith(".weave.json"):
                k = ".weave.json"
            else:
                k = os.path.splitext(low)[1] or "(noext)"
            try:
                st = os.stat(os.path.join(dp, f))
            except OSError:
                continue
            cnt[k] += 1
            size[k] += st.st_size
    dt = time.time() - t0
    return cnt, size, dt


print("root | files(md/txt/jsonl/weave/json) | MB(md/txt) | scan_s")
for r in ROOTS:
    res = scan(r)
    if not res:
        print(r, "不存in")
        continue
    cnt, size, dt = res
    txt_n = cnt.get(".md", 0) + cnt.get(".txt", 0) + cnt.get(".jsonl", 0) + cnt.get(".weave.json", 0)
    txt_mb = (size.get(".md", 0) + size.get(".txt", 0) + size.get(".jsonl", 0) + size.get(".weave.json", 0)) / 1048576
    print(f"--- {r}  ({dt:.1f}s)")
    print(f"    文本: md={cnt.get('.md',0)} txt={cnt.get('.txt',0)} jsonl={cnt.get('.jsonl',0)} weave={cnt.get('.weave.json',0)} json={cnt.get('.json',0)}  | 文本合计 {txt_n} 件 {txt_mb:.1f} MB")
    top = sorted(size.items(), key=lambda kv: -kv[1])[:6]
    print("    top:", [(k, cnt[k], round(v / 1048576, 1)) for k, v in top])
