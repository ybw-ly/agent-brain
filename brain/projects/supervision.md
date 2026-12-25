# 总监督（supervisor）

## 是什么（一句话）
把本机所有常驻服务、项目作业/衍生进程、Agent 进程、资源和已有守护心跳统一成 2 分钟一拍的只读总览与异常唤醒。

## 现在什么状态（能跑/半成品/停摆，附证据）
- 2026-12-21 19:57 建成 v1.0.0：`<WORKSPACE>\agentworkplace3\supervisor\`（`supervisor.py`、`registry.json`、`README.md`）。
- 实测：`--selftest` PASS（30 服务/5 守护/12 作业规则）；19:57:37 首拍 29/30 在线，唯一掉线是 `8877 服务面板`（P2，端口未监听）；识别出在跑作业 `video-console-engine:t18-tutor`、`video-console-runner:tools_run_t18.py`、`yt-dlp:_xy_arch_w0..w3`（4 路）；当时内存可用 3.2–3.5 GiB、提交 ~102/111 GB、GPU 15.3/16.3 GB 99%（H3 t18-tutor 13 镜中 s13 运行中 + Qwen4 basalt 5.7GB），`MemGuard` 反复 WARN/DANGER。证据：`<WORKSPACE>\agentworkplace3\supervisor\LATEST.md`、`snapshots\`、`events.jsonl`。
- OpenCode 自动化「总监督-2分钟巡检（异常才唤醒）」负责每 2 分钟跑 `--tick`，仅在新告警（P1 冷却 30 分钟 / P2 冷却 2 小时）时向监督会话发提示。

## 改它要注意什么（硬编码路径、双份文件、重启才生效…）
- 脚本只读：不杀进程、不重启服务、不改业务文件；干预走既有守护或经用户确认。
- 新增/下线服务改 `registry.json`（tier、port、path、kind、match_any、dir）；port 不能重复。
- 阈值单位：内存/磁盘 GB 按 GiB 算（与 MemGuard 的十进制 GB 略差，阈值已留余量）。
- 不知道归属的孤儿进程只记录，不杀；`allowed_orphans` 是合法无端口守护白名单。
- `LATEST.md` 每拍覆盖；历史看 `snapshots\`（保留 3 天）和 `events.jsonl`。
- 不要用它去动正在跑的 H3/Qwen4/yt-dlp 作业（如 t18-tutor）。

## 相关文件（配置、日志、部署脚本）
- `<WORKSPACE>\agentworkplace3\supervisor\supervisor.py` / `registry.json` / `README.md` / `LATEST.md` / `state.json` / `events.jsonl` / `snapshots\`
- 端口权威登记：`<WORKSPACE>\agentworkplace1\docs\端口注册表.md`
- 项目总登记：`<WORKSPACE>\brain\briefs\20261220-项目与奇思妙想总登记.md`、`<WORKSPACE>\数字资产归档\项目与奇思妙想登记.json`
- 专用守护：`<WORKSPACE>\agentworkplace3\tools\mail\system_task_watch.py`、`<WORKSPACE>\agentworkplace3\tools\web_player_error_guard.py`、`<WORKSPACE>\agentworkplace3\tools\mem_guard.py`、`<WORKSPACE>\agentworkplace3\tools\comfy_idle_free.py`
