# agent-brain

一套本机运行的个人 Agent 系统：**纯文本知识库 + 跨模型共享规则 + 可复用技能集**。
本仓库是它的公开快照，不含任何凭据与真实身份信息。

## 目录

| 路径 | 内容 |
|---|---|
| `brain/` | 知识库本体。`AGENTS.md`（行为铁律）、`me.md`（用户画像与决策方式）、`voice.md`、`taste.md`、`facts.md`（已确认事实）、`decisions.md`（决策追加日志）、`inbox.md`、`people/`、`evals/`（交付前自检清单） |
| `brain/briefs/` | 派给各 Agent 的任务单与协议文档（探索协议、交付协议、节省协议等） |
| `brain/projects/` | 每个项目的上下文与现状 |
| `agent-arch/` | OpenCode 宿主配置：`opencode.jsonc`、子代理人格 `agents/poca.md`、命令、以及本机多 Agent 目录入口说明 `agents-entry-README.md` |
| `skills/` | 36 个可复用技能（SKILL.md + scripts/），覆盖识图、批量 OCR、文档抽取、视频拆帧、本地翻译、磁盘分析、Blender 建模验收等 |

## 设计要点

- **上下文全是纯文本，放本地，用 Git 管版本。** 换模型（Claude / Codex / Gemini / DeepSeek / …）继承同一套身份、事实和决策日志，不用重新教一遍。
- **不写一个巨型提示词。** 一个问题一个文件，按需加载：`facts.md` 回答"环境里已经确认了什么"，`decisions.md` 回答"做过什么决定、什么时候会翻案"，`briefs/` 是任务单，`skills/` 是可复用做法。
- **坑写进文件，不留在记忆里。** 每条事实、每个决定带日期和证据；同类错误第二次出现时回写 `AGENTS.md` 或 `evals/`。
- **交付要有落点。** 文件在哪、怎么验证、下次怎么复用，三件事写清。

## 脱敏约定

公开版里下列值已被占位符替换（原始值只在本地仓库）：

| 占位符 | 原值类别 |
|---|---|
| `<WORKSPACE>` / `<DRIVE>` / `<HOME>` | 本机盘符与用户目录绝对路径 |
| `<IP>` / `<LAN_IP>` / `<IPv6>` | 公网与内网地址 |
| `<EMAIL>` | 邮箱地址 |
| `<REDACTED_API_KEY>` / `<REDACTED>` |  API key、令牌、口令 |
| `user` / `workstation` | 用户账户名、机器名 |
| `example.com` / `demo` | 个人域名与项目代号 |

`skills/epub-translate-batch/scripts/deepseek_key.py` 与 `deepseek_key_alt.py` 中的密钥字面量已清空，改为从环境变量 `DEEPSEEK_API_KEY` 读取。

## 使用

知识库是纯 Markdown，任意编辑器可读；要当系统用，把 `brain/AGENTS.md` 作为 Agent 的全局约定挂载即可。
`agent-arch/opencode/` 对应 OpenCode 的配置目录（`~/.config/opencode/`），把其中的 JSONC 与 agents 目录放进去，按自己的环境改模型 provider 与路径。
`skills/` 里的每个子目录可整体拷入 Agent 的技能目录（如 `~/.claude/skills/` 或客户端技能目录）。

## 第三方组件

`skills/quad-retopology/`、`skills/skill-creator/` 以及 `skills/spacesniffer/references/` 内的说明文件带有各自的 LICENSE / 版权声明，按其原许可使用。
