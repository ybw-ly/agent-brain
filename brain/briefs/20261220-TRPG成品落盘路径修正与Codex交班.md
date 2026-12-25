# TRPG 成品落盘路径修正 + Codex 交班（2026-12-20 15:40）

## 背景
用户指出（并由本会话实测确认）：Codex 当前活跃会话把 **07C–07F / 08 新成品**写到了
`<WORKSPACE>\agentworkplace1\TRPG-全场景制作\全场景版\`（工作盘），而不是迁移后的正式成品库
`<DRIVE>\03-Assets\TRPG-1214\全场景版\`；TRPG Hub 只索引 `<DRIVE>\03-Assets\TRPG-1214`（`config\local_roots.json`），所以新成品在 Hub 里看不到。
正确约定（用户 15:35 明确）：**工作目录留在 E 盘，成品统一落 I 盘**。

## 已执行（15:37–15:40，只读核对后操作；Codex 已先停）
1. 停止正在写文件的 Codex：`taskkill /PID 47520 /T /F`（Codex 桌面 app host 树，含 app-server/exec-server/node_repl）+ 此前停掉 CLI PID 46468 树；确认之后 15:36:53 起无新写入、无 `codex.exe`/`ChatGPT.exe`/`node_repl` 残留（仅剩 `codex-windows-sandbox-service.exe`）。
2. 备份 I 盘旧文件到 `<WORKSPACE>\agentworkplace1\TRPG-全场景制作\work\backup-to-I-20261220\`：
   `IT-开团目录.html.before`、`IT-进度.md.before`、`死寂行星跨区主持台.html.before-urlfix`、`migrate.log`。
3. 把 E 盘 `全场景版` 新增成品合并进 I 盘 `<DRIVE>\03-Assets\TRPG-1214\全场景版\`（robocopy /E /COPY:DAT，逐项 SHA/字节核对一致）：
   - `分区制作中\07 死寂行星 · 卫星荒原与殖民地\`（107 文件 / 251.15 MB）+ 同名 zip（251.2 MB）
   - `分区制作中\07 死寂行星 · 地表行程\`（113 / 221.07 MB）+ zip（221.1 MB）
   - `分区制作中\07 死寂行星 · 坠船与红塔\`（53 / 35.43 MB）+ zip（35.4 MB）
   - `分区制作中\08 绞肉机 · 路线核对\`（47 文件 / 22.98 MB，**仍在制作中，尚无成品 zip**）
   - 根目录：`07 死寂行星 · 联合开团包（制作中）.zip`（926.3 MB）、`开团目录.html`、`死寂行星场景核对.html`、`死寂行星跨区主持台.html`、`进度.md`
4. 修复 HTML 链接：`<DRIVE>\...\全场景版\死寂行星跨区主持台.html` 的 19 个 `file:///<WORKSPACE>/...` 绝对链接改写为 `file:///<DRIVE>/03-Assets/TRPG-1214/全场景版/...`；校验 30 个 file 链接 0 缺失、E 引用 0；`开团目录.html` 25 个相对链接 0 缺失。
5. 更新 `<DRIVE>\03-Assets\TRPG-1214\全场景版\进度.md` 的「工作路径变更」：工作目录 E、成品 I、E 的 `全场景版` 为 Junction、分层版只读。
6. E 盘把原实体 `全场景版` 移到 `work\backup-E-全场景版-20261220\` 留作备份，然后建 Junction：
   `<WORKSPACE>\agentworkplace1\TRPG-全场景制作\全场景版` → `<DRIVE>\03-Assets\TRPG-1214\全场景版`
   验证：`Get-Item` LinkType=Junction、Target 正确；从 E 工作区执行 `Path('全场景版/分区制作中').resolve()` → `<DRIVE>\...\全场景版\分区制作中`；经 Junction 写入测试文件在 I 盘可见并已清理。
7. 迁移后 I 盘 `全场景版`：**2705 文件 / 15.10 GB**；旧 01–06、05 八个分区、07A 阿列克西斯号、07B 漂流船与跃迁异常均保留未动。

## 对 Codex 下一轮的影响（不用改脚本）
- 所有脚本里的相对路径 `Path('全场景版/...')` 经 Junction 自动落到 I 盘；**严禁删除/替换掉 E 盘那个 Junction，也不要在 E 盘再建实体 `全场景版` 目录**。
- `work/full`（脚本、模板、暂存、`.bak`、生图 `gen=Path('<HOME>/.codex/generated_images/01a27331-…')` 物理在 E 盘 `<WORKSPACE>\CodexData\dotcodex\generated_images`）留在 E 盘不动。
- `分层版` 仍在 E 盘、仅作旧素材来源，只读；不要回写。
- `catalog_live.py` 的 `archive=Path('<DRIVE>/03-Assets/TRPG-1214/全场景版')` 与 `root.parent` 现在指向同一 I 盘实体目录，运行后可正常更新目录（已实测目标目录可写）。
- 08 绞肉机当前进度：`work/full/build08.py` 15:32 修改、`meat/disp.png` 15:36 等；成品目录 I 盘已有 47 文件（`主持台.html`、`玩家/…`、字体手卡、素材对照/配图进度/遭遇速查 等），**尚未生成 08 zip/最终验收**；下一轮从 `work/full` 现有进度续做，先确认 `build08.py`/`meat8_*.src` 是否需要补图。
- **建议换新 Codex 会话**：当前会话 rollout 已 6.4 GB（12-14 起、2 亿+输入 tokens），继续用容易慢/重复重建；新会话先读本文件、`全场景版\进度.md`、`work/full/dead/核对进度.md`。

## 遗留/建议
- `work/full` 4.54 GB（含 3.10 GB `.bak`，920MB×2 `联包-*.zip.bak`、多份 100–220MB `地表-*.zip.bak`）；`generated_images` 当前会话 4.43 GB（全目录 7.47 GB）——**未清理**（等用户确认清理策略；建议只保留最新 zip、`.bak` 超过 N 天清）。
- 旧 E 实体 `全场景版` 备份 `work\backup-E-全场景版-20261220\`（1.96 GB）暂留作回滚，验证无误后可删。
- 代码/脚本 0 修改；回滚：删 E Junction → 把 `work\backup-E-全场景版-20261220` 移回 `全场景版`，并用 `work\backup-to-I-20261220\IT-*.before` 恢复 I 盘 `开团目录.html`/`进度.md`，删除 I 盘新增 07C–07F/08 项（按需）。
