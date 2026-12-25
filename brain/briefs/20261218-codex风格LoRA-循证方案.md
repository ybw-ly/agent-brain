# Codex 风格 LoRA（codex tag）· 社区循证与方案（2026-12-18）

> 目标：把 Codex 图像生成模型的画风，炼成 WAI Illustrious（waiIllustriousSDXL_v170）上可用的**风格 LoRA + 触发词**（暂定 `cdxsty`）。
> 状态：仅调研与方案，尚未动数据 / 未开训。

## 0. 素材现状（本地实测）
- `<HOME>\.codex\generated_images`：11 个目录，**2613 张，7.74 GB**。
- 用户指定的 `01a277e7-b618-7552-b50b-e2a58adbfc2b`：**286 张 PNG，606 MB**；md5 无重复；204 张 1536×1024 + 82 张 1024×1536。
- 抽 24 张拼图看：半写实 CG 动漫风；**三视图设定稿和场景图混杂**；主体几乎全是 solo 女性（题材/性别多样性不足）。
- 训练设施：`<WORKSPACE>\ml\lora\venv` + ai-toolkit（12-17 冒烟通过：rank 32、1024、gradient checkpointing、EMA on → **8.7 s/it，~9.5 GB 显存**）。
- 底模：`<DRIVE>/ml/models/checkpoints/waiIllustriousSDXL_v170.safetensors`。

## 1. 社区循证（结论 + 来源）
| 主题 | 社区做法 | 来源 |
|---|---|---|
| 数据集规模 | Style LoRA 最少 10–15 张、典型 **20–50**；风格需要更多样本增强泛化 | andrewaltimit（表）；Civitai 25645（~50 张够）；SeaArt |
| 数据集质量 | 不要黑白图、不要低清（Illustrious 以 1024 为前提）；"内容一致、其余多样" | Civitai 25645；Civitai 7777 |
| 多样性 | 主体/构图必须变化，否则模型学到的是内容不是风格 | andrewaltimit；perfectgf/lora-dataset-studio |
| Caption | Style 只描述**内容**（主体/场景/动作），**不写风格词**——风格靠"没被写出来"学进 LoRA | Scenario；modeltrends；PerfectGF |
| 触发词 | 要设；用唯一的专有词更安全 | Civitai 25645；nomadoor |
| 步数 | ~3000 步 @ bs1（Illustrious）；1500 步/概念也可；约 50 步/张 | Civitai 25645；night-dev；Civitai 850658；PerfectGF |
| rank/alpha | 16/8 对角色已够；风格可 32/32；**alpha=rank 是中性默认**，alpha=rank/2 等于步长减半 | nomadoor；night-dev；Civitai 25645；andrewaltimit |
| 学习率 | 7e-5 – 1e-4；Prodigy + cosine（kohya 口径 UNet/TE 0.5） | night-dev；Civitai 25645 |
| noise offset | 一般 0.04；强风格 0.05；弱风格 0.03（改善明暗/对比） | Civitai 25645；kohya 文档 |
| shuffle tags | 开；keep tokens ≥1 保护触发词位置 | Civitai 21257；note.com |
| Text Encoder | 多数指南只训 UNet；有指南说风格可设 TE LR=0；也有用 Prodigy 同时训 TE 的——**有分歧** | AICU notebook；Civitai 25645 |
| 跳过采样 | `skip_first_sample: true` / `disable_sampling: true` | ai-toolkit issue #321 / BaseSDTrainProcess |
| EMA | 可关（`ema_config: {use_ema: false}`，config 默认即 off） | ai-toolkit config_modules；DeepWiki |
| 显存/offload | SDXL 16G 不需要量化/offload；layer offloading 会把速度打到 30–45 s/it（4090 50–60% offload） | PR #720 性能表 |
| 防空跑 | save_every 小一点（上次 250 没等到就蓝屏，白跑） | 12-17 事故（本机） |

## 2. 推荐方案（五阶段）

### Phase A · 数据策展（~0.5–1h，脚本可自动化）
1. 池子先用 286 张那个目录；不足再扩 2613 张。
2. 过滤：多视图/三视图拼版（排除，或打 `character sheet, multiple views` 标——但风格 LoRA 建议**直接排除**）、含文字/水印、纯色底设定稿——这些是**构图**不是**画风**。
3. 去重：md5 已 0 重复；再做 pHash 近重复跨目录查。
4. **补多样性**：用 Codex 同风格补 20–30 张非女性主体（男、群像、风景、物件、动物）——否则 LoRA 会绑死成 "1girl/美女风"。
5. 选 **60–100 张**，保留原分辨率（1536×1024 / 1024×1536），ai-toolkit 自动分桶。

### Phase B · 打标（~1h）
- 工具：WD14（`wd-eva02-large-tagger-v3`，需下载）或本机 qwen3-vl:8b 生成内容 caption。
- Caption 只写内容：`1girl, solo, long hair, red dress, dancing, stage, night ...`
- **不写风格词**（CG / semi-realistic / realistic / 3d / photorealistic / gradient 等）。
- 触发词用**非词 token**：`cdxsty`（别用 `codex`——CLIP 词表里是常见词，有既有语义）。caption 前置 `cdxsty, ...`。

### Phase C · 训练配置（改 `<WORKSPACE>\ml\lora\heroine\train_heroine_lora.yaml`）
| 项 | 建议 | 相对上次的改动 |
|---|---|---|
| 底模 | waiIllustriousSDXL_v170 | 不变 |
| linear / alpha | 32 / 32（或 16/16） | 上次 32/16（等效步长减半）→ 改 alpha=rank |
| steps | 2000–3000（bs1） | 上次 1500 |
| lr / opt | 1e-4 / adamw8bit（或 Prodigy + cosine） | 不变 / 备选 |
| noise_offset | 0.04 | 新增（本机代码支持） |
| shuffle_tokens / keep_tokens | true / 1 | 上次 false → 新增 |
| train_text_encoder | false | 不变（有分歧，首轮 unet-only） |
| EMA | **off** | 上次 on → 关（省显存 + 20–30%） |
| save_every / keep | **100 / 10** | 上次 250 → 防蓝屏白跑 |
| sample | `skip_first_sample: true`；sample_every 500（或 `disable_sampling: true`） | 上次 baseline 采样花了 ~90s |
| 分辨率 | 1024 桶 | 不变 |
| 预估 | ~7–8.7 s/it → 2000 步 ≈ 4–5h；1500 步 ≈ 3–3.6h | — |

- 训练期间**不同时跑 ComfyUI 队列**（12-17 实测：被抢卡后 19s/it → 546s/it）。
- 蓝屏 BugCheck 3b（c0000017）与 12-16 同签名，根因未查；多存盘就是保险。

### Phase D · 验证
- 6 个固定 seed prompt（女 / 男 / 群像 / 风景 / 物件 / 近景），每个跑 关 LoRA / 0.6 / 0.8 / 1.0 四档 → contact sheet。
- 看：笔触/上色/线条是否一致复现、是否只换了画风不换内容、是否过拟合（吐训练图原样）。
- 对每个 save 点抽测，挑最优步数。

### Phase E · 部署使用
- `output/<job>/<job>.safetensors` → 复制到 `<DRIVE>/ml/models/loras/`（ComfyUI extra_model_paths 指向 `<DRIVE>/ml/models`）。
- ComfyUI：`LoraLoader`（clip+model），强度 0.7–1.0，prompt 前缀 `cdxsty, ...`。
- 命名 `codex_style_v1.safetensors`；保留 v2/v3 对照。
- 发布/分享注意风格来源与版权。

## 3. 来源
- https://civitai.com/articles/25645/optimal-parameters-for-style-lora-training-on-the-illustrious-model-civitai
- https://civitai.com/articles/26667/lora-training-guide-sdxl-or-pony-or-illustrious-ai-toolkit
- https://civitai.com/articles/24648/lora-training-guide-sdxl-or-pony-or-illustrious-kohyass
- https://civitai.com/articles/21257/lora-training-parameters-guide-for-sdxl-illustrious-civitai-on-site-trainer
- https://civitai.com/articles/7777/detailed-flux-training-guide-dataset-preparation
- https://night-dev.com/en/blog/ai-toolkit-illustrious-sdxl/
- https://comfyui.nomadoor.net/en/notes/ai-toolkit-sdxl-lora-training/
- https://andrewaltimit.github.io/Documentation/docs/ai-ml/lora-training.html
- https://help.scenario.com/articles/5782148871-advanced-captioning
- https://github.com/ostris/ai-toolkit/issues/321
- https://github.com/ostris/ai-toolkit/pull/720
- https://github.com/ostris/ai-toolkit/blob/main/toolkit/config_modules.py
- https://deepwiki.com/ostris/ai-toolkit/17.2-ema-and-weight-averaging
- https://huggingface.co/SmilingWolf/wd-eva02-large-tagger-v3
- https://github.com/kohya-ss/sd-scripts/blob/main/docs/train_network_advanced.md
