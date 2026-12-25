---
name: sd-batch
description: 跑团暗精灵 SDXL 批量出图（diffusers 直出，绕过 ComfyUI）。当用户要生成或批量生成暗精灵（Drukhari 风格）战术地图、怪物立绘、跑团素材图，或修改 <WORKSPACE>\agentworkplace1\sd-batch 出图任务/提示词时使用。
---

# 暗精灵 SDXL 批量出图（diffusers 直出）

在 `<WORKSPACE>\AI\ComfyUI\venv` 环境用 diffusers 加载本地 SDXL base 1.0 批量出图，绕过坏掉的 ComfyUI/torchvision。运行脚本和任务配置都在 `<WORKSPACE>\agentworkplace1\sd-batch\`，已就绪，无需重新安装。

> 路径修正 2026-11-26：原描述中的 `<WORKSPACE>\AI\sd-batch` 从不存在（历史笔误）；唯一正版仓库在 `<WORKSPACE>\agentworkplace1\sd-batch`（脚本/config/ipadapter 资产），模型权重仍在 `<WORKSPACE>\AI\ComfyUI\models`。

## 核心命令

```bash
"<WORKSPACE>/AI/ComfyUI/venv/Scripts/python.exe" "<WORKSPACE>/agentworkplace1/sd-batch/generate.py" "<WORKSPACE>/agentworkplace1/sd-batch/config.json"
```

- 单张约 8 秒（RTX 5070 Ti 16GB），12 张约 2 分钟。
- 第一次跑会从 huggingface.co 拉取 SDXL 的 tokenizer/配置（已缓存于 `<HOME>\.cache\huggingface\hub\`），以后离线可跑。

## 用户要求新图时的工作流

1. **读现有** `<WORKSPACE>\agentworkplace1\sd-batch\config.json`，理解任务格式。
2. 按需**新增/修改任务条目**（UTF-8 JSON，`output` 用绝对路径含中文文件名）：
   - `type`：`map`（战术地图）或 `monster`（立绘），仅标注。
   - `width`/`height`：地图 1024×1024，立绘 832×1216（竖版全身）。
   - `resize`：可选 `[w,h]`，出图后缩放（地图 1024²→1120²）。
   - `prompt`：英文提示词。地图加 `top-down view, tactical battle map, dark elf Drukhari city`；立绘加 `full body, full-length shot, standing pose, centered, dramatic lighting`，前缀 `masterpiece, best quality, dark fantasy, Warhammer 40k Drukhari dark elves, grimdark`。
   - `negative_prompt`：省略时用脚本内置默认（lowres/bad anatomy/watermark 等）。
   - `steps`/`guidance_scale`：默认 30 / 7.0。`seed`：缺省随机，可固定复现。
   - 若用户给中文怪物名，把名字翻译成英文描述填入 prompt，文件名保持中文。
3. **运行命令**出图，确认每张 `[N/M] 完成` 且无报错。
4. 向用户汇报输出路径。

## 环境关键坑（不要改）

- **裸 `python` 是坏的 Windows Store 桩**，必须用 `<WORKSPACE>/AI/ComfyUI/venv/Scripts/python.exe`。
- **`venv\Lib\site-packages\torchvision.bak`**：torchvision 二进制与 torch 2.10 不匹配、导入即崩，已改名停用。diffusers/transformers 走 PIL 回退，正常工作。**不要恢复或重装它**。
- **不要设 `HF_ENDPOINT=hf-mirror.com`**：会导致 huggingface_hub 元数据校验报 `FileMetadataError`。官方 `huggingface.co` 的 Python HTTP 栈可直连（curl 不行）。
- 版本钉死：torch 2.10.0+cu128、transformers 4.57.6、tokenizers 0.22.2、huggingface_hub 0.36.2、diffusers 0.39.0、accelerate 1.14.0。
- 系统内存紧张时脚本自动重试（`MemoryError`/显存 OOM 各有处理），但最好别同时开太多占内存应用。

## 模型与输出

- 模型：`<WORKSPACE>\AI\ComfyUI\models\checkpoints\sd_xl_base_1.0.safetensors`（本地 6.6GB，无 LoRA）。以后要加 LoRA 放 `models\loras\` 并在脚本中加载。
- 输出目录：
  - `<DRIVE>\03-Assets\G-跑团素材\暗精灵战术地图\`（1120×1120 方形，`_01`~`_12`）
  - `<DRIVE>\03-Assets\G-跑团素材\暗精灵怪物立绘\`（832×1216 竖版，`_01_次元毒蛇`~`_06_毒液漩涡`）
  - `<DRIVE>\03-Assets\G-跑团素材\暗精灵怪物token\`（700×700 旧方形 token）
- 全部为全不透明 RGBA PNG。同名文件重复运行会被覆盖。

## 调试

- 看脚本逻辑直接读 `<WORKSPACE>\agentworkplace1\sd-batch\generate.py`（模型加载 `from_single_file`、fp16、VAE slicing/tiling、OOM 回退 CPU offload、每图 3 次重试）。
- 完整自包含说明见 `<WORKSPACE>\agentworkplace1\sd-batch\README.md`。
