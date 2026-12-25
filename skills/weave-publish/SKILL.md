---
name: weave-publish
description: 把织笔记（<WORKSPACE>\NoteVault 的 .weave.json）导出成自包含 HTML 快照（只读、无脚本无外链），作为文件丢进公开讨论组（跑团 QQ 群等）给大家看。当用户说"丢群里""快照""HTML快照""发个只读页到群里""把笔记给群友看"，或话题涉及群共享笔记、腾讯文档替代方案时使用。主路 = 织应用内一键导出（launcher/snapshot.cjs + SnapshotDialog）；Agent 代劳用会话内浏览器或 CLI。含隐私机审、剧透过滤、KP 机密硬开关、安全纪律（不内网穿透、不存登录态）。
---

# weave-publish — 织笔记 → HTML 快照 → 群内只读共享（安全流水线）

> 定位：群共享 = **自包含 HTML 快照文件**丢进群（QQ 群文件即可），群友浏览器打开只读看。
> **严禁**用内网穿透把织挂进群（=把家里机器开成公网页）；此红线优先级最高，用户提了也要先劝阻。
> 2026-11-27 起不再走 docx/腾讯文档路线（用户已否决，理由：可读性差）。

## 织应用内一键入口（首选，用户操作）

- **入口 A**：笔记库弹窗每个笔记行的「HTML快照」按钮
- **入口 B**：顶栏「导出 ▾」→「HTML 快照（发群里只读看）…」（要求笔记已保存进笔记库）
- 弹窗能力：玩家版/整份双模式、画布勾选（根画布锁定）、隐私机审、剧透卡剔除、残留真相嫌疑清单、审计全文复制、「下载 .html 快照」、「复制群发提示语」
- **快照形态（same as 工具）**：吸顶分层树目录（按 branch） → 每画布空间重构图（原坐标卡片 + SVG 连线标签/颜色/虚实/箭头，展折可控制、可缩放） → 逐卡文字解读；英文板概要在玩家模式下与剥画布同则受检
- 代码：后端 `<WORKSPACE>\agentworkplace3\weave\launcher\snapshot.cjs`（`/api/snapshot/scan | html`）；配置 `launcher/snapshot-config.json`；前端 `src/components/SnapshotDialog.tsx`

## Agent 代劳路径

1. **会话内浏览器**：打开织（5179）→ 走入口 A/B → 下载产物 →告诉用户文件在哪发群。
2. **CLI（备用，无 UI 场景）**：
   ```bash
   C:/py/python.exe "<HOME>/AppData/Roaming/CherryStudio/Data/Skills/weave-publish/scripts/weave2tencent.py" audit|push "相对路径.weave.json" --mode players|full
   ```
   产物落 `<WORKSPACE>\wor3\deliverables\weave-publish\<名>_<mode>_<时间戳>\`，取其中的 .html；docx 部分闲置不用。
3. 或直接起 launcher 实例调 `/api/snapshot/html?file=...&mode=...`（测试用 PORT 别占 5179）。

## 安全铁律（不能省的）

1. **先机审后可发**：隐私命中（路径/URL/邮箱/长数字/凭据词/联络词/内嵌图）>0 就别发，先清理。
2. **剧透=内容安全事故**：KP 机密笔记（Lover in the Ice 已在 snapshot-config.json 封 `blockPlayers`）严禁玩家版；KP 全局导图出玩家版必须人工过"残留真相嫌疑"清单（机检是网不是保证）；发给玩家群优先让玩家只看"人/地点/组织"类画布。
3. **快照与主库分叉**：HTML 是静态镜像，群里不会改到你库里的文件（这正是只读的意义）；更新=重新导一版重发。
4. **快照自身安全**：CSP `default-src 'none' + style-src unsafe-inline`，无脚本、无外链、无图片外发、referrer 不出——天然不被用来探测分享者网络。
5. **凭据零落盘**：代劳模式全在会话内可见浏览器/本地 CLI，不存任何群账号登录态；不做定时自动发群。
6. 附录模组原文默认 board 级剔除，不发公开群。
