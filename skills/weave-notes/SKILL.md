---
name: weave-notes
description: 用「织 · 概念画布」做全局笔记——产出 .weave.json 写入 <WORKSPACE>\NoteVault，而不是只交 Markdown。当用户说"做个笔记""整理成笔记""知识整理""画一张概念图/关系图""梳理时间线/过程""把这份研究存成笔记""记到织里""打开/看看笔记库"，或任务涉及结构化陈述、实体关系、跨画布对比时使用。也用于读写已有笔记、列出笔记库、校验/修复 .weave.json。
---

# 织 · 概念画布（全局笔记工具）

**「我们的笔记工具」= 织。正式笔记一律是 `.weave.json`，Markdown 只是给人看的附带说明。**

- 项目：`<WORKSPACE>\agentworkplace3\weave`（桌面快捷方式 / `http://localhost:5179`）
- 笔记库：`<WORKSPACE>\NoteVault`（环境变量 `WEAVE_VAULT` 可覆盖）
- 唯一权威约定：`<WORKSPACE>\NoteVault\_docs\AGENT-笔记约定.md`（本技能是它的可执行版；两者冲突时以约定文档为准）
- 类型定义：`<WORKSPACE>\agentworkplace3\weave\src\types.ts`
- CLI（同一份文件，MD5 一致）：`<WORKSPACE>\agentworkplace3\tools\weave_note.py` = `<HOME>\AppData\Roaming\CherryStudio\Data\Skills\weave-notes\scripts\weave_note.py`
- 校验/模板复用 `<WORKSPACE>\agentworkplace3\tools\weave_rebuild_lib.py`（`inspect_project` / `new_project`）；技能副本会自动回退到该目录导入

## 第一条：不要把笔记降级成 Markdown

工具列表里没有织的 MCP 也没关系——走下面的 API 或直接读写笔记库。只有"给人看的说明"才写 Markdown 放 `_docs/`。

## 写入的两条路（CLI 自动选）

CLI 会先探测启动器（`http://localhost:5179`）；在跑就走 API，没跑就直接写 `<WORKSPACE>\NoteVault`。

```bash
PY="C:/py/python.exe"
W="<HOME>/AppData/Roaming/CherryStudio/Data/Skills/weave-notes/scripts/weave_note.py"

"$PY" "$W" status                 # 启动器是否在跑、库里有多少笔记
"$PY" "$W" list --query 能源       # 找已有笔记
"$PY" "$W" info "能源/xxx.weave.json"   # 画布/实体/卡片/连线概况
"$PY" "$W" read "能源/xxx.weave.json" --out tmp_note.json   # 导出一份当模板
"$PY" "$W" new  "主题/名称.weave.json" --name 名称 [--template blank|investigation]
"$PY" "$W" init "主题/名称" --template blank [--force]   # 同上，自动补 .weave.json
"$PY" "$W" save "主题/名称.weave.json" --from tmp_note.json
"$PY" "$W" validate "主题/名称.weave.json" [--strict]   # 不带路径 = 校验整个库
"$PY" "$W" template --name 名称 [--template blank|investigation]   # 打印模板骨架
"$PY" "$W" delete "主题/名称.weave.json"   # 移入 .trash
```

- 所有子命令支持 `--json`（机器可读输出）；全局 `--vault 目录` 可覆盖 `WEAVE_VAULT`。
- `WEAVE_API=off` 可关闭 API 探测，强制本地文件读写（测试/排障用）。

- 路径规则：相对 `<WORKSPACE>\NoteVault`、必须以 `.weave.json` 结尾、不能含 `..` 或以 `.` 开头的目录（API 会拒绝）。
- `save` 会先做结构校验，再写库；校验不过会列出问题，不要硬写。
- 启动器没跑时，`save` 直接原子写文件；之后让用户点织的「笔记库 → 刷新」。

## 推荐流程

1. `status` + `list` 看有没有可复用的旧笔记。
2. `read` 一份结构相近的笔记当模板（比从零拼 JSON 稳）。
3. 改内容 → `save` → `validate`。
4. 需要给人看的摘要，再另写 Markdown 放 `deliverables/`，**不要**放进笔记库当正式笔记。

## 数据模型（version 3）

```
Project
├─ entities[]     全局实体：组织/人物/概念/地点/事件
├─ boards[]       画布：period（一段时间）或 process（一段过程）
│   ├─ cards[]    卡片：实体在某张画布的一次出现，或普通文字/图片卡
│   └─ links[]    画布内的关系：label / color / strength(-2..+2) / dashed
├─ assets{}       assetId -> dataURL（图片随 JSON 走）
└─ story          故事线网状图的自由层（positions/notes/links/edgeCards/layoutMode）
```

关键点：

- **实体是全局的，关系链是局部的**。同一实体在不同画布可以有不同角色和不同关系。
- **process 可以嵌套**：`parentId` + `branchId` + `order` 决定它在时间树里的位置；`branches[]` 是它的平行分支。
- 连线表达**陈述之间的关系**：支撑 / 前置 / 限定 / 反例 / 推论……尽量写 `label`，别只画无名线。
- 卡片坐标 `x/y/w/h` 是画布像素；写新卡时给合理间距（如 260×140，间隔 40）。
- 图片卡用 `assetId` 指向 `assets` 里的 dataURL。

最小骨架（`template` 打印 / `new`·`init` 会生成，`blank` 模板 = 根画布 + 「第一段」子画布，含 `sources`/`documentIds` 空数组；`investigation` 模板另带三个分支画布）：

```bash
"$PY" "$W" template --name 名称 --template blank
```

## 写法偏好（用户明确要求）

- **结构化，突出陈述之间关系**；不要拆成孤立的最小概念卡片。
- 优先用「过程 → 分支 → 时间段」组织，而不是一长串平铺卡片。
- 关系要带语义：用连线标签区分「支撑 / 前置 / 限定 / 反例 / 推论」。
- 同一主题的多份材料尽量复用实体 id，方便织做跨画布对比和实体轨迹。
- 实体命名用中文，保留英文原名到 `aliases`。

## 校验规则（`validate` 会检查）

单一校验源 = `weave_rebuild_lib.inspect_project`（结构错误阻止保存；布局/内容警告默认只提示，`--strict` 才失败）：

- `version === 3`；`id`/`name`/`rootId` 是非空字符串；`story`/`assets`/`entities` 类型正确
- `boards` 非空、id 唯一；`rootId` 指向根画布且其 `parentId` 为 null；父子无循环
- 每张画布 `kind` 是 `period|process`；`cards`/`links` 是数组；process 的 `branches` id 唯一
- 卡片 `kind` 是 `text|image`，`id` 全局唯一，`x/y/w/h` 为正数，`entityId`/`sourceIds`/`documentRefs`/`assetId` 有效
- 连线端点必须是本画布卡片 id，或 `edge__<linkId>`（关系→关系）；`strength` 在 -2..+2；空标签只是警告
- 警告：卡片重叠（>20px）、连线空标签、`branchId` 未在父画布分支登记

## 注意

- 不要改 `<WORKSPACE>\NoteVault\_docs\AGENT-笔记约定.md` 以外的地方来"同步约定"；各 Agent 的 USER.md 摘要由 `<WORKSPACE>\agentworkplace3\weave\tools\sync_agent_memory.py` 统一维护。
- 删除走 `delete`（进 `.trash`），不要直接 `rm`。
- 写库前先 `validate`；写库后 `info` 复查画布/实体/连线数量是否符合预期。
