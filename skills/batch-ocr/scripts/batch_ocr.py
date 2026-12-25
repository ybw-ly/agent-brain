# -*- coding: utf-8 -*-
"""批量图片 OCR 归档 —— 整个目录的图片用本地 qwen3-vl:8b 逐张识别，汇总成一个 Markdown。

用法：
  C:\\py\\python.exe batch_ocr.py <目录> [--out 结果.md] [--recursive]
                                  [--ext png,jpg,jpeg,webp,bmp] [--prompt "自定义要求"]
                                  [--model qwen3-vl:8b] [--server http://127.0.0.1:11434]

特性：
  - 结果写入 --out（默认 <目录>/_ocr_result.md），每张图一节 `## 文件名`
  - 断点续跑：--out 里已有某文件名的节就跳过（改 --prompt 想重跑请先删掉对应节或换 --out）
  - 单张失败不中断整批，记 `(识别失败: ...)` 继续

输出：进度到 stderr，结果写入 --out 并回显节标题。
"""
import sys, os, json, base64, argparse, urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def call_ollama(server, model, img_b64, prompt, timeout=300, keep_alive="10m"):
    payload = {"model": model, "stream": False, "think": False, "keep_alive": keep_alive,
               "messages": [{"role": "user", "content": prompt, "images": [img_b64]}]}
    req = urllib.request.Request(server.rstrip("/") + "/api/chat",
                                 data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.loads(r.read().decode("utf-8"))
    return (d.get("message", {}) or {}).get("content", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--out", default="")
    ap.add_argument("--recursive", action="store_true")
    ap.add_argument("--ext", default="png,jpg,jpeg,webp,bmp")
    ap.add_argument("--prompt", default="提取这张图片中的所有文字，保持原有结构；没有文字就简要描述画面。")
    ap.add_argument("--model", default="qwen3-vl:8b")
    ap.add_argument("--server", default="http://127.0.0.1:11434")
    ap.add_argument("--timeout", type=int, default=300)
    a = ap.parse_args()

    if not os.path.isdir(a.folder):
        print(f"✗ 不是目录：{a.folder}", file=sys.stderr); sys.exit(2)
    exts = tuple("." + e.strip().lower().lstrip(".") for e in a.ext.split(",") if e.strip())
    out_path = a.out or os.path.join(a.folder, "_ocr_result.md")

    files = []
    walker = os.walk(a.folder) if a.recursive else [(a.folder, [], os.listdir(a.folder))]
    for root, _dirs, names in walker:
        for n in names:
            if n.lower().endswith(exts):
                files.append(os.path.join(root, n))
    files.sort()
    if not files:
        print("✗ 目录里没有匹配的图片", file=sys.stderr); sys.exit(1)

    done = set()
    if os.path.isfile(out_path):
        with open(out_path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("## "):
                    done.add(line[3:].strip())

    todo = [f for f in files if os.path.basename(f) not in done]
    print(f"共 {len(files)} 张，已处理 {len(done)} 张，本次处理 {len(todo)} 张 → {out_path}",
          file=sys.stderr)

    with open(out_path, "a", encoding="utf-8") as out:
        if not done:
            out.write(f"# 批量识图归档：{os.path.basename(os.path.abspath(a.folder))}\n")
            out.write(f"（共 {len(files)} 张 · 模型 {a.model}）\n")
        for i, fp in enumerate(todo, 1):
            name = os.path.basename(fp)
            print(f"[{i}/{len(todo)}] {name} …", file=sys.stderr)
            try:
                with open(fp, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("ascii")
                txt = call_ollama(a.server, a.model, b64, a.prompt, timeout=a.timeout)
            except Exception as e:
                txt = f"(识别失败: {type(e).__name__}: {e})"
            out.write(f"\n## {name}\n{txt.strip()}\n")
            out.flush()
    print(f"✓ 完成，结果：{out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
