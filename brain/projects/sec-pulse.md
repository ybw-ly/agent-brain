# sec-pulse — 开源安全脉冲 · OSS Security Pulse

- 路径：`<WORKSPACE>\agentworkplace3\sec-pulse\`；端口 `127.0.0.1:8779`（仅回环）；版本 1.0.0（2026-12-20 建）
- 定位：本地自托管的开源软件安全情报聚合站：31 个公开源（漏洞公告/供应链/研究/安全媒体/中文社区）→ 规则 + 本地 Ollama `qwen3:14b` 中文摘要/分类/生态/标签 + 每日简报 → 4 页面（情报流/威胁雷达/每日简报/来源健康）。
- 启动：`run.bat` 或 `C:\py\pythonw.exe -X utf8 <WORKSPACE>\agentworkplace3\sec-pulse\server\app.py`；浏览器 `http://127.0.0.1:8779/`。
- 数据：`data/secpulse.db`（SQLite WAL，2529 条首轮；可删除自动重建）；日志 `data/server.log`。
- 配置：`config/settings.json`（端口/调度/LLM 参数/队列上限）、`config/sources.json`（31 源，改前备份）。
- 验证：`scripts/probe_config_sources.py`（31/31）、`scripts/browser_test.py`（Playwright，45/45）、`scripts/s4_eval.py`、`scripts/collect_production_evidence.py`；结果 `docs/*.json`，截图 `docs/shots/final-*.png`。
- 调研/证据：`<WORKSPACE>\brain\surveys\20261220-opensource-security-pulse\`（循环协议 v3.3，状态 COMPLETE 候选池新建站）。
- 已知边界：OSV/EPSS/恶意包明细/更多中文源未接；无人工金标；B站/YouTube 未转写；无计划任务保活；未暴露公网（无鉴权不做）；部分 KEV title_zh 仍英文。回扫 2026-12-27。
- 回退：停 8779 pythonw；停用/删除项目目录；端口注册表/projects.json/facts/decisions 备份后缀 `.bak-20261220-secpulse`。
