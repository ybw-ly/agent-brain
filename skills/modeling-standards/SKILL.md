---
name: modeling-standards
description: 3D 建模工程规范与验收：给出拓扑/环线/面数/变换/UV/texel density/贴图/命名/骨骼/权重/导出的成文数值，并在 Blender 无头模式下实测 .blend 模型是否达标（四边面比例、N-gon、非流形、UV 越界、变换未应用、骨数、顶点影响数、命名等）。当用户问"这模型符不符合规范、布线行不行、面数超没超、UV/命名/权重/导出检查"或要做建模工程验收时使用。Use for 3D modeling standards and QA in Blender: topology rules, polycount budgets, UV/texel density, naming, rig weights, export checks.
---

# 建模工程规范与验收（Blender）

两件事：**查表**（规范的成文数值）和**实测**（对 .blend 跑检查）。

## 1. 先查表

规范数值在 `references/standards.md`：拓扑（四边面/N-gon/非流形/极点/环线位置）、面数预算、变换与尺度、UV 与 texel density 与 padding、贴图、UE 命名前后缀、骨骼命名、权重要求、烘检查单、影视 USD/Alembic 管线。
做任何选型/评审先读它，不要凭印象报数；数值是可执行的验收线，不是"建议"。

## 2. 跑实测（Blender 无头）

脚本：`scripts/check_blend.py`。只看不改，不保存文件。

```bash
blender -b "<file.blend>" --python <skill>/scripts/check_blend.py -- [--json out.json] [--budget pc|mobile|vrchat|none]
```

会输出人话摘要 + JSON，包含：
- 每个网格：面数（tris/quads/ngons）、quad 比例、非流形边、边界边、零面积面、孤立点、UV 层数与越界比例、材质槽数、变换（是否未应用/负缩放）、尺寸、修改器
- 骨架：骨数、顶点组数；蒙皮网格：每顶点最大影响骨数、未加权顶点数、权重和偏离 1 的顶点数
- 命名：非 ASCII/空格检查
- 预算对照（--budget）：pc≈50k、mobile≈5k、vrchat=PC Excellent 32k

判读：
- quad 比例 < 0.9（可编辑角色）→ 回 `quad-retopology` skill 重铺。
- 非流形 > 0、N-gon > 0（导出前）、零面积面 > 0 → 先修再烘/导出。
- 每顶点影响 > 4 → glTF/移动端不合格；未加权顶点 > 0 → 权重漏了。
- 变换未应用 / 负缩放 / 缩放 ≠ 1 → 先 apply，再量尺寸（1.6–1.9 m 人类）。
- UV 越界比例 > 0 → UV 被打出 0–1，会影响贴图。

## 3. 规范怎么做成验收

- 用户给目标平台/引擎时，从表里挑对应预算；没给就报 pc 默认并标"项目预算待确认"。
- 评审里每条问题写：哪件、哪项、实测值、规范值、下一步改法。不做评分/编号。
- 不自动改模型；修法交给 `quad-retopology`、`blender-mcp` 或用户。
- 没跑的项（如引擎导入、烘焙效果）写"未测"。
