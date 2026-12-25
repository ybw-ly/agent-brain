---
name: opencode-tool-guide
description: OpenCode（社区开源版 CC）的使用速查：配置位置、CLI/TUI 命令、MCP 与技能加载、权限与排障。当需要操作 OpenCode 自身配置、切换模型、重载 MCP、排查技能不生效、或不确定该用哪个内置/外部工具时使用。
---

# OpenCode Tool Guide

OpenCode v2（MIT，`anomalyco/opencode`）是本机的主力 coding agent。本技能替代 Cherry 专属的 cherry-tool-guide。

## 配置位置（Windows）

- 全局配置：`<HOME>\.config\opencode\opencode.jsonc`
  - `model` 默认 `deepseek/deepseek-flash`（1M ctx，tools ✓）
  - `instructions: ["<WORKSPACE>/brain/AGENTS.md"]` 加载全局规则
  - `mcp.servers` 配置 MCP（local/remote）
  - `permissions`：shell 默认 ask；`git push` / `rm -rf` / `del /s` / `format` deny
- TUI 设置（主题等）：`<HOME>\.config\opencode\cli.json`
- 全局中文/行为约定：`<HOME>\.config\opencode\AGENTS.md`

## 技能与指令来源（自动发现）

- 技能：`~/.claude/skills/<name>/SKILL.md`（兼容 Claude Code 目录）、`~/.agents/skills`、`~/.config/opencode/skills`
- 指令：全局 `~/.config/opencode/AGENTS.md`；无 AGENTS.md 时回退 `~/.claude/CLAUDE.md`；项目 `AGENTS.md`
- 本机 26 个技能是到 `<HOME>\AppData\Roaming\CherryStudio\Data\Skills\<name>` 的**目录 junction**（改源即生效，不要改链接目标）。
- 3 个 Cherry 专属技能已用 `opencode-tool-guide` / `browser-automation` / `desktop-automation` 替代。

## 常用命令

| 目的 | 命令 |
|---|---|
| 交互界面 | `opencode`（建议在项目目录里跑，别在家目录） |
| 单次提问 | `opencode run --model deepseek/deepseek-flash "问题"` |
| 脚本/CI | `opencode run --format json "..."` |
| 列模型 | `opencode models` |
| MCP 状态 | `opencode mcp list`（项目目录下跑；重启后等 15–20s 再查） |
| 重载配置 | `opencode reload`（改完 opencode.jsonc 必跑） |
| 后台服务 | `opencode service status / restart` |
| 会话 | `opencode session list` |

## 工具路由

- 读/写/搜索文件、跑命令：用 OpenCode 内置工具（可读写任意路径）。
- 联网检索：内置 `fetch` MCP（`mcp-fetch-server` 的工具 fetch_html/fetch_markdown/fetch_txt/fetch_json）；另有 `context7` MCP 查库文档。
- 浏览器：`chrome-devtools` MCP（见 `browser-automation` 技能）。
- 桌面应用：`sky-desktop` 技能（见 `desktop-automation`）。
- Python 执行：`uvx mcp-run-python stdio`（Pyodide 沙箱，依赖 Deno）。

## 排障要点

- 配置改了不生效 → `opencode reload` 或 `opencode service restart`。
- `mcp list` 显示空 → 确认在项目目录跑、重启后等 15–20s。
- `opencode mcp add` 会重写 jsonc，改前先备份。
- 凭据：`DEEPSEEK_API_KEY` 在用户级环境变量（同值也存于 `~/.dsh/.credentials.yaml`）。
