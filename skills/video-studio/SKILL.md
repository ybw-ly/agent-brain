---
name: video-studio
description: 操作本机的「视频工作台 / 视频工作室」（<WORKSPACE>\agentworkplace1\video-studio）：下载网页视频、提取音频、按 fps 拆帧成素材库、faster-whisper 带时间戳转写、台词↔帧匹配、本地 qwen3-vl 识图。当用户说"把视频拆帧""抽帧做素材""视频转文字/字幕带时间戳""把台词对到画面上""下载这个视频到素材库""视频工作台/视频工作室""用 video-studio"，或要批量处理 mp4/mkv/flv 成帧图+转写+匹配结果时使用。只想"看懂/总结一个视频"用 video-vlm，不要用本技能。
---

# 视频工作台（video-studio）

把视频变成**可调用的帧图素材 + 带时间戳文本 + 台词↔帧匹配表**。图形界面在 `<WORKSPACE>\agentworkplace1\video-studio`（双击 `启动视频工作室.bat`）；Agent 走本技能附带的 CLI，不需要开 GUI。

## 何时用 / 不用

| 任务 | 用什么 |
| --- | --- |
| 下载视频、拆帧、提音频、转写、台词↔帧匹配、素材归档 | **本技能** |
| 只要"看看这个视频讲了什么 / 带时间轴总结 / 抄字幕" | `video-vlm` 技能 |
| 单张图片识图 / OCR / 表格转 Markdown | `shitu-vlm` / `doc-extract` |

两者可以接力：先用本技能拆帧转写，再用 `video-vlm` 做整体理解。

## 固定环境（不要自己另找）

- 工作台源码：`<WORKSPACE>\agentworkplace1\video-studio`
- Python：`C:\py\python.exe`（3.12；已装 yt-dlp / faster-whisper / torch CUDA / imageio-ffmpeg / Pillow）
- ffmpeg：由 `imageio_ffmpeg` 自带，**不要**去 PATH 找
- 素材库根目录：`<DRIVE>\01-Media\G-视频素材库`（环境变量 `VIDEO_MEDIA_ROOT` 或 CLI `--root` 可覆盖）
- 本地识图：Ollama `qwen3-vl:8b` @ `127.0.0.1:11434`
- CLI：`<HOME>\AppData\Roaming\CherryStudio\Data\Skills\video-studio\scripts\video_studio.py`

## 项目目录结构

```
<DRIVE>\01-Media\G-视频素材库\<项目名>\
├── video\       原视频
├── audio\       audio.wav（16kHz 单声道）
├── frames\      frame_000001.jpg ...
├── transcript\  transcript.json（segments: start/end/text）
└── matched\     match.json（每段台词对应的帧序号）
```

## 快速开始

```bash
PY="C:/py/python.exe"
S="<HOME>/AppData/Roaming/CherryStudio/Data/Skills/video-studio/scripts/video_studio.py"

# 0. 体检：Python 依赖、CUDA、ffmpeg、Ollama 是否在线
"$PY" "$S" doctor

# 1. 看现有项目
"$PY" "$S" projects --json

# 2. 新建项目
"$PY" "$S" new "项目名"

# 3. 下载网页视频（国外站点加代理）
"$PY" "$S" download "项目名" "https://..." --proxy http://127.0.0.1:7897
#    需要登录/年龄验证：--cookies "C:/path/cookies.txt"
#    被 Cloudflare 拦：--impersonate chrome（再不行加 --generic）

# 4. 提音频 + 拆帧（默认 1 fps、帧图最长边 960）
"$PY" "$S" prepare "项目名" --fps 1 --width 960
#    只做一项：audio / frames
#    用已有本地视频：--video "<DRIVE>/x.mp4"

# 5. 转写（GPU 自动）
"$PY" "$S" transcribe "项目名" --model base --language zh

# 6. 台词↔帧匹配（容差默认 ±2 秒）
"$PY" "$S" match "项目名" --fps 1

# 7. 看产物汇总 / 导出指定帧 / 识图
"$PY" "$S" manifest "项目名" --json
"$PY" "$S" export "项目名" --frames 1-20 --dest "<WORKSPACE>/out/素材"
"$PY" "$S" describe "项目名" --frames 1,50,120 --prompt "描述画面主体和文字"
```

所有子命令都支持 `--json`（放在子命令**后面**），便于 Agent 解析。`--root` 同样放子命令后。

## 参数速查

| 子命令 | 关键参数 | 说明 |
| --- | --- | --- |
| `download` | `--proxy` `--cookies` `--generic` `--impersonate chrome` | yt-dlp 三层兜底 |
| `prepare` | `--fps` `--width` `--video` | 音频 + 拆帧 |
| `frames` | `--fps 0.5` `--width 0` | fps 可小数；0=原分辨率 |
| `transcribe` | `--model tiny/base/small/medium/large-v3` `--language zh` `--device auto` | 首次用某模型要联网下载 |
| `match` | `--fps` `--tolerance 2` | fps 必须与拆帧一致 |
| `describe` | `--frames 1,3,5-10` `--prompt` | 需要 Ollama 在跑 |
| `export` | `--frames` `--dest` | 按 match.json 里的帧号导出 |

## 工作纪律

1. **先 `doctor`**：确认 `faster_whisper`、`torch_cuda`、`ffmpeg` 正常；Ollama 没跑时 `describe` 会失败，先启动 Ollama。
2. **fps 要一致**：拆帧和 `match` 用同一个 fps，否则帧号对不上。
3. **长视频别默认 1 fps**：1 小时视频约 3600 张。先估算，或 `--fps 0.2`（5 秒 1 帧）。
4. **转写语言**：已知中文就传 `--language zh`，准确率和速度都更好；不传则自动检测。
5. **GPU 被游戏占用**：`nvidia-smi` 看一眼；被占满时转写会明显变慢，告知用户。
6. **版权/条款**：只处理用户有权处理的视频；DRM（Widevine）无法下载，直接说明。
7. **不打印 cookie 内容**：`cookies.txt` 只传给 yt-dlp，不要读进上下文。

## 常见问题

- `下载失败`：看 stderr 的三次尝试错误。国外站点先加 `--proxy http://127.0.0.1:7897`；Cloudflare 403 用 `--impersonate chrome`；仍不行让用户导出 `cookies.txt`。
- `提取音频失败`：先 `doctor` 看 ffmpeg 路径；确认视频没损坏。
- `转写 0 段`：视频可能没有语音（纯音乐/环境音），属正常。
- `Library cublas64_12.dll is not found`：说明用了不完整环境；改用 `C:\py\python.exe`。
- `describe` 全部失败：Ollama 没启动，或 `qwen3-vl:8b` 没拉取。

## 实测

2026-11-23 在 `<DRIVE>\01-Media\G-视频素材库\yt_test`（3169 帧）和 `bili_40k_58s`（58 帧 + match.json）上验证了 `projects` / `manifest`；`doctor` 显示 CUDA 可用。
