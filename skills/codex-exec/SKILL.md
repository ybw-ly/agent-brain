---
name: codex-exec
description: 把本机已登录的 OpenAI Codex 当作外部执行器调用——用 codex exec 非交互地跑任务，拿到结构化 JSON 结果，并把 Cherry 的 MCP 服务器借给它用。当需要「换一个模型/换一套 harness 干活」「让 Codex 去跑」「用 Codex 评审/抽数据/跨仓库处理」「把 MCP 挂给 Codex」「GPT 模型做子代理」时使用。触发词：codex、codex exec、让 Codex 干、用 Codex 跑、挂 MCP 给 Codex、第二个 agent、外部执行器、子代理、换个模型试试。
---

# 用 Codex 当外部执行器

本机装了 **OpenAI Codex 桌面版**（捆绑 `codex-cli 0.162.0-alpha.17.2`），已用 ChatGPT 账号登录。它和我们是**两套独立 harness**，技能/会话/MCP 都不互通——所以不要试图把它的技能"搬"进来，而是**通过命令行把它当子代理调**。

> 本技能所有结论均在本机实测过。改动前请先复测（见文末「复测清单」）。

## 0. 一句话用法

```bash
PY="<WORKSPACE>/AI/ComfyUI/venv/Scripts/python.exe"   # 或 /c/py/python
PYTHONIOENCODING=utf-8 "$PY" "<WORKSPACE>/agentworkplace1/skills/codex-exec/scripts/codex_run.py" \
  --prompt "你的任务描述" --schema schema.json
```

`codex_run.py` 已经把所有坑填好了（stdin、git 检查、stdout 噪声、MCP 注入），**不要**再手搓 `codex.exe exec`。

## 1. 包装器参数

| 参数 | 说明 |
|---|---|
| `--prompt` | 必填，任务描述 |
| `--schema FILE` / `--schema-json STR` | 强制结构化输出（**推荐**，结果直接是合法 JSON） |
| `--model` | `gpt-6-luna`(快/省) / `gpt-5.6-terra` / `gpt-5.6-luna` / `gpt-reserve` |
| `--sandbox` | `read-only`(默认) / `workspace-write` / `danger-full-access` |
| `--cwd` | 工作目录，默认当前目录 |
| `--mcp NAME=SPEC.json` | 注入 stdio MCP（可重复） |
| `--mcp-url NAME=URL` | 注入远程 MCP（可重复） |
| `--timeout` | 超时秒数，默认 600 |
| `--out FILE` | 结果另存 |
| `--raw` | 把 Codex 原始 stdout 打到 stderr（排错用） |

退出码：`0` 成功、`124` 超时、其他 = codex 自身退出码。

## 2. 结构化输出（首选姿势）

```bash
cat > /tmp/s.json <<'EOF'
{"type":"object","properties":{"files":{"type":"array","items":{"type":"string"}},"summary":{"type":"string"}},
 "required":["files","summary"],"additionalProperties":false}
EOF

PYTHONIOENCODING=utf-8 "$PY" ".../codex_run.py" \
  --prompt "列出 /tmp 下所有 .log 文件名并总结" --schema /tmp/s.json --sandbox read-only
```

实测输出就是纯 JSON：`{"word":"HELLO","num":42}`。包装器会顺手校验合法性。

## 3. 把 Cherry 的 MCP 借给 Codex

**关键限制**：Cherry 的 MCP 分三类，只有两类能被 Codex 复用。

| 类型 | 例子 | 能否挂给 Codex |
|---|---|---|
| `stdio`（有真实命令行） | `filesystem`、`context7`、`chrome-devtools`、`mcp-auto-install` | ✅ 可以 |
| `streamableHttp`（有 url） | `exa`、`flomo`、`nowledge-mem` | ✅ 可以（`--mcp-url`） |
| **`inMemory`（Cherry 内置）** | `@cherry/browser`、`@cherry/memory`、`@cherry/python`、`@cherry/fetch`、`@cherry/brave-search` … | ❌ **不行**，没有可执行入口 |

也就是说：**我们自己的浏览器面板、记忆、一方工具（`mcp__cherry-tools__*`）挂不过去**。这块得靠我们自己做，或者让 Codex 用它自带的 browser/computer-use 插件。

写个 spec 文件就能挂：

```json
// fs.json
{"command":"C:/Program Files/nodejs/node.exe",
 "args":["<HOME>/.cherrystudio/mcp/node_modules/@modelcontextprotocol/server-filesystem/dist/index.js","<WORKSPACE>/agentworkplace3"]}
```

```bash
PYTHONIOENCODING=utf-8 "$PY" ".../codex_run.py" \
  --prompt "用 fs MCP 的 list_directory 列出 <WORKSPACE>/agentworkplace3，返回条目数" \
  --schema /tmp/s.json --mcp fs=/tmp/codex/fs.json
```

实测 Codex 确实调用了 `fs/list_directory` 并返回 `{"used_mcp":true,"count":30}`。

远程的则直接：
```bash
--mcp-url 'exa=https://mcp.exa.ai/mcp?exaApiKey=<key>'
```

更多现成配置见 `references/mcp-bridge.md`。

## 4. 反面情形 / 别做

- **别手搓 `codex.exe exec`**：不带 `--skip-git-repo-check` 会在非 git 目录直接拒；stdin 不是 DEVNULL 会挂住；抓 stdout 会混进 `tokens used`。
- **别把 `inMemory` 的 Cherry MCP 写进 spec**：没有 command，只会报错。
- **别指望把 Codex 插件的技能文件复制进来就能用**：`computer-use`、`codex-app-tools`、`browser` 这几个都绑定在 **Codex 桌面版进程内的原生管道**上（`SKY_CUA_NATIVE_PIPE_DIRECTORY` 这种 per-instance 的命名管道），脱离宿主进程就用不了。它们的价值在于**通过 `codex exec` 让 Codex 自己去用**。
- **成本**：每次调用都烧额度。实测一个"回 PONG"这种最小任务也要 **≈1.2 万 token**，带 MCP 的 ≈1.6 万。**不要把 `codex exec` 放进循环**，也不要拿它做我们本地就能干的事（OCR、翻译、搜文件都有本地技能）。
- **免费账户**：`auth.json` 里 `auth_mode=chatgpt`、无 API key。图像生成的 CLI 回退路径（`image_gen.py`）需要 `OPENAI_API_KEY`，**用不了**；内置 `image_gen` 工具只在 Codex 自己的会话里有。额度上限未实测。

## 5. 什么时候值得用它

**值得**：要第二个模型交叉验证 / 换 harness 做脏活 / 跨仓库操作 / 让 Codex 用它自己的 browser 或 computer-use 插件 / 需要 JSON Schema 强约束的抽取。

**不值得**：我们本地技能已覆盖的（识图、OCR、翻译、秒搜、报时、安全查杀）——那些更快、更省、且不上云。

## 6. 复测清单

改动或升级后跑这三条确认没坏：

```bash
CODEX="<HOME>/AppData/Local/OpenAI/Codex/bin/2e5e00daee91c61d/codex.exe"   # 版本号目录会变

# 1) 基础连通 + 结构化输出
"$CODEX" exec --skip-git-repo-check -s read-only --output-schema /tmp/s.json -o /tmp/o.json "回 word=HI" </dev/null

# 2) MCP 注入是否被接受（不打模型，快）
"$CODEX" mcp list -c 'mcp_servers.fs.command="C:/Program Files/nodejs/node.exe"' -c 'mcp_servers.fs.args=[]'

# 3) 桌面版是否在跑（computer-use / browser 插件的前提）
tasklist | grep -i "ChatGPT.exe"
```

- `codex login status` → 应显示 `Logged in using ChatGPT`
- 桌面版没开时，插件类能力（browser / computer-use）不可用，纯 `exec` 仍可用
