# -*- coding: utf-8 -*-
"""本地翻译/润色 —— 敏感文本不出本机。

后端二选一（--backend auto 时优先用正在运行的 Lumina 27B，否则退回 Ollama qwen3-vl:8b）：
  · Lumina  : http://127.0.0.1:31821  （本地 Qwen3.8-27B，翻译质量更好，需 Lumina 服务在跑）
  · Ollama  : http://127.0.0.1:11434  （qwen3-vl:8b，文本任务也强，随开随用）

用法：
  C:\\py\\python.exe local_translate.py <文本|文件路径|-> [--to zh|en]
        [--task translate|polish] [--backend auto|ollama|lumina]
        [--chunk 1200] [--out 输出.txt]

  文本里含换行/较长时建议传文件路径；`-` 表示从 stdin 读。
"""
import sys, os, json, argparse, urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def http_json(url, payload, timeout=300):
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def lumina_alive(server):
    try:
        urllib.request.urlopen(server.rstrip("/") + "/v1/models", timeout=3)
        return True
    except Exception:
        return False


def tr_lumina(server, text, to, timeout):
    # Lumina /v1/translate：target_language 取 "zh"/"en"
    d = http_json(server.rstrip("/") + "/v1/translate",
                  {"text": text, "target_language": to, "stream": False}, timeout)
    return d.get("translation") or d.get("text") or json.dumps(d, ensure_ascii=False)


def tr_ollama(server, model, text, to, task, timeout):
    lang = {"zh": "中文", "en": "英文"}.get(to, to)
    if task == "polish":
        sysmsg = f"你是资深中文编辑。请润色下面的文字，使其更通顺、准确、书面化，保持原意与结构。只输出润色后的文字。"
    else:
        sysmsg = (f"你是专业译者。把用户提供的文本翻译成{lang}，忠实原意、术语统一、"
                  f"保持原有段落与换行。只输出译文，不要解释、不要加引号。")
    d = http_json(server.rstrip("/") + "/api/chat",
                  {"model": model, "stream": False, "think": False, "keep_alive": "10m",
                   "messages": [{"role": "system", "content": sysmsg},
                                {"role": "user", "content": text}]}, timeout)
    return (d.get("message", {}) or {}).get("content", "")


def chunk_text(text, size):
    """按空行分段再打包，尽量不切断段落。"""
    paras = [p for p in text.split("\n\n") if p.strip()]
    out, cur = [], ""
    for p in paras:
        if cur and len(cur) + len(p) + 2 > size:
            out.append(cur); cur = p
        else:
            cur = (cur + "\n\n" + p) if cur else p
    if cur:
        out.append(cur)
    return out or [text]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", help="文本、文件路径，或 -（stdin）")
    ap.add_argument("--to", default="zh", choices=["zh", "en"])
    ap.add_argument("--task", default="translate", choices=["translate", "polish"])
    ap.add_argument("--backend", default="auto", choices=["auto", "ollama", "lumina"])
    ap.add_argument("--model", default="qwen3-vl:8b")
    ap.add_argument("--server", default="http://127.0.0.1:11434")
    ap.add_argument("--lumina", default="http://127.0.0.1:31821")
    ap.add_argument("--chunk", type=int, default=1200)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    if a.source == "-":
        text = sys.stdin.read()
    elif os.path.isfile(a.source):
        with open(a.source, encoding="utf-8") as f:
            text = f.read()
    else:
        text = a.source
    if not text.strip():
        print("✗ 没有可处理的文本", file=sys.stderr); sys.exit(2)

    backend = a.backend
    if backend == "auto":
        backend = "lumina" if lumina_alive(a.lumina) else "ollama"
    print(f"[后端 {backend}] 目标 {a.to} · 任务 {a.task} · {len(text)} 字符",
          file=sys.stderr)

    parts = chunk_text(text, a.chunk)
    outs = []
    for i, part in enumerate(parts, 1):
        if len(parts) > 1:
            print(f"  分片 {i}/{len(parts)} …", file=sys.stderr)
        try:
            if backend == "lumina":
                outs.append(tr_lumina(a.lumina, part, a.to, a.timeout))
            else:
                outs.append(tr_ollama(a.server, a.model, part, a.to, a.task, a.timeout))
        except Exception as e:
            print(f"✗ 分片 {i} 失败：{type(e).__name__}: {e}", file=sys.stderr)
            outs.append(part)

    result = "\n\n".join(outs)
    print(result)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(result + "\n")


if __name__ == "__main__":
    main()
