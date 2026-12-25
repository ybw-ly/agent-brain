# 建模工程规范 · 数值表（2026-12 调研，来源见 modeling-explore-20261223/SOURCES.md）

## 拓扑
- 四边面为主；导出前无 N-gon（>4 边）；封闭体非流形边 = 0、T-vertex = 0、零面积面 = 0、翻面/绕序一致。
- 极点（3/5 价）只放在平面/隐蔽处（胸、背、头顶、脚底、腋下靠里、耳后），变形区不放；变形区无 ≥6 价极点，每关节 ≤1 个 3/5 价极点。
- 环线：肘/膝 3 环（中间折、两侧保体积）；肩 2–3 环顺臂向；髋 2–3；颈 2；指每节 2（低模可省）；眼 ≥2 圈、口 3 圈同心环；鼻唇沟/眉/眼睑各有环。
- 硬表面：倒角宽 = 最小特征尺寸 1%–3%，段数 2–3；支撑环贴边 0.5%–2% 宽、外扩 2%–5%、凸角松弛环 8%–12%、凹角多一根收紧环；配 Weighted Normal；布尔后要手工整理布线。
- 卡线过密害处：AO 黑边 > 结构宽 15%–20% 或法线双影 → 删环。

## 面数 / LOD（参考口径）
- 移动 ~5k tri；主机 ~20k；PC ~50k（Atlas 口径）；Tripo 5k–30k。
- VRChat PC：Excellent 32k / Good 70k tri；材质槽 4/8；骨 75/150；贴图内存 40/75 MB。Quest：Excellent 7.5k、Good 10k、Medium 15k、Poor 20k。
- EA Create-a-Sim LOD0：全身 5,800 / 发型 4,000 / 上衣 3,300 / 鞋 800。
- Fortnite UEFN 角色 LOD0 26,000 顶点；第一人称手持道具 2,000–4,000 tri；hero 载具 20k+；Nanite 放宽静态网格。

## 变换 / 尺度
- UE：1 unit = 1 cm，人形 170–185 cm，Z-up；bind pose 全项目统一（A 或 T）；root 骨在原点、scale = 1；无负缩放、变换已应用；pivot 在脚底/底心。
- Unity：1 unit = 1 m；导出前 apply transforms。

## UV / texel density / padding
- UV0 = PBR/BaseColor；UV1 = lightmap（无重叠）。
- 接缝藏内侧（臂内、下巴、衣缝）；岛拉直、减拉伸；镜像岛重叠时偏移 1 个 UV 单位；利用率 75%–90%。
- padding（边距）：256:2 / 512:4 / 1024:8 / 2048:16 / 4096:16–32 px；多级 LOD 每降一级翻倍（2048 图 3 级 LOD → 岛间距 16px）。
- texel density（优先统一，不追绝对值）：俯视 2.56 px/cm 256 px/m；第三人称 5.12 px/cm 512 px/m；第一人称 10.24 px/cm 1024 px/m（hero 20.48）；角色按贴图预算：2K 一套常态、hero/过场 4K；硬表面示例目标 100 px/cm²（配 2048 图）。

## 贴图
- PBR 组：BaseColor、Normal（切线空间，导入 sRGB 关）、Roughness、Metallic、AO（可打包 ORM）。
- sRGB/线性通道分清；2048 常态、4096 hero。

## 命名（UE 口径）
- 前缀：`SM_` 静态网格、`SK_` 骨骼网格、`M_`/`MI_` 材质、`T_` 贴图、`BP_` 蓝图、`SKEL_` 骨架、`PHYS_` 物理资产、`MT_` morph。
- 贴图后缀：`_D`/`_BC`、`_N`、`_AO`、`_E`、`_R`、`_M`、`_ORM`。
- 碰撞：`UBX_`/`UCP_`/`USP_`/`UCX_[MeshName]_##`。
- 全英文、无空格/特殊字符、变体数字两位 `_01`。

## 骨骼与权重
- UE Mannequin：`root → pelvis → spine_01..05 → neck_01 → head`，`clavicle_l/upperarm_l/lowerarm_l/hand_l`，`thigh_l/calf_l/foot_l/ball_l`。
- Unity：Hips/Spine/Chest/LeftUpperArm…；Mixamo：`mixamorig:Hips…`；Godot：SkeletonProfileHumanoid；VRM1：hips/spine/head/±upperArm·lowerArm·hand·upperLeg·lowerLeg·foot（T-pose 初始化）。
- 小写 + 下划线 + `_l`/`_r` 后缀是通行约定。
- 权重和 = 1；每顶点 ≤4 影响（glTF 1 组 4，UE 默认 4、桌面 hero 可 8、移动端 4）；无未加权顶点；导出不含 end bone/helper null；IK/twist 骨按 `ik_foot_*`、`twist_*` 命名；骨架层级一致才可共享；变形骨 30–70（含指）。

## 导出前质检单
变换/负缩放、重复顶点、孤立点、零面积面、翻面、法线/切线/平滑组、非流形、UV 重叠/拉伸/通道、材质槽顺序、贴图色彩空间/alpha、LOD、碰撞、pivot、命名与层级、尺寸、导入日志。

## 影视管线
Maya 建模/UV/绑定（cm）→ USD（ASCII 学结构→二进制生产）→ Houdini Solaris LookDev（×100 转 m）；USD 管 layer stack + variant + purpose（proxy/render/LOD），每部门只发布自己的层；动画/模拟/Groom 走 Alembic 缓存。
