---
name: dsh-minimal
description: 用本地 DeepSeek Harness（dsh）的极简/headless 模式执行任务——DeepSeek 模型 + 极简工具集，独立于 Cherry 当前模型，凭据走 ~/.dsh。当用户要求"用 dsh 干活"、"用 dsh 跑任务"、"用极简模式/极简工具集/那套极简工具跑 xxx"、"调用 deepseek-harness"、"让 dsh 处理这个"、"用 DeepSeek 的模型去干活"时自动使用。
---

# dsh 极简模式任务执行

调用本地部署的 **DeepSeek Harness**（dsh，`~/.dsh`，v0.1.0-rc.6）的 headless 一次性任务模式干活：DeepSeek 模型 + 极简工具集，效能高、上下文干净。与 Cherry 当前模型（deepseek-v4-flash）完全独立，凭据走 `~/.dsh/.credentials.yaml`（DeepSeek key）。

## 核心命令

```bash
node "<HOME>\.dsh\profiles\node_modules\@deepseek-ai\dsh\lib\bin.js" --profile headless "任务描述"
```

- **在目标工作目录里执行**：headless 把调用时所在目录当作工作区。任务涉及具体目录时，先 `cd` 过去再调用。
- **输出** = 模型最终回复（stdout）；退出码 `0` = completed。
- **耗时**：要调模型，可能较慢。用 Bash 的 `timeout` 给足，建议 **300000ms（5 分钟）**。

## 已验证能力（2026-08-18 实测）

| 场景 | 命令示例 | 结果 |
|---|---|---|
| 模型调用 | `dsh --profile headless "只回复一个词：OK"` | 输出 `OK` ✓ |
| 写文件干活 | 要求创建 hello.txt 并写入内容 | 实际创建于工作目录，内容正确 ✓ |

## 极简模式说明（重要认知）

- **极简模式 ≠ 另一个模型**。它是 `DeepSeek 模型 + 持久 bash + str_replace_editor + 固定提示词 "You are a helpful software engineer assistant."`，靠极简工具集/上下文获得高"效能"。
- headless 默认是轻量 coding-agent（提示词为 `You are a coding agent powered by {{model}}...`），已含 bash 等工具、足够轻量。
- 若用户要求**严格等价极简 preset**（只保留 bash + str_replace_editor + 那行固定提示词），需要改 `~/.dsh/profiles/headless/cordis.patch.yml` 或调用时加 `--patch` 注入，先确认用户是否真需要再动手。

## 使用步骤

1. **判断适合性**：任务适合交给独立 DeepSeek 模型一次一任务地跑（代码/文本/文件类均可）。
2. **选定工作目录**：按任务需要选或新建目录，`cd` 进入（注意：不要在用户不想动的目录里留产物）。
3. **写清任务描述**：说明要交付什么、可用哪些资料、怎样算完成。
4. **调用并拿结果**：用核心命令执行，捕获 stdout 作为回复，检查工作目录里的文件产物。
5. **汇报**：向用户说明是 dsh 跑的、输出/产物路径、耗时。

## 注意

- 每次调用消耗 DeepSeek API 额度（用户的 key），长任务或批量任务先告知用户。
- headless 一次处理一个任务，无交互式会话。
- 首次跑某 profile 会自动初始化（模板），属正常。
- 调试：可先跑 `node "<HOME>\.dsh\profiles\node_modules\@deepseek-ai\dsh\lib\bin.js" --profile headless --help` 确认 headless 可启动，不消耗 API。

## 文件位置

| 文件 | 说明 |
|---|---|
| `<HOME>\.dsh\profiles\node_modules\@deepseek-ai\dsh\lib\bin.js` | dsh CLI 入口 |
| `~/.dsh/.credentials.yaml` | DeepSeek 凭据（勿打印内容） |
| `<WORKSPACE>\agentworkplace1\skills\dsh-minimal\SKILL.md` | 本 skill 源码 |
