# -*- coding: utf-8 -*-
"""最小实验：取 3 个核心文件分块 → qwen3-embedding:0.6b → 3 条查询 top3 向量召回 vs 关键词 grep。"""
import json, time, urllib.request, re, math
import numpy as np

BASE = "http://127.0.0.1:11434"


def embed(texts):
    req = urllib.request.Request(BASE + "/api/embed",
                                 data=json.dumps({"model": "qwen3-embedding:0.6b", "input": texts}).encode(),
                                 headers={"Content-Type": "application/json"})
    return np.array(json.loads(urllib.request.urlopen(req, timeout=600).read())["embeddings"], dtype="float32")


files = [r"<WORKSPACE>\brain\AGENTS.md", r"<WORKSPACE>\brain\briefs\20261224-节省协议-v1.3.md", r"<WORKSPACE>\brain\facts.md"]
chunks = []
for fp in files:
    txt = open(fp, encoding="utf-8", errors="replace").read()
    step, size = 700, 800
    for i in range(0, len(txt), step):
        c = txt[i:i + size].strip()
        if c:
            chunks.append((fp, i, c))
    print(fp, len(txt), "chars ->", sum(1 for x in chunks if x[0] == fp), "chunks")
chunks = chunks[:40]
print("取前 40 chunks, 总字", sum(len(c[2]) for c in chunks))

t = time.time()
embs = embed([c[2] for c in chunks])
print(f"embed 40 chunks: {time.time()-t:.1f}s dim={embs.shape[1]}")

norm = embs / (np.linalg.norm(embs, axis=1, keepdims=True) + 1e-9)
queries = ["上下文到多少 token 必须写交接", "本机显卡有多少显存", "哪些操作前需要先备份"]
q = embed(queries)
q = q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9)
sims = q @ norm.T
for qi, s in zip(queries, sims):
    print("\nQ:", qi)
    for j in np.argsort(-s)[:3]:
        print(f"  sim={s[j]:.3f} | {chunks[j][0].split(chr(92))[-1]} @{chunks[j][1]} | {chunks[j][2][:70]!r}")
