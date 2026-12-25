# <WORKSPACE>\agents — 多 Agent 统一入口

> 2026-12-20 建。目标：E 盘作为本机所有 Agent 的工作区/数据枢纽；不改变各现有绝对路径，先用 junction 聚合入口，后续在应用关闭窗口期内把仍在 C 盘的 Agent 数据搬到 E 盘并重建 junction。

## 目录（入口）
| 目录 | 指向 | 说明 |
|---|---|---|
| `codex\home` | `<WORKSPACE>\CodexData\dotcodex` | Codex 主数据（`<HOME>\.codex` junction 也指向它） |
| `codex\documents` | `<WORKSPACE>\agentworkplace3\codex-documents` | Codex 会话工作区（`Documents\Codex` junction） |
| `codex\exports` | `<WORKSPACE>\CodexData\exports` | Codex 导出资产 |
| `cherry\app` | `<DRIVE>\cheerrry\Cherry Studio` | Cherry Studio 程序 |
| `cherry\skills` | `<HOME>\AppData\Roaming\CherryStudio\Data\Skills` | 技能源（`.claude\skills` 多数 junction 到此） |
| `kimi\app` | `<WORKSPACE>\ajinjin\Kimi Code` | Kimi Code 程序 |
| `kimi\data-E` | `<WORKSPACE>\KimiData` | Kimi 已有 E 盘数据 |
| `opencode\config` | `<HOME>\.config\opencode` | OpenCode 配置 |
| `opencode\workspace-memory` | `<WORKSPACE>\agentworkplace3\.opencode` | OpenCode 工作区记忆 |
| `dsh\workspace` | `<WORKSPACE>\agentworkplace2\dsh-workspace` | DeepSeek Harness 工作区 |
| `antigravity\app` | `<WORKSPACE>\tools\agy` | Antigravity CLI |

## 共享区（不在 agents 下，所有 Agent 共用）
- `<WORKSPACE>\brain`：AGENTS.md、facts.md、briefs/、surveys/、projects/
- `<WORKSPACE>\NoteVault`：织笔记
- `<WORKSPACE>\agentworkplace1`：运营/守护/工具/技能
- `<WORKSPACE>\agentworkplace2`：翻译/文献/工具（注意 `downloads` 286.85GB 是冷视频缓存，计划搬 I）
- `<WORKSPACE>\agentworkplace3`：项目/交付/3D/平台
- `<WORKSPACE>\agent-hub`：公共索引/归档
- `<WORKSPACE>\ml`：ComfyUI 与热模型缓存
- `<WORKSPACE>\数字资产归档`：资产目录/冷资料登记

## 待搬入 E（需先关闭对应 App，避免锁文件；改前备份）
1. **Cherry Studio**：`<HOME>\AppData\Roaming\CherryStudio`（约 7.2GB，含 Data 6.36GB）→ `<WORKSPACE>\agents\cherry\AppData`，原路径留 junction；程序 `<DRIVE>\cheerrry\Cherry Studio`（1GB）可选搬 `<WORKSPACE>\agents\cherry\app` 并更新快捷方式。
2. **Kimi Code**：`<HOME>\AppData\Roaming\kimi-code-app`、`<HOME>\.kimi-code`（1.72GB）→ `<WORKSPACE>\agents\kimi\...` 并留 junction。
3. **OpenCode**：`<HOME>\.local\share\opencode`（约 80MB）、`<HOME>\.cache\opencode`、`<HOME>\.local\state\opencode` → `<WORKSPACE>\agents\opencode\...`；需在无 OpenCode 会话运行时操作（当前会话由它承载）。
4. **DSH / Antigravity**：`.dsh` 为凭据目录（0.29GB）按敏感数据处理，若无必要不搬；Antigravity 配置 `.gemini` 很小可留 C 盘。

> 详细方案与验收见 `<WORKSPACE>\brain\briefs\20261220-E盘工作区整合方案.md`。
