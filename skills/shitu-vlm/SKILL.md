---
name: 识图
description: 调用本地 Ollama 部署的 qwen3-vl:8b 视觉语言模型识别图片——OCR 提取图中所有文字并描述图片内容，全程本地 GPU 推理，图片不上传任何外部服务。当用户说"识图""读图""看图""OCR""图片文字识别""提取截图/照片里的文字""图片里有什么""看看这张图""描述这张图"，或要求理解、描述、翻译任何本地图片、截图、照片的内容时，使用本技能；只要任务涉及从图片提取文字或理解画面，即使用户没有明确说"识图"，也应使用本技能。
---

# 识图（本地 VLM 图片识别）

通过本机 Ollama 的 qwen3-vl:8b 视觉语言模型识别图片：提取图中文字（OCR）并描述图片内容。推理完全在本机 GPU（RTX 5070 Ti 16GB）上进行，图片不会离开本机，适合处理隐私或敏感图片。

## 依赖

- Ollama 服务：`http://127.0.0.1:11434`（安装目录 `%LOCALAPPDATA%\Programs\Ollama`）
- 模型：`qwen3-vl:8b`（6.1GB，已安装，推理时 100% 占用 GPU）
- 模型空闲约 5 分钟自动从显存卸载，之后首次调用有数秒冷加载，属正常现象

## 快速使用（推荐）

直接运行本技能自带的脚本。脚本会自动完成：服务健康检查 → 按需启动 Ollama → 按需拉取模型 → UTF-8 编码处理 → 调用模型，无需手工处理任何细节：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<HOME>\AppData\Roaming\CherryStudio\Data\Skills\shitu-vlm\scripts\shitu.ps1" -ImagePaths "图片路径1" "图片路径2" ...
```

参数（除 -ImagePaths 外均可省略）：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| -ImagePaths | 必填 | 一个或多个图片文件路径（png/jpg/jpeg/webp/bmp），支持相对/绝对路径 |
| -Prompt | 提取全部文字 + 描述内容 | 自定义提问，如 `-Prompt "图片里的表格有几行几列？"` |
| -Model | qwen3-vl:8b | 模型名，可换其他已安装的 VLM |
| -Server | http://127.0.0.1:11434 | Ollama 服务地址 |
| -TimeoutSec | 570 | 请求超时秒数（覆盖冷加载时间） |
| -KeepAlive | 10m | 模型驻留显存时长，连续识图时避免反复冷加载 |
| -Json | 关 | 打开则输出完整 JSON 响应（调试用） |

一次传多张图时，模型会把它们当作一组相关图片；需要逐图识别时应分次调用。

## 输出格式

脚本打印模型回复原文。在此基础上向用户汇报时：

1. 用户有具体提问 → 先直接回答
2. 需要完整文字 → 逐条列出图中所有文字（可标注所在区域，如"左上角标题"）
3. 不编造图中没有的文字；识别不确定处如实说明（如"小字部分可能为…"）

## 手工调用（脚本不可用时）

已验证的调用模式。两个关键点：请求体必须用 UTF-8 字节数组发送，控制台必须设为 UTF-8 编码——否则中文全部乱码：

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$img = [Convert]::ToBase64String([IO.File]::ReadAllBytes("图片路径"))
$body = @{ model = "qwen3-vl:8b"; prompt = "请读出图片中的所有文字并描述内容"; images = @($img); stream = $false } | ConvertTo-Json -Compress
$bytes = [System.Text.Encoding]::UTF8.GetBytes($body)
$r = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/generate" -Method Post -Body $bytes -ContentType "application/json; charset=utf-8" -TimeoutSec 570
$r.response
```

服务状态检查（无需 ollama 命令，直接 HTTP）：

- 服务是否运行：`curl http://127.0.0.1:11434/api/version`（返回 200 JSON 即正常）
- 已装模型：`curl http://127.0.0.1:11434/api/tags`
- 模型是否在 GPU 上：`curl http://127.0.0.1:11434/api/ps`

## 常见问题

- **服务未启动**：脚本会自动启动（后台 `ollama serve`）；正常情况下托盘程序 ollama app.exe 随开机自启
- **模型不存在**：脚本自动执行 `ollama pull qwen3-vl:8b`（约 6.1GB，视网速数分钟）
- **中文乱码**：脚本已内置 UTF-8 处理；手工调用务必按上面的 UTF-8 字节数组模式发送
- **响应慢**：首次调用含模型冷加载（约 5-15 秒）；显存被其他程序占用时可能退化，用 /api/ps 检查
- **调用报错**：加 `-Json` 看完整响应；确认图片文件存在、格式受支持（建议 png/jpg/webp）
