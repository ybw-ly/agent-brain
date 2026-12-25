---
name: local-translate
description: 本地翻译与润色——中英互译或中文润色，敏感文本全程不上云端。后端优先用正在运行的 Lumina 本地 27B（质量更好），否则退回 Ollama qwen3-vl:8b；两者都在本机。当用户说"本地翻译""不要联网翻译""这段别传到网上""用本地模型翻一下""把这段英文翻成中文（离线）""润色这段中文"，或要翻译含隐私/机密/未公开内容的文本时，使用本技能。日常公开内容的批量翻译仍走云端译书流水线，不冲突。
---

# 本地翻译/润色（不上云）

对**敏感或私密**文本做中↔英翻译、中文润色，全程本机推理，文本不出本机。

## 后端

| 后端 | 地址 | 说明 |
|---|---|---|
| **Lumina**（优先） | `http://127.0.0.1:31821` | 本地 Qwen3.8-27B，翻译质量更好；**需 Lumina 服务在运行** |
| **Ollama**（兜底） | `http://127.0.0.1:11434` | `qwen3-vl:8b`（文本任务也强），随开随用 |

`--backend auto`（默认）：探测 Lumina 是否在跑，在则用 Lumina，否则用 Ollama。

## 用法

```powershell
C:\py\python.exe "<HOME>\AppData\Roaming\CherryStudio\Data\Skills\local-translate\scripts\local_translate.py" `
    "文本或文件路径或 -" [--to zh|en] [--task translate|polish] [--backend auto|ollama|lumina] [--out 译文.txt]
```

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `source`（位置参数） | 必填 | 文本、文件路径，或 `-` 从 stdin 读 |
| `--to` | zh | 目标语言：`zh` 中文 / `en` 英文 |
| `--task` | translate | `translate` 翻译 / `polish` 中文润色 |
| `--backend` | auto | 见上 |
| `--chunk` | 1200 | 长文按此字符数分片（按空行分段，尽量不切断段落） |

长文本传**文件路径**最省事（避免命令行转义问题）。

## 与现有翻译资产的分工（重要）

- **公开内容的图书批量翻译** → 仍走 **译书流水线**（`epub-translate-batch`，云端 DeepSeek，快且便宜）。**本技能不替代它**。
- **本技能定位**：① 隐私/机密文本 ② 零散短文本快速翻译 ③ 离线环境 ④ 中文润色。
- 若 Lumina 服务没开而用户想要最高质量：提示"Lumina 没在跑，当前用 qwen3-vl:8b；要更好的质量可先启动 Lumina"。

## 输出与汇报

- 默认只输出译文；`--out` 落盘。
- 长文分片翻译后按原顺序拼接，段间空行保留。
- 机翻难免有偏差：术语/人名/专名若翻得可疑，标注出来让用户确认，不要默默采用。

## 实测（2026-10-11 本机验证）

`The ship landed at dawn, and the crew disembarked in silence.` →（Ollama 后端）`船在黎明时靠岸，船员们静默地登岸。`

## 常见问题

- **报"调用失败"**：Ollama 后端先查 `curl http://127.0.0.1:11434/api/version`；Lumina 后端先查 `curl http://127.0.0.1:31821/v1/models` 或直接改用 `--backend ollama`。
- **中文乱码**：脚本已强制 UTF-8 输出；长结果用 `--out` 写文件再读。
- **想更高质量**：`--backend lumina`（需 Lumina 在跑，其 27B 模型翻译明显更自然）。
