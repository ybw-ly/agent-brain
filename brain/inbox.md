# inbox.md — 还没归类的东西

> 随手写。每天复盘时把条目分派到 `facts.md` / `decisions.md` / `briefs/` / `projects/`，然后划掉。

## 待办（2026-12-06）

- [ ] **MCP 重启才生效**：`mcp_server` 表 7 条已全 `is_active=1`，但 Cherry 要重启才建 bridge。重启后确认 filesystem / context7 / chrome-devtools / @cherry/memory 是否真的挂上。
- [ ] **C:\py 依赖体检**：site-packages 只剩十几个包，numpy/PIL/lxml/cryptography 等是没有 dist-info 的裸目录。要扫出"重启后会缺包启动失败"的服务清单（8766 / 8769 / 8767 / 8770 / video_app / cleanup-watcher）。
- [ ] **补档账号待确认**：糖小V、兔总裁s 的第三方补档号没找到（搜"补档"无结果）。等用户给账号名/链接。
- [ ] **抓书看护**：slow_sweep 在 12-06 09:52 无声退出，没留任何日志/事件。要不要加 5 分钟一次的 watchdog。
- [ ] **Exa 搜索额度耗尽**：Cherry 日志反复报 `You've hit Exa's free MCP rate limit`，`web_search` 走的就是它。要么注册 key，要么换源。

## 想法

- `decisions.md` 可以加一个 `git log --oneline` 生成的索引，方便回溯。
- 抓书脚本的日志函数在长时间运行后会静默失效（12-05 00:56 之后不再写），值得单独查一次文件句柄问题。

## 已知但没处理的

- ffmpeg、Git Bash（只有 Cherry 自带 git.exe）、火绒 都还没回装。
- Ollama 只有 `qwen3-vl:8b`，`8b-instruct` tag 没了。

## 待办（2026-12-13）

- [ ] **JOURNAL.jsonl 逐条挖掘**：`<DRIVE>\reset-backup-2026-12-04\agent-8d490eb2\memory\JOURNAL.jsonl` 69 条（2026-08~12）只被 Cherry FACT.md 以一句话索引，未逐条归类。高价值操作经验（cleanup-watcher 细节、sd-batch 参数、出图管线）应提炼进 facts.md 或 `projects/`。
- [ ] **`agentworkplace1\memory\FACT.md` 归属**：内容是 sd-batch 出图专项（暗精灵素材），建议挪到 `projects/` 或在文件头标注"项目级记忆，非全局"。
- [ ] **brain 维护机制**：建成至今只有 1 个 commit，三层（brain/Cherry 注入层/工作区散件）漂移无人发现。要么每次收工提交，要么定每周固定复盘点。
