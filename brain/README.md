# brain/ — 跨模型个人 Agent 系统

这套目录的思路来自 Greg Isenberg 的方案（2026-12 经 X 转述）：**所有上下文写成纯文本、放本地、用 Git 管版本**，
换 Claude / Codex / Gemini / 任何新的模型，都继承同一套身份、事实和决策史，不用重新教一遍。

## 为什么不用一个巨型提示词

单文件长到一定程度会：进不了上下文、改一处忘另一处、模型读到的顺序随机。
拆成「一个问题一个文件」，按需加载，才不会互相污染。

## 文件职责（一句话版）

| 文件 | 回答什么问题 | 谁写 |
|---|---|---|
| `AGENTS.md` | 我该怎么干活、什么不能干 | 用户定，Agent 遵守 |
| `me.md` | 用户是谁、怎么决策、在意什么 | 用户 + Agent 观察补充 |
| `voice.md` | 我说话该是什么调子 | 用户定 |
| `facts.md` | 已经确认的事实（环境/端口/路径/坑） | Agent 维护，用户纠正 |
| `decisions.md` | 做过哪些决定、为什么、什么时候会翻案 | Agent 追加，只增不改 |
| `taste.md` | 什么叫"好"（审美/质量标准） | 用户定 |
| `inbox.md` | 还没归类的一切 | 随手写 |
| `people/` | 跟具体人打交道时的背景 | 按人建文件 |
| `projects/` | 每个项目的上下文与现状 | 按项目建文件 |
| `skills/` | 可复用的做事方法论 | 索引，不复制 |
| `evals/` | 交付前怎么自检 | 清单，可执行 |
| `briefs/` | 派给外部 Agent 的任务单 | 一事一文件 |

## 与 Cherry Studio 的关系

Cherry 的 `Data\Agents\<id>\` 下已经有 `SOUL.md` / `USER.md` / `memory\FACT.md` —— 那是**运行时注入**的身份层。
`<WORKSPACE>\brain\` 是**源头与档案层**：更全、可版本化、能给别的工具读。

两边不自动同步。规则：

- 身份/语气/铁律 变动 → 先改这里，再同步到 Cherry（`SOUL.md` / `USER.md` / `memory\FACT.md`）
- 日常新事实 → 先记这里，攒到一定量再压缩进 Cherry 的 `FACT.md`（那边要短，这边可以长）

## 每天的循环

1. 白天：任务按 `briefs/` 里的单子派出去，多个 Agent 并行
2. 收工：把当天的新事实、新决策、踩的坑各自落到 `facts.md` / `decisions.md` / `inbox.md`
3. 复盘：挑一条反复出错的，改 `AGENTS.md` 或 `evals/`，而不是只记在记忆里

## 版本管理

```bash
cd <WORKSPACE>\brain
git add -A
git commit -m "brain: <今天改了什么>"
```

只存文本，不存凭据、不存二进制、不存 cookie。
