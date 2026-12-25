---
name: gltf-asset-audit
description: GLB/VRM 资产体检：一条命令量出三角面/顶点/连通块/开放边/非流形边、材质槽/贴图尺寸、骨架与每顶点影响数、未加权顶点、包围盒与身高、扩展（VRM1/VRM0/humanoid 骨数/表情组）、非 ASCII 节点名，并对照面数预算出人话结论。当用户说"检查这个 glb/模型、面数多少、能不能进引擎、权重有没有问题、是不是 VRM、导出文件体检"时用。Use to audit .glb/.vrm files: tri count, topology, materials, textures, skin weights, VRM metadata, budgets.
---

# GLB / VRM 资产体检

## 用法

```bash
python <skill>/scripts/glb_audit.py <file.glb|.vrm> [--json out.json] [--budget pc|mobile|vrchat|none]
```

纯 Python + numpy（系统 `C:\py\python.exe` 即可），只读文件，不改资产。

预算档：`pc` 50k / `mobile` 5k / `vrchat` 32k（PC Excellent）三角面。

## 输出怎么读

- `tris / verts`：三角面与顶点；`components` 是连通块数（碎块多说明有悬浮碎渣）；`open_edges` 开放边（头发卡/平面卡片允许，封闭体应为 0）；`nonmanifold` >0 要修。
- `max_influences` > 4 → glTF/移动端不合格；`unweighted` > 0 漏权重；`badsum` 权重和不为 1。
- `bbox/height`：glTF 是 Y-up，身高看 Y 跨度（人类 1.6–1.9 m；cm 制差 100 倍）；pivot 是否在脚底看 bbox_min y≈0。导入 Blender 后是 Z-up。
- `extensionsUsed`：有 `VRMC_vrm` 是 VRM1（带 humanoid 骨数/表情组）；`VRM` 是 VRM0（老格式，要升 1.0 需转换）。
- `images`：贴图像素尺寸；4K 贴图在移动端会超内存。
- `FLAGS`：脚本按预算和基础规范标出的问题。

## 边界

- 不做 UV 重叠/texel density 检查（只看不了像素级）；.blend 内的拓扑/UV/权重用 `modeling-standards` 的 `check_blend.py`。
- Khronos glTF Validator 的 schema 级错误本脚本不查；要更严时用 `npx gltf-validator` 或导出工具自带的校验。
- 不自动修模型；修法回 Blender（mcp-for-blender / quad-retopology）。
