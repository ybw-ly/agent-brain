# -*- coding: utf-8 -*-
"""文档/公式结构化提取 —— 用本地 Ollama qwen3-vl:8b 把图片转成结构化文本。

用法：
  C:\\py\\python.exe doc_extract.py <图片路径> [--mode auto|table|formula|text|json]
                                    [--prompt "自定义要求"] [--model qwen3-vl:8b]
                                    [--server http://127.0.0.1:11434] [--out 输出文件]

mode：
  auto    结构化 Markdown（表格→Markdown 表、公式→$LaTeX$、正文按原结构）[默认]
  table   表格 → Markdown 表格
  formula 数学公式 → LaTeX
  text    纯文字提取（保持换行/结构）
  json    关键信息 → JSON（可用 --prompt 指定字段）

输出打印到 stdout（UTF-8）；--out 追加写入文件。
"""
import sys, os, json, base64, argparse, urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MODES = {
    "auto": ("把图片内容转成结构化 Markdown：表格用 Markdown 表格语法，"
             "数学公式用 LaTeX 包在 $...$ 里，其余文字按原有结构输出。只输出结果，不要解释。"),
    "table": "把图中的表格转成 Markdown 表格，保留全部行列与单元格内容。只输出表格本身。",
    "formula": "把图中的数学公式转写为 LaTeX 代码。只输出 LaTeX，不要 $ 包裹也不要解释。",
    "text": "提取图中全部文字，保持原有的换行与段落结构，不要翻译、不要总结。只输出文字。",
    "json": "把图中的关键信息抽取成 JSON。只输出合法 JSON，不要解释。",
}


def call_ollama(server, model, img_b64, prompt, think=False, timeout=300, keep_alive="10m"):
    payload = {
        "model": model,
        "stream": False,
        "think": think,
        "keep_alive": keep_alive,
        "messages": [{"role": "user", "content": prompt, "images": [img_b64]}],
    }
    req = urllib.request.Request(
        server.rstrip("/") + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.loads(r.read().decode("utf-8"))
    return (d.get("message", {}) or {}).get("content", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--mode", default="auto", choices=list(MODES))
    ap.add_argument("--prompt", default="")
    ap.add_argument("--model", default="qwen3-vl:8b")
    ap.add_argument("--server", default="http://127.0.0.1:11434")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    if not os.path.isfile(a.image):
        print(f"✗ 找不到图片：{a.image}", file=sys.stderr)
        sys.exit(2)
    prompt = a.prompt or MODES[a.mode]
    with open(a.image, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")

    # 冷加载可能较慢，失败时把原因原样抛出，便于判断是服务没起还是模型没装
    try:
        out = call_ollama(a.server, a.model, b64, prompt, timeout=a.timeout)
    except Exception as e:
        print(f"✗ 调用失败：{type(e).__name__}: {e}", file=sys.stderr)
        print("  检查：curl {}  与  curl {}/api/tags".format(a.server + "/api/version", a.server),
              file=sys.stderr)
        sys.exit(1)

    print(out)
    if a.out:
        with open(a.out, "a", encoding="utf-8") as f:
            f.write(f"\n<!-- {os.path.basename(a.image)} ({a.mode}) -->\n{out}\n")


if __name__ == "__main__":
    main()
