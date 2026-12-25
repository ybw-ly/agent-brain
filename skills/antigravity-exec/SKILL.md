---
name: antigravity-exec
description: 把本机 Google Antigravity CLI（agy）当作外部执行器调用——用 `agy -p` 非交互跑任务、拿 JSON/JSON Schema 结构化结果、复用 MCP 与技能，并接进现有 Codex/Copilot/dsh 工作流。当用户说「让 Antigravity 跑」「用 agy 干」「Google AI Pro 的 agent」「Gemini CLI 的替代」「让 Gemini 4 Argon/Claude 5.5 评审/重构/做长上下文分析」「把 MCP 挂给 Antigravity」时使用。注意：Google AI Pro 已不能再用 Gemini CLI，2026-06-18 起由 Antigravity CLI 接替。
---

# Antigravity CLI 外部执行器

本机目标形态：**Antigravity CLI (`agy`)** + Google AI Pro + 已登录的 Google 账号。它是 Google 在 2026-06-18 之后给 AI Pro/Ultra 用户的官方终端 agent，和 Antigravity 2.0 桌面版共用同一套 agent harness。

## 0. 一句话用法

```bash
PY="C:/py/python.exe"
S="<HOME>/AppData/Roaming/CherryStudio/Data/Skills/antigravity-exec/scripts/agy_run.py"

PYTHONIOENCODING=utf-8 "$PY" "$S" \
  --prompt "分析 <WORKSPACE>/agentworkplace3 这个仓库的结构，指出三个最值得重构的模块" \
  --cwd "<WORKSPACE>/agentworkplace3" --mode plan --timeout 900
```

包装器已经处理：stdin 关闭（否则 `agy -p` 会挂住）、JSON 解析、超时、ANSI 清理、AGY_ERROR 提取。**不要手搓 `agy -p`** 除非只做一次性的连通性测试。

## 1. 安装与登录

安装（Windows，默认装到 `%LOCALAPPDATA%\agy\bin`；本机建议 `-d <WORKSPACE>\tools\agy\bin`）：

```powershell
irm https://antigravity.google/cli/install.ps1 -OutFile install.ps1
.\install.ps1 -d "<WORKSPACE>\tools\agy\bin"
```

登录：在真实终端里运行 `agy`，选 **Google OAuth**，浏览器完成授权后把 code 粘回终端。凭据存系统 keyring，后续不用重复登录。检查：

```bash
agy --version
agy models
agy -p "Reply with exactly: PONG" --output-format json
```

如果 `agy` 不在 PATH：`<WORKSPACE>\tools\agy\bin\agy.exe`，或设置 `AGY_PATH`。

## 2. 包装器参数

| 参数 | 说明 |
|---|---|
| `--prompt` / `--prompt-file` / `--stdin` | 三选一；stdin 只用于读 prompt，子进程的 stdin 始终是 DEVNULL |
| `--schema FILE` / `--schema-json STR` | 透传 `--json-schema`，强制结构化输出（首选） |
| `--model` | `"Gemini 4 Argon"`、`"Gemini 4 Neon"`、`"Gemini 4 Hydrogen"`、`"Claude Sonnet 5.5 (thinking)"`、`"Claude Opus 5.5 (thinking)"`、`"Gemini 3.8 Flash"`、`"Orchestrator (Argon)"` 等；以 `agy models` 为准 |
| `--effort` | `low` / `medium` / `high` / `max`（Orchestrator 不适用） |
| `--mode` | `plan`（只读规划）/ `default` / `accept-edits` / `auto`（需 sandbox，Windows v1.4.4+） |
| `--cwd` | 工作目录，默认当前目录 |
| `--add-dir` | 额外目录，可重复 |
| `--timeout` | `--print-timeout` 秒数，默认 900；`0` = 等到底 |
| `--hard-timeout` | 子进程强杀秒数，默认 `timeout+180` |
| `--dangerously-skip-permissions` | 自动批准所有工具；**只在明确要无人值守改文件/跑命令时用** |
| `--sandbox` | 终端沙箱 |
| `--text` | 让 agy 输出纯文本而不是 JSON |
| `--models` / `--version` | 直接转 `agy models` / `agy --version` |
| `--out FILE` | 同时把 JSON envelope 写到文件 |
| `--raw` | 把原始 stdout/stderr 打到 stderr（排错） |

输出 envelope：

```json
{"ok": true, "response": "...", "raw": "...", "exit_code": 0, "stats": {...}}
```

失败时 `ok=false`，并带 `error` / `agy_error` / `stderr`。退出码：`0` 成功、`1` 失败、`3` AGY_ERROR、`124` 超时。

## 3. 模型与配额（2026-11 实测口径）

Google AI Pro（付费、非试用）在 Antigravity 里可用：

- Gemini 池：**Gemini 4 Neon / Argon / Hydrogen、Orchestrator (Neon/Argon)、Gemini 3.8 Flash**
- 合作模型池（单独的小额度）：**Claude Sonnet 5.5 (thinking)、Claude Opus 5.5 (thinking)**
- 旧模型 Claude 4.6 / GPT-OSS-120b 已于 2026-11-18 移除

配额按 **compute effort** 计量，不是按请求数：简单任务 1 单位、复杂多文件重构可能几十单位。Gemini 池 5 小时刷新 + 周上限；Argon 有独立周额度；Claude/GPT 是另一条更小的周额度。用 `/usage`（`/quota`）看剩余；`useG1Credits` 控制超额是否花 AI credits。

**路由建议**：重活先用 Gemini 4 Argon/Hydrogen；Claude 5.5 只放在**新鲜、紧凑**的会话里做评审，别在长上下文里反复 tool loop（很快烧穿合作模型池）。

## 4. MCP 复用

Antigravity 的 MCP 配置是独立文件：

- 全局：`~/.gemini/config/mcp_config.json`
- 工作区：`<workspace>/.agents/mcp_config.json`
- 远程只支持 **Streamable HTTP**（`serverUrl`；不支持 SSE/`httpUrl`）

本机可直接复用的 Cherry MCP：

| Cherry MCP | 类型 | 能否挂给 agy |
|---|---|---|
| `filesystem` | stdio（node + server-filesystem） | ✅ |
| `context7` | stdio | ✅ |
| `exa` | streamableHttp | ✅（`serverUrl` 带 key） |
| `@cherry/*`（memory/python/browser/fetch） | inMemory | ❌ 没有可执行入口 |

`integrations/antigravity/setup_antigravity.py` 会从 Cherry 的 sqlite 读出这三项并写入全局配置，**不会打印 key**。跑完重启 `agy` 或用 `/mcp` 查看连接状态。

## 5. 技能共享

Antigravity 的技能路径：

- 全局：`~/.gemini/skills/` 或 `~/.gemini/antigravity-cli/skills/`
- 工作区：`.agents/skills/`（不是 `.gemini/skills/`）

`setup_antigravity.py` 会把 `Data\Skills` 里可移植的技能逐个建 junction（跳过 `cherry-browser`、`cherry-computer`、`cherry-tool-guide`、`find-skills`、`antigravity-exec` 自身）。新增技能后重跑一次即可。

上下文文件：`~/.gemini/GEMINI.md`（全局）、工作区 `GEMINI.md` / `AGENTS.md`。Antigravity 会像 Gemini CLI 一样读取它们。

## 6. 什么时候用它

| 任务 | 首选 | 理由 |
|---|---|---|
| 大仓库/长上下文分析、多文件重构 | **agy / Gemini 4 Argon** | 1M 级上下文 + 多文件编辑 + 子 agent |
| 代码评审第二意见 | **agy / Claude Opus 5.5** | 换模型交叉验证；新会话、小上下文 |
| Google 实时搜索、网页取证 | **agy `search_web` / `read_url_content`** | 原生 Google 搜索 grounding |
| 图片/PDF/音视频理解 | **agy `view_file`**（隐私敏感走本地 qwen3-vl） | 原生多模态，支持 PNG/JPEG/PDF/MP4/MOV/WebM/AVI |
| 强约束结构化抽取 | **agy `--json-schema`** | 直接约束输出 schema |
| 批量翻译/OCR/摘要 | 现有 Codex/Ollama/本地技能 | agy 按 compute effort 计费，不适合循环 |
| Deep Research / Nano Banana / Omni 视频 | **Gemini 桌面版** | 这些是消费端功能，CLI 没有等价入口 |
| TTS | `gemini-tts` 技能 | 走 OpenRouter/官方 API，和 Pro 订阅是两条线 |

## 7. 坑（全部实测/官方文档口径）

1. **stdin 必须是 DEVNULL**：`agy -p` 继承 stdin 会等输入，包装器已处理。
2. **Pro 不能用 Gemini CLI**：2026-06-18 起 Gemini CLI 只服务企业 Code Assist 和付费 API key；别再按旧教程装 `@google/gemini-cli`。
3. **远程 MCP 只认 `serverUrl`**：`url` 可用，`httpUrl`/SSE 不支持。
4. **headless 默认可能卡在权限**：读文件一般没问题；要写文件/跑命令时显式 `--mode accept-edits`，无人值守才用 `--dangerously-skip-permissions`（最好同时 `--sandbox`）。
5. **`--print-timeout` 不是硬超时**：包装器另加了 `--hard-timeout` 兜底。
6. **配额是共享的**：CLI、Antigravity 2.0 桌面版、IDE 插件共用同一份额度；不要在 CLI 里跑长循环把桌面版额度吃光。
7. **Claude 合作模型额度小**：长上下文 + 多轮工具调用会快速耗尽；评审用新会话。
8. **代理**：Go 二进制遵循 `HTTPS_PROXY`；本机为 `127.0.0.1:7897`。`NO_PROXY` 要含 `localhost,127.0.0.1,::1`。
9. **登录需要真实终端**：OAuth 要打开浏览器并粘 code；在无头会话里只能让用户手动完成。
10. **首次运行会问 workspace trust**：headless 用 `--skip-trust`？Antigravity 没有这个 flag；先在目标目录跑一次交互式 `agy` 并信任，或用 `--dangerously-skip-permissions`。

## 8. 复测清单

```bash
# 1) 版本与模型
agy --version
agy models

# 2) 最小 headless（验证登录/网络/stdin）
PYTHONIOENCODING=utf-8 "C:/py/python.exe" ".../agy_run.py" \
  --prompt "Reply with exactly: PONG" --cwd "<WORKSPACE>/agentworkplace3" --timeout 120

# 3) 结构化输出
cat > /tmp/agy_schema.json <<'EOF'
{"type":"object","properties":{"answer":{"type":"string"}},"required":["answer"],"additionalProperties":false}
EOF
PYTHONIOENCODING=utf-8 "C:/py/python.exe" ".../agy_run.py" \
  --prompt "Return {\"answer\":\"HELLO\"}" --schema /tmp/agy_schema.json --text

# 4) MCP 连接
agy mcp list 2>/dev/null || true   # 或交互式 /mcp

# 5) 桌面版额度
agy -p "/usage" --output-format json
```

如果第 2 步卡住：先检查 `agy -p` 是否在等 stdin（包装器已关）；再检查代理；最后看 `~/.gemini/antigravity-cli/` 日志。
