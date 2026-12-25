# -*- coding: utf-8 -*-
"""md/text 分列体量 + ollama GPU 占用。"""
import os, json, urllib.request

r = json.loads(urllib.request.urlopen("http://127.0.0.1:11434/api/ps", timeout=5).read())
for m in r.get("models", []):
    print("ollama:", m.get("name"), "size_vram=", m.get("size_vram"), "size=", m.get("size"))

ROOTS = [r"<WORKSPACE>\brain", r"<WORKSPACE>\NoteVault", r"<WORKSPACE>\agentworkplace1", r"<WORKSPACE>\agentworkplace2",
         r"<WORKSPACE>\agentworkplace3", r"<WORKSPACE>\KimiData", r"<WORKSPACE>\有声书阅读器", r"<WORKSPACE>\epub-conversion"]
SKIP = {"node_modules", ".venv", "venv", "__pycache__", ".git", ".pnpm-store", "venvs", ".cache"}
for root in ROOTS:
    md = [0, 0]; txt = [0, 0]; wv = [0, 0]
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d.lower() not in SKIP]
        for f in fn:
            p = os.path.join(dp, f); low = f.lower()
            try: s = os.path.getsize(p)
            except OSError: continue
            if low.endswith(".weave.json"): wv[0] += 1; wv[1] += s
            elif low.endswith(".md"): md[0] += 1; md[1] += s
            elif low.endswith(".txt"): txt[0] += 1; txt[1] += s
    print(f"{root:22} md {md[0]:5} {md[1]/1048576:7.1f}MB | txt {txt[0]:5} {txt[1]/1048576:7.1f}MB | weave {wv[0]:4} {wv[1]/1048576:6.1f}MB")
