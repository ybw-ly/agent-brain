---
name: doc-extract
description: 用本地 qwen3-vl:8b 把图片/截图/扫描件转成结构化文本——表格转 Markdown、数学公式转 LaTeX、表单/票据/页面的关键信息抽成 JSON、正文按原结构转 Markdown。全程本地 GPU 推理，图片不出本机。当用户说"把这张表格转成 Markdown""图里的公式转 LaTeX""截图转表格""扫描件数字化""把这张单据抽成 JSON""提取图中的数据""把书页图片转成文字"等，或需要从图片得到可复制的结构化文本（非单纯描述画面）时，都使用本技能。注意：只要任务是从图片【转出结构化文本/表格/公式/JSON】就用本技能；纯粹"读图/描述图片内容/OCR 出文字"用"识图"技能。
---

# 文档/公式结构化提取（本地 qwen3-vl:8b）

把图片转成**可直接使用的结构化文本**（不只是"读出文字"）：表格 → Markdown 表格，数学公式 → LaTeX，票据/表单 → JSON，扫描页 → 保结构的 Markdown。全程本机 GPU，图片不上传。

## 何时用本技能 vs「识图」

| 任务 | 用哪个 |
|---|---|
| 描述图片内容、读出所有文字 | **识图**（shitu-vlm） |
| 表格要能直接粘进文档 / 公式要 LaTeX / 票据要 JSON | **本技能** |
| 一堆图批量出文字 | **批量识图**（batch-ocr） |
| 视频 | **视频理解**（video-vlm） |

## 依赖

- Python：`C:\py\python.exe`（脚本只用标准库，无需额外安装）
- Ollama：`http://127.0.0.1:11434`，模型 `qwen3-vl:8b`（已装）
- 首次调用/空闲 5 分钟后冷加载，数秒到十几秒，属正常

## 用法

```powershell
C:\py\python.exe "<HOME>\AppData\Roaming\CherryStudio\Data\Skills\doc-extract\scripts\doc_extract.py" `
    "图片路径" --mode auto|table|formula|text|json [--prompt "自定义要求"] [--out 追加输出.md]
```

| 参数 | 说明 |
| --- | --- |
| `image`（位置参数） | 图片路径（png/jpg/jpeg/webp/bmp） |
| `--mode` | `auto`（默认，结构化 Markdown：表格→MD 表、公式→`$LaTeX$`）；`table` 表格→Markdown 表；`formula` 公式→LaTeX；`text` 纯文字提取；`json` 关键信息→JSON |
| `--prompt` | 自定义要求，**覆盖 mode**。抽 JSON 时用它指定字段，如 `--prompt "抽成 JSON：{发票号,金额,日期}"` |
| `--out` | 追加写入该文件（按图片名标注来源） |

## 输出与汇报

脚本把模型回复**原样**打印。向用户汇报时：
- `table`/`formula`/`json` 模式 → 直接把结果作为代码块给出，不要改写；
- `auto`/`text` → 保留模型的 Markdown 结构；
- **不臆造**图中没有的数据；若某格/某符号识别不确定，标注"（此处不确定）"。

## 实测（2026-10-11 本机验证）

| 输入 | 模式 | 结果 |
|---|---|---|
| 4×3 表格截图 | table | Markdown 表格，行列全对 |
| 高斯积分公式图 | formula | `\int_0^\infty e^{-x^2} dx = \frac{\sqrt{\pi}}{2}` |
| 发票截图 | text | 金额/日期/编号全部读出 |

## 常见问题

- **报"调用失败"**：先 `curl http://127.0.0.1:11434/api/version` 看服务是否在跑；不在就启动 Ollama（托盘 `ollama app.exe` 随开机自启）。
- **中文乱码**：脚本已强制 UTF-8 输出；若在非 UTF-8 控制台里看，改用 `--out` 写文件再读。
- **表格/公式识别不准**：把图片裁到只含目标区域、提高分辨率后重试，效果明显更好。
- **多张图**：本脚本一次一张（保证结构清晰）；多张请用「批量识图」技能。
