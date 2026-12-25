# skills/ — 技能索引

> 这里**不复制技能本体**，只放索引和判断"该用哪个"的线索。
> 技能本体有两份，必须一致：
> - 源：`<WORKSPACE>\agentworkplace1\skills\<name>\SKILL.md`
> - 部署：`<HOME>\AppData\Roaming\CherryStudio\Data\Skills\<name>\SKILL.md`

## 现有技能（27 个）

| 类别 | 技能 |
|---|---|
| 笔记 / 内容 | weave-notes、weave-publish、doc-extract、batch-ocr、shitu-vlm、local-translate、epub-translate-batch |
| 媒体 | video-studio、video-vlm、sd-batch、batch-download |
| 桌面 / 系统 | chime、everything-search、spacesniffer、huorong-security、sky-desktop、cherry-computer |
| 外部执行器 | codex-exec、antigravity-exec、code-mate-github-copilot、code-mate-antigravity、dsh-minimal |
| 基础设施 | cherry-browser、cherry-tool-guide、find-skills、skill-creator、office-transform |

## 选型速查

- 要写笔记 → `weave-notes`（不要直接写 Markdown）
- 要发群 → `weave-publish`（织的 HTML 快照）
- 要读 PDF/文档 → `doc-extract`（扫描件走 `batch-ocr` / `shitu-vlm`）
- 要让别的 Agent 干活 → `codex-exec` / `antigravity-exec`
- 要操作浏览器 → `cherry-browser`
- 要操作桌面应用 → `cherry-computer` / `sky-desktop`
- 找不到技能 → `find-skills`

## 加新技能的规矩

1. 先 `skill-creator` 生成骨架，description 要写"什么话会触发它"。
2. 写完复制到部署目录，比 MD5。
3. 在这里的表格加一行。
