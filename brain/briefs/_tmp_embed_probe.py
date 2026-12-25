# -*- coding: utf-8 -*-
"""最小实验：qwen3-embedding:0.6b 本地吞吐与维度实测。"""
import json, time, urllib.request

BASE = "http://127.0.0.1:11434"


def post(path, payload, timeout=120):
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def count_tokens(text):
    try:
        return len(post("/api/tokenize", {"model": "qwen3-embedding:0.6b", "content": text}).get("tokens", []))
    except Exception as e:
        return f"<{type(e).__name__}>"


sample = ("本机资料库是一个长期积累的混合体：有笔记、有项目文档、有书库、有会话记录。"
          "要做成可被大模型语义检索的知识库，需要先分块、嵌入、建索引，再配检索与重排。"
          "知识图谱路线还要先用大模型抽实体与关系，代价更高。") * 20  # ~ 3000 字

d0 = post("/api/embed", {"model": "qwen3-embedding:0.6b", "input": ["测试" ]})
print("dim:", len(d0["embeddings"][0]))

n = len(sample)
print("sample chars:", n, " tokens(估算):", count_tokens(sample))

t = time.time()
r = post("/api/embed", {"model": "qwen3-embedding:0.6b", "input": [sample]})
dt = time.time() - t
print(f"1 段 {n} 字: {dt:.2f}s -> {n/dt:.0f} 字/s")

batch = [sample] * 8
t = time.time()
r = post("/api/embed", {"model": "qwen3-embedding:0.6b", "input": batch})
dt = time.time() - t
print(f"batch 8 段 ({n*8} 字): {dt:.2f}s -> {n*8/dt:.0f} 字/s")
