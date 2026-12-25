# 把 Cherry 的 MCP 桥接给 Codex — 现成配置

本机 Cherry 的 MCP 定义存在 `<HOME>\AppData\Roaming\CherryStudio\Data\cherrystudio.sqlite` 的 `mcp_server` 表。下面是从中导出的**可移植**部分。

> **可移植性判据**：`type=stdio` 且有 `command`，或 `type=streamableHttp` 且有 `base_url`。
> `type=inMemory` 的是 Cherry 内置实现，**没有可执行入口，挂不过去**（`@cherry/browser`、`@cherry/memory`、`@cherry/python`、`@cherry/fetch`、`@cherry/brave-search`、`@cherry/filesystem`、`@cherry/sequentialthinking`、`@cherry/didi-mcp`、`@cherry/dify-knowledge`、`@cherry/mcp-auto-install`）。

## 一、stdio 类（用 `--mcp NAME=spec.json`）

### filesystem —— 已验证可用
`fs.json`
```json
{
  "command": "C:/Program Files/nodejs/node.exe",
  "args": [
    "<HOME>/.cherrystudio/mcp/node_modules/@modelcontextprotocol/server-filesystem/dist/index.js",
    "<WORKSPACE>/agentworkplace1", "<WORKSPACE>/agentworkplace2", "<WORKSPACE>/agentworkplace3"
  ]
}
```

### context7 —— 库文档检索
`context7.json`
```json
{
  "command": "C:/Program Files/nodejs/node.exe",
  "args": ["<HOME>/.cherrystudio/mcp/node_modules/@upstash/context7-mcp/dist/index.js"]
}
```

### chrome-devtools —— 真 Chrome 调试（注意是 `npx.cmd`）
`chrome-devtools.json`
```json
{
  "command": "C:/Program Files/nodejs/npx.cmd",
  "args": ["-y","chrome-devtools-mcp@latest","--autoConnect","--no-usage-statistics","--no-performance-crux"]
}
```

### mcp-auto-install —— 按名字自动装 MCP
`auto-install.json`
```json
{ "command": "npx", "args": ["-y","@mcpmarket/mcp-auto-install","connect","--json"] }
```

调用：
```bash
PYTHONIOENCODING=utf-8 "$PY" ".../codex_run.py" --prompt "..." \
  --schema /tmp/s.json --mcp fs=/tmp/codex/fs.json --mcp context7=/tmp/codex/context7.json
```

## 二、远程类（用 `--mcp-url NAME=URL`）

| 名字 | URL | 备注 |
|---|---|---|
| `exa` | `https://mcp.exa.ai/mcp?exaApiKey=<KEY>` | 联网搜索。KEY 见下方取法 |
| `flomo` | `https://flomoapp.com/mcp` | 需要 OAuth 登录（`codex mcp login`） |
| `nowledge-mem` | `http://127.0.0.1:14242/mcp` | 本机服务，需先启动 |

```bash
--mcp-url 'exa=https://mcp.exa.ai/mcp?exaApiKey=<KEY>'
```

**取 exa 的 key**（密钥不写进本文件，避免扩散）：
```bash
PYTHONIOENCODING=utf-8 "$PY" -c "
import sqlite3
db=r'<HOME>\AppData\Roaming\CherryStudio\Data\cherrystudio.sqlite'
c=sqlite3.connect(f'file:{db}?mode=ro',uri=True)
print(c.execute(\"select base_url from mcp_server where name='exa'\").fetchone()[0])
"
```

远程 MCP 用 `codex mcp list -c ...` 检查时，`Auth` 列会显示 `Not logged in` —— 这只是说 Codex 没走过它自己的 OAuth 流程，**不影响** URL 里自带 key 的服务。

## 三、挂不过去的，怎么补

| 想要的能力 | Cherry 侧 | 给 Codex 的替代 |
|---|---|---|
| 浏览器操作 | `@cherry/browser`（inMemory） | 用 Codex 自己的 **browser 插件**或 **chrome-devtools** MCP |
| 记忆 | `@cherry/memory`（inMemory） | 走 `filesystem` 让它读写 `<DRIVE>/99-Staging/G-杂项/cherry-mcp/memory.json` |
| Python 执行 | `@cherry/python`（inMemory） | 让 Codex 用它自己的 shell（`-s workspace-write`） |

## 四、持久化（可选）

上面全是**运行时注入**，不碰 `config.toml`，进程结束即失效。若想常驻：

```bash
CODEX="<HOME>/AppData/Local/OpenAI/Codex/bin/2e5e00daee91c61d/codex.exe"
"$CODEX" mcp add fs -- "C:/Program Files/nodejs/node.exe" \
  "<HOME>/.cherrystudio/mcp/node_modules/@modelcontextprotocol/server-filesystem/dist/index.js" "<WORKSPACE>/agentworkplace3"
"$CODEX" mcp list          # 确认
"$CODEX" mcp remove fs     # 不想要了再删
```

**权衡**：常驻会污染用户 Codex 桌面版的配置（桌面版和 CLI 共用 `~/.codex/config.toml`），且每次会话都多加载一批工具、多耗上下文。**除非天天用，否则优先走 `-c` 运行时注入。**
