---
name: reference-to-spec
description: 把三视图参考图解析成建模用的测量规格并做标定：自动切出正/侧/背全身视图、算 px/cm 身高标定、关键高度线、20 段宽度/深度表、色板；用 Blender 无头模式建三视图参考背板 + 分带体块 + 三正交相机，渲染后与参考叠图对比。当用户给三视图/角色设定图要开工建模、要"参考图怎么指导建模、量比例、做 blockout 对照、叠图检查"时用。Use for reference sheet parsing, calibration, blockout overlay in Blender.
---

# 参考图 → 建模规格（标定 + 体块 + 叠图）

把三视图参考图变成能用的工程输入，不做"看一眼凭感觉"。

## 流程（三步）

1. **测量**
   ```bash
   python <skill>/scripts/reference_measure.py <三视图.png> <out_dir> 165
   ```
   输出到 `<out_dir>`：`ref_front.png` / `ref_side.png` / `ref_back.png`（按连通域切出的三个全身人形）、`reference_spec.json`（px/cm、`view_px`、`landmarks`、`bands` 20 段宽深、`palette`、`notes`）、`reference_annotated.png`（高度线标注）。
   - 图底须是纯白/浅灰辅助线；阈值 `(max<190)|(max-min>28)`，背景带颜色时先换白底。
   - 只有单图/两视图时本脚本会因拿不到三个连通域报错，改做单图解析或补图。
   - `landmarks` 是启发式：颈/肩/裆/膝/踝自动，`prior: true` 的腰/髋为比例先验（手臂挡轮廓时），拿到结果要人复核。
2. **建标定场景**
   ```bash
   blender -b --python <skill>/scripts/blender_ref_scene.py -- <out_dir>/reference_spec.json <out_dir> <out_dir>/scene/ref_scene.blend <out_dir>/renders
   ```
   产出 `.blend`：`REF_front/side/back` 三张正交参考背板（按身高和脚底对齐）、`BLOCKOUT_loft`（每段椭圆截面的体块）、`CAM_front/back/side` 三正交相机；同时渲染 `block_<view>.png`（透明底）。
3. **叠图对比**
   ```bash
   python <skill>/scripts/make_overlay.py <out_dir> <out_dir>/renders <out_dir>/overlay
   ```
   产出 `overlay_<view>.png` 与 `overlay_compare.png`（体块红色半透明叠在参考上）。

## 可选第 4 步：三视图体素视觉外壳

```bash
python <skill>/scripts/voxel_shell.py <out_dir> <out_dir>/voxel 2.0
blender -b -P <skill>/scripts/blender_voxel_render.py -- <out_dir>/reference_spec.json <out_dir>/voxel/voxel_stats.json <out_dir>/voxel/voxel_shell.obj <out_dir>/voxel/renders
python <skill>/scripts/make_overlay.py <out_dir> <out_dir>/voxel/renders <out_dir>/voxel/overlay
```
voxel 中心投影到正/侧/背三张剪影、全在内才留 → 边界四边形网格 `voxel_shell.obj`（单位 cm，导入 Blender ×0.01）。2cm voxel 约 8k quad；它只是视觉外壳（凹面/遮挡/手指之类靠推断），下一步拿它当体量目标重铺四边面。

## 判读与坑

- 分带宽度取每高度最外沿（含手臂/裙摆/发）；肩以下体块偏宽是预期的，别当错。
- 侧视图按裁图中心对齐，躯干中线和它可能偏；要精确时把相机 y 对齐到侧视躯干中线。
- 参考图是成品姿势（非 A/T-pose）时，先量再转 A/T：只取关节位置与体积，别照搬褶皱。
- 叠图偏差 > 1–2px 带的位置回到模型改，不要靠缩放凑。
- 规格 JSON 写进 `out_dir` 后可以直接给 `modeling-standards` 做验收对照；大改前先存版本。
