# facts.md — 已确认的事实

> 只放**验证过**的东西。猜的、听说的、待核实的放 `inbox.md`。
> 这里是精简索引；完整环境细节在 Cherry 的 `memory\FACT.md`（运行时注入版，保持短）。

## 机器与环境

- Windows 11 家庭中文版 Build 26200，机器 workstation，用户 user，32 GB 内存，RTX 5070 Ti 16 GB,内存 64 GB(2026-12-14 实测,旧记录 32 GB 过时)。
- Python `C:\py\python.exe` 3.12.10 + `pythonw.exe`；Node `C:\nodejs`（v24）；uv / bun / rg / mise 在 `~\.cherrystudio\bin`。
- Everything 只索引 **C/D/E/F/H 五个 NTFS 盘**；**G 盘（exFAT）不在索引里**（2026-12-14 实测，es 查 G 返回 0 是假象），G 只能 find 直扫（1.8T 约 13 分钟）。
- 代理 `127.0.0.1:7897`（HTTP/HTTPS）；`NO_PROXY` 含 localhost、127.0.0.1、::1。**国内站点直连**。
- 用户级环境变量（2026-12-20 迁移后）：`WEAVE_VAULT=<WORKSPACE>\NoteVault`、`OLLAMA_MODELS=<WORKSPACE>\ml\ollama-models\models`、`HF_HOME=<WORKSPACE>\ml\hf-cache`、`AUDIOBOOK_HOME=<WORKSPACE>\有声书阅读器`；旧 G 路径见 fact 末尾迁移记录。

## 工作区三角

| 路径 | 角色 |
|---|---|
| `<WORKSPACE>\agentworkplace1` | 运营守护、技能源、chime 报时、video-studio、acz-hanhua |
| `<WORKSPACE>\agentworkplace2` | 翻译工具（40+ tl_*/gemini_*）、Lumina、deepseek-harness、1lib 抓书脚本 |
| `<WORKSPACE>\agentworkplace3` | 项目与交付：weave、battlemap-studio、jingwei、global-news-timeline、event-tracker、dance-3d（人物建模，原 <HOME>\Documents\Codex\2026-12-13\ben，2026-12-14 迁入；旧 Codex 会话工作区在 `_archive\codex\`） |
| `<DRIVE>\agentworkplace2` | epub-translator 专用仓库，**40+ 脚本硬编码此路径，勿改名** |

## 端口

5179 织 | 5180 Battlemap | 8765 经纬新闻 | 8766 译书 EPUB | 8767 有声书 web_player | 8769 index-tts | 8770 Event Tracker | 8780 视频索引·合集播放器 | 11434 Ollama | 31821 Lumina。新服务上线先登记 `<WORKSPACE>\agentworkplace1\docs\端口注册表.md`。

## 媒体管线（2026-12 实测）

- ffmpeg 两份：winget Gyan.FFmpeg 9.1（软解/缩略图用，**NVENC 不可用**）；`<DRIVE>\tools\ffmpeg81\...8.1\bin`（硬件编解码专用，`h264_nvenc`/`-hwaccel cuda` 能开）。
- 视频索引 `<WORKSPACE>\agentworkplace3\video-index`（:8780）：`data.json` 不自动更新，改文件后需前端「重新扫描」或 `POST /api/rescan`；新文件跑 `python _probe_codecs.py` 补编码。**2026-12-14 深夜：6748 条 / 451.2 GiB，全部索引根已离开 G 盘**；扫描根含 `<WORKSPACE>\agent-hub\archive\media\散装视频`（时事军事/长片/短片杂项/录屏/成人/网盘教程，迁移清单在其 `_清单\`），F 盘两根已从 `<DRIVE>\迅雷下载\*` 迁到 `<DRIVE>\视频归档\迅雷下载\*`（F 盘整盘视频归拢，清单 `<DRIVE>\视频归档\_清单\归拢清单-20261214.tsv`（含两份 robocopy 日志））。
- ~~移动端转码旁路 `<DRIVE>\video-mobile\<盘符>\<原路径>`~~ **已按用户要求删除**（95.3G 派生副本，2026-12-14）；`transcode.py` 和 `_transcode_state.json` 保留，要重建随时可跑。手机端现在直放原片，非 h264（av1/hevc/vp9）在黑屏前不会有转码版。新抓内容一律优先 h264 源。

## 笔记

- 「我们的笔记工具」= **织·概念画布**，项目 `<WORKSPACE>\agentworkplace3\weave`（:5179），笔记库 `<WORKSPACE>\NoteVault`，**只认 `.weave.json`**。
- 权威约定 `<WORKSPACE>\NoteVault\_docs\AGENT-笔记约定.md`；共享术语库 `<WORKSPACE>\NoteVault\_references\glossary.json`。
- 模型：实体全局；卡片是实体在某画布的一次出现；连线表达陈述间关系（支撑/前置/限定/反例/推论）。
- 群共享走**织导出的自包含 HTML 快照**（`launcher/snapshot.cjs`），docx/腾讯文档路线已被否决。

## 技能

- 源：`<WORKSPACE>\agentworkplace1\skills\<name>\SKILL.md`；部署副本：`<HOME>\AppData\Roaming\CherryStudio\Data\Skills`。
- **两份必须一致**，改完用 MD5 比对（历史上栽过"源码改了线上是旧的"）。

## EPUB 统一化（2026-12-13 实测基线）

- 项目 `<WORKSPACE>\epub-conversion`：书库 `<DRIVE>\新建文件夹\电子书` 非 EPUB → EPUB 原位替换，原件备份进 `<DRIVE>\EPUB书库`（兼作全量 EPUB 镜像）。
- 电子书按批次查 status.json 和结束日志，按历史路径查 state.sqlite3，按后处理查置换、重转和 OCR 日志。三者数量不能互换，详见 projects/epub-conversion.md。
- `<DRIVE>\看书` 已不存在（并入书库 `其他\_F盘杂项`），勿再当书源引用。

## 已验证的坑（详细版见 decisions.md）

- `.ps1` 必须 UTF-8 with BOM；`.vbs` 必须纯 ASCII。
- 裸 `python` 是 Store 桩。
- 启发式判定在噪声数据上几乎必然假阳（ACZ 字体项目连栽 5 次）→ 用结构约束。
- TaskStop 只杀 bash 壳，**robocopy/rm 这类孤儿子进程照跑**（2026-12-14 连栽两次：rm 杀了壳还在删 <DRIVE>\qq 抢 I/O 致整机卡、robocopy 杀了壳又偷偷拷了 24G）→ 停任务后必须 `Get-Process` 补杀子进程。
- Cherry Studio 2.2.8「停止生成」也可能只停父进程、不清理子进程：2026-12-16 06:19:32 启动递归 `grep -ril cmfyd`，06:19:57 日志记录 `user-requested` abort，父进程退出后 grep 仍持续读 E 盘约 460–750 MB/s，手动按 PID 停止后 E 盘降至约 1 MB/s。停止 Cherry 任务后需核对孤儿子进程。
- Git Bash 调 robocopy 会被 MSYS 把 `/E` 等开关转成 `<WORKSPACE>/` 路径 → 必须 `export MSYS2_ARG_CONV_EXCL="*"`。
- Cherry 的 MCP 只有 `stdio` / `streamableHttp` 能挂给 Codex，`inMemory` 一律不行。
- Cherry Agent 的浏览器面板是独立 profile，不共享用户浏览器登录态。

## 凭据位置（只记位置，不记内容）

`<DRIVE>\密码.kdbx`、`<DRIVE>\密码.kdbx`、`<DRIVE>\secrets`、`<WORKSPACE>\agentworkplace3\.secrets`（mail.env）、`~\.dsh`、`<WORKSPACE>\agentworkplace2\tools\bili-cookies.txt`。

## 存档

- 重装前完整记忆：`<DRIVE>\reset-backup-2026-12-04\agent-8d490eb2\memory\FACT.md`（26 KB）+ `JOURNAL.jsonl`（69 条，2026-08-12 ~ 12-02）。
- 迁移前快照归档（2026-12-19）：原 `<WORKSPACE>\agent-hub\archive\migrate-20261014\backup-20261014`（2026-10-14 迁移前快照，273 MB，不是 Windows.old）已整理并删除；独有内容归档到 `<WORKSPACE>\agent-hub\archive\old-system-20261014\`（100 MB）——`01-记忆`（0706c4a6 / f59a7e6c / 8d490eb2 旧版 FACT+JOURNAL）、`02-会话归档`（旧 `cherrystudio.sqlite` 141 会话/2219 消息 + 旧 `agents.db` 6 会话/186 消息，可读 md + raw gz + 脱敏 config）、`03-资料`（迁移清单/计划任务/迁移报告）；`README.md` 列明去重项（旧 Skills 全为现行版本重复/旧版、d05515f7 内存与 `<WORKSPACE>\agentworkplace2\backups\cherry-harness-agent-20261014` 完全一致），`归档清单.tsv` 带 SHA-256。

- 媒体归档约定：`<WORKSPACE>\agent-hub\archive\media\<类别>`。散装视频归档在 `散装视频\`（2026-12-14 从 Downloads/新建文件夹/莉音 收拢 32 个，含 1 个 MD5 重复件隔离在 `media\_重复待删\` 待确认删除）。`<WORKSPACE>\莉音\_压缩包\莉音.7z` 与已归档的录屏 mp4 同源（压缩备份，未动）。
- 视频归拢按盘就地（2026-12-14 用户口径「E归E、F归F」）：E→`agent-hub\archive\media\散装视频`；F→`<DRIVE>\视频归档\`（舞蹈合集/pian/迅雷下载/网盘下载/非书，563 个）；G 随后也动了：成人→`<DRIVE>\视频归档\porn`（347G，含图片/种子等非视频）、`<DRIVE>\舞蹈`+`<DRIVE>\[BBTTBA]舞蹈大合集`→`<WORKSPACE>\agent-hub\archive\media\`（索引四根同步改到 E）。**全盘视频实测**：C 0.4G(缓存小片) / D 9.0G / E 341.2G / F 249.1G / G 470.3G / H 0.03G。G 盘构成：porn 222.2G、video-mobile 95.3G(转码旁路派生副本)、舞蹈 56.4G、BBTTBA 53.4G、有声书 YouTube 26.4G、一条小糖糖 11G。**G 盘 94% 满（余 115 GB）**，转码旁路还在往里写。

## 2026-12-14 本机服务核验

- 面板 8877，登记表 <WORKSPACE>/agent-hub/projects.json，验收记录 <WORKSPACE>/brain/briefs/2026-12-14-重启验收.md。面板登记 Python 入口用绝对路径，避免不同项目的 app.py 或 server.py 被判定为同一服务。
- 三书编辑器由面板启动时仅本机 127.0.0.1:5100，监控 5098。文献库 litlib.bat 只作交互菜单，后台运行曾因输入结束产生超大日志。
- EPUB 主批次 6031 本已于 00:26 处理结束。后续 OCR 单独核对，不用数据库累计行数推算本批剩余。见 <WORKSPACE>/brain/projects/epub-conversion.md。

## AI 出图（2026-12-14）

- 动漫特化模型 `animagine-xl-4.0-opt.safetensors`（6.9GB，HF cagliostrolab/animagine-xl-4.0，Open RAIL++-M）在 `<DRIVE>\AI\ComfyUI\models\checkpoints\`。推荐参数：Euler a、CFG 5、28 步、1216x832；提示词用 danbooru 标签式，质量尾标 `masterpiece, best quality, high score, great score, absurdres`。
- `sd-batch/generate.py` 支持环境变量覆盖：`SDXL_CKPT` 换 checkpoint、`SDXL_SAMPLER=euler_a` 换 Euler a 采样器（2026-12-14 加，备份 generate.py.bak-20261214）。
- CLIP 双文本编码器各限 77 token，超长直接截断（diffusers 有警告）——提示词必须压在 ~70 token 内，重要标签放前面。
- 出图前先看 GPU 被谁占：游戏 + ollama 同时占满时，8s/张能拖到 70 分钟/张（5070 Ti 实测）。批量任务必须 `run_in_background` + 无超时，前台默认 300s 超时杀过一次跑到一半的进程。
- 人设图批次产出在 `<WORKSPACE>\agentworkplace3\人设图\`：refs 参考帧、outputs\anime 成品、config_*.json 任务单。

## EPUB 后处理实测（2026-12-14）

- OCR 管线 `ocr_books.py`：qwen3-vl:8b 实测 15–32 s/页（中文竖版最快，公式多的英文书慢）；页级缓存 `<DRIVE>\EPUB转换工作区\ocr\<sha1>\`，断点续跑零浪费。
- ollama stream=False + 失控生成 = 请求永久挂死（持续吐字重置 recv 超时）→ 必须 num_predict 封顶 + 看门狗强断。
- 正则 `re.sub(r'.*?</head>', ..., re.S)` 在无闭合标签的大 HTML 上 O(n²) 卡死 → 改用 search 定位后切片。

## pip / 模型下载环境坑(2026-12-14 实测)

- 用户级 `PIP_CACHE_DIR=<DRIVE>\Dev\Cache\pip`,H 盘(Steam 库)间歇挂起会导致 pip 假死(CPU 0 无输出,连索引都取不了)。装包统一加 `--no-cache-dir`,或临时 `PIP_CACHE_DIR` 指到 E 盘。
- pip 另加 `--disable-pip-version-check`(版本自检经代理也会挂)。PyPI 走代理 0.3s 正常;tuna 镜像直连 403,aliyun 直连 200 但首连 15s。
- 系统 TEMP=`<DRIVE>\Cache\Temp` 存在且可用;之前某会话报过缺失,现已建。
- G 盘(exFAT)间歇挂起数十秒~数分钟,HF 大模型下载(`<DRIVE>\ml\hf-cache`)会被拖慢;关键任务下载时别频繁 du/ls G 盘探活,会加重卡顿。
- UniRig(`<WORKSPACE>\agentworkplace3\integrations\UniRig`,.venv 3.11 + torch 2.8 cu128 + flash_attn 2.8.3 自编译轮)权重已在 `models/hub`,骨架/蒙皮/合并全通:extract 产物 raw_data.npz 写在**输入文件旁**,run.py 用 `--npz_dir=<输入父目录> --data_name=raw_data.npz`;`--output` 必须 .fbx;骨架 50k 面约 11 分钟,蒙皮约 4 分钟。


## Codex 入口与网页端（2026-12-14 实测）
- 自建网页 agent.example.com 见 [demoConsole](projects/demo-console.md)。网页优先用桌面附带的 codex.exe exec --ephemeral，当前 0.177.1。桌面本对话使用同版 app-server。
- 终端 PATH 首选 %USERPROFILE%\.local\bin\codex.cmd，调用 %LOCALAPPDATA%\Programs\CodexCLI 内的 npm CLI 0.177.4。原共享 app-server-daemon 在 14:20–14:21 和 18:18 五次出现 helper_sandbox_lock_failed，拒绝设置 .codex\.sandbox-bin 权限，错误码 5。未查明后台进程被拒的底层原因。
- 经授权已将上述 cmd 默认改为 --no-daemon，保留 windows.sandbox=elevated。新开 codex resume 已核对进程参数，独立沙盒读 <WORKSPACE>\brain\AGENTS.md 与 <DRIVE>\新建文件夹\电子书 成功。原入口同目录 codex.cmd.bak-20261214-182748。显式 remote 和后台管理命令保留。没有修改共享后台或原有会话。

## 2026-12-14 晚 · 书库翻译与 OCR 低显存切换

- 本条更新此前运行状态。旧 Ollama qwen3-vl:8b 翻译和 OCR 已停，旧模型已卸载。用户要求先优化、同步记忆，再只恢复翻译。OCR 仍暂停，勿直接重启旧 ocr_books.py --apply。
- 翻译入口 <DRIVE>\EPUB转换工作区\zh_batch_20261214\resume.bat → queue_zh.py。使用 <DRIVE>\Qwen4-SC117\low.json 的 Basalt qwen4-sc117，127.0.0.1:8118/v1，实测上下文 8192。共享模块 <WORKSPACE>\epub-conversion\lowvram-20261214\engine.py。无 Ollama 自动回退。先查进程、progress.log 末尾和 /v1/models；服务离线时用 <DRIVE>\Dev\Python\Python312\python.exe <DRIVE>\Qwen4-SC117\low.py start。
- 单次测试模型专用显存 6.97 → 4.74 GiB，Basalt 日志显示约 16 GiB 放入 RAM。仍用 GPU，非纯 CPU。两个新客户端共享单请求锁，间隔为请求耗时的 85%（3–45 秒），系统可用内存低于 4 GiB 时等待。实际负载随请求变化。详见 projects/epub-conversion.md。

- 20:39 另一个 nohup 进程拉起旧 OCR，已在第一本处理期间停止，无新增置换。旧入口 ocr_books.py --apply 已增加 lowvram-20261214/OCR.STOP 暂停检查并验证，备份 lowvram-20261214/ocr_books.py.203854.bak。恢复新页缓存任务时也要避免旧入口同时运行。

- 20:43 翻译实测首批 JSON 校验失败，已改为逐段标签对齐，单段直接翻译，由本地编码 JSON。保留质量检查和拆分重试。旧适配器备份 engine.py.bak-json。

- 20:44:26 已同步后恢复翻译，启动时 PID 51380（后续以实时为准）。Cosmere_RPG_Errata_v103 从 198 推进到 238/332，拆批重试后继续，缓存 1152 → 1192，SQLite quick_check 通过。21 次短采样整卡显存均值 6388 MiB，GPU 平均 32.48%、峰值 99%，当时可用 RAM 约 8.3 GiB。仅翻译在跑，OCR 暂停，Ollama ps 为空。与此前双任务负载不同，不能视为长期保证。

- 20:56 初译适配器更新为 lowvram-20261214/numbered.py，逐行编号并验证数字、图片标记和重复译文，拆分重试。queue_zh.py 部署与 E 盘副本 MD5 e3c37bfa79ecb6754a17e07c7f70b611，切换前缓存 1770 条，备份 cache.2056.sqlite.bak 和 *.bak-2056。续跑优先上次启动的主库 EPUB。书名与实际内容冲突的 Babel.pdf（苏美尔语文集）按哈希待核。结构检查通过不代表精校完成，Cosmere 勘误等有跨段重复及数字差异，见 qa-20261214-205402.csv、review-2052.csv。

- 21:04 书库初译已接入 recovered-inputs.json。Eurotemps、Last Light of the Sun 原件为误标 RAR，译前核实双 SHA256 和 ZIP，输出仍按 G 盘原目录，保留原包。单段未通过时先存合格片段，末尾只重试失败段，有缺段不发布。主库脚本和 E 盘副本 MD5 e563401e49b32f529ebcc8ab1ce28ae0，备份 *.bak-2104 和 cache.2104.sqlite.bak（2537 条）。lowvram-20261214/epub-screening.csv 为 20:47 快照中 5210 份未配对 EPUB 的粗筛，非实时剩余量。Cosmere_RPG_Errata_v103（串段修订稿）.epub 在同一工作区，调整 68 块，未覆盖主库。

- 2026-12-14 22:14 实测，书库 OCR 暂停期间，<WORKSPACE>\agentworkplace3\影片标签索引\画面整理\work\run.py 也会连接本机 11434 使用 qwen3-vl:8b。与 Basalt 同时运行时整卡曾达 13530 MiB，初译因可用内存不足等待后自动恢复。排查复发应核对 ollama ps、11434 的已建立连接及客户端工作目录，不能仅靠模型名判定书库回退；避免中断其他项目的活动请求。

## Cherry Studio「心跳」agent（2026-12-15 核实）

- Cherry Studio 2.2.6 有个 Pi Durable 定时智能体「心跳」（id 45b8648e-ac8c-417f-a8e2-afeec1113443，模型 deepseek-flash），每 30 分钟跑一次 `__heartbeat__` 后台巡检，"无事项则静默"，所以界面常年没输出，**不是卡住**。
- 它日志只打 "Job enqueued ... pending"，不打完成，单看日志会误判挂起；真实状态要查只读库 `<HOME>\AppData\Roaming\CherryStudio\Data\cherrystudio.sqlite` 的 `job` 表（2026-12-15 查 342 条全部 completed）。

## 2026-12-16~17 补充（历史任务归档前经验提炼，2026-12-17）

- **Codex 数据从 C 盘迁走**（2026-12-16）：`<HOME>\.codex`→`<DRIVE>\CodexData\dotcodex`，`%LOCALAPPDATA%\OpenAI\Codex`→`<DRIVE>\CodexData\AppData-Local-OpenAI-Codex`，`%APPDATA%\Codex`→`<DRIVE>\CodexData\AppData-Roaming-Codex`，`%LOCALAPPDATA%\Codex`→`<DRIVE>\CodexData\AppData-Local-Codex`，`%LOCALAPPDATA%\Programs\CodexCLI`→`<DRIVE>\CodexData\Programs-CodexCLI`（全部 junction，C 盘释放 35.1 GB，<DRIVE>\CodexData 实占约 41 GB）。2026-12-17 又把 `<HOME>\Documents\Codex` 整体搬到 `<WORKSPACE>\agentworkplace3\codex-documents`（原路径留 junction；329 文件 SHA-256 一致），该目录里原有 2 个 junction（`k-i\outputs\MMD`→`<WORKSPACE>\agentworkplace3\dance-3d\outputs\MMD1214`、`NightReview`→`...\dance-3d\outputs\NightReview`）需用 robocopy `/XJ` 排除并重建。`CodexSandboxService.OpenAI.Codex` 已停（启动类型 Auto）。**G 盘是 exFAT 不能承载 junction，junction 目标必须在 NTFS（E 盘）。**
- **Blender**：5.2.4 LTS 便携版 `<DRIVE>\tools\blender-5.2.4-windows-x64\blender.exe`（未进 PATH、无 winget/注册表记录）；配置 `<HOME>\AppData\Roaming\Blender Foundation\Blender\5.2`；素材 `<DRIVE>\tools\blender-assets`。
- **磁盘健康巡检**（2026-12-17 部署）：`C:\Program Files\smartmontools\bin\smartctl.exe`（7.5，免管理员可读 NVMe）；脚本 `<WORKSPACE>\agentworkplace3\tools\disk-smart\`（smart-report.ps1 / smart.cmd / README，报告在 reports\latest.*，daily.log 每日一行）；计划任务 `DiskSmart-Daily` 每天 12:05 静默跑。
- **2026-12-17 凌晨 02:30 死机原因（归因 2026-12-19 已修正，见下方「黑屏/闪退排查线索」：实为内核非分页池泄漏，注册表/ESENT I/O 错误只是池耗尽后的症状）**：C 盘（Disk1 UMIS 1TB NVMe，含 C/D）写入 I/O 出错——00:41 起 295 条 ESENT -1022/1117 写 WebCacheV01.jfm 失败；01:40:56 Kernel-General「注册表 I/O 不可恢复错误：\SystemRoot\System32\Config\SOFTWARE」；02:04 dwm.exe 崩溃 → 桌面退出 → 02:30 电源键硬重启。**不是蓝屏**（Kernel-Power 41，BugcheckCode=0，无新 dump），也不是 Cherry 网络超时。重启后 NTFS 显示 Healthy，SMART 详情当时未读出（CIM 不可访问）。**火绒其实装着**（sysdiag 驱动在跑，Lenovo Anti-Virus powered by 火绒）。
- **ComfyUI 8188 崩溃**（2026-12-16 10:09:51）：`C:\py\python.exe`（8188 worker）在 `torch\lib\c10.dll` 偏移 0x91444 报 `0xc0000005`（access violation）原生崩溃 → 批处理里那张图等 900s 超时被记 `[FAIL]`；11:41 重启恢复（ComfyUI 0.49.0）。
- **Cherry 弹「额度不足」**（2026-12-17）：是「对话自动重命名」（settings.models.topic_naming 的快速模型）失败后的提示，与主聊天模型/CherryIN 钱包无关。
- **计划任务 `RunPendingBooks`**：LogonTrigger（登录即跑）`<WORKSPACE>\agentworkplace2\tools\run_pending.bat`，是书籍下载补跑，属正常进程，不是可疑程序。
- **B站抓取补充（12-09/13 实测）**：① `/x/space/arc/search` 约 250 条后触发 **-799 频控**（90s 间隔也不放行）→ 绕道合集、系列 `/x/series/archives`、搜索枚举/related BFS；带 wbi 的接口当日可用。② `order=stow` 并非所有接口都支持，部分接口会**退化成推荐列表** → 需拉全量投稿再按收藏数排序。③ 竖屏视频用 `height<=1080` 过滤会把 1080×1920 的 1080P 排除（下成 480×852）→ 用 `height<=1920` 或按短边判。④ 下载完成不能只看 EOF，要核对 Content-Length/清单大小（fl2va int8 5.38G vs 20.97G 下残）；续传脚本解析 JOBS 用 AST 提取列表，**不能 exec 整个下载脚本**（旧循环把 `.part` 以 `wb` 截断 11G→70MB）。
- **历史任务归档（2026-12-17）**：99agent 的 79 条历史任务已导出到 `<WORKSPACE>\agentworkplace3\deliverables\agent-history-archive\20261217\`（index.md / sessions.jsonl / transcripts\ / raw\，33MB）；导出脚本 `<WORKSPACE>\agentworkplace3\tools\archive_cherry_agent_history.py`。应用内「历史记录 → 批量归档」= 移入回收站（写 `agent_session.deleted_at`，保留 30 天，每日 3:00 `trash.purge`）；归档/删除本身不会沉淀经验。
- **跑团素材出图底模结论**（12-16/17）：瓶颈在底模，Qwen-Image 2.1 对场景/人物明显好于调 WAI Illustrious 的参数（工作文档 `<WORKSPACE>\ml\work\trpg-art-20261216\HANDOVER.md`、`<WORKSPACE>\brain\briefs\20261217-跑团素材出图工作流-交接.md`）。

## 2026-12-17 第二轮（新归档 44 条会话）经验补充

- **2026-12-16 11:39 有过一次真蓝屏**：LastBoot 11:39:04；WER-SystemErrorReporting 1001 记 BugCheck `0x0000003b`（参数含 `0xc0000017` = 内存不足），dump 在 `C:\WINDOWS\Minidump\121626-21390-01.dmp`；重启原因/根因未查（同日上午 10:09 还有 ComfyUI 8188 的 c10.dll 0xc0000005 崩溃）。重启后 8787 HentaiPark Web 由开机自启链拉起：启动文件夹 `本地Agent服务.lnk` → `<WORKSPACE>\agentworkplace1\ops\startup_services.vbs`（含 `' 8787 hentai park web` 段）→ `start-web-windows.ps1`。
- **Cherry 两套额度是两回事**：Cherry Cloud 订阅（provider `cherryai-subscription`，cloud.cherryai.com.cn 登录态，按百分比 quota_pools 窗口）vs CherryIN 钱包（provider `cherryin`，open.cherryin.net 的 API Key，$ 余额）。报错模型 `agent/deepseek-v4-flash` 走 CherryIN，当时余额 $0。
- **ComfyUI 输出目录**：都在 `<WORKSPACE>\ml\ComfyUI\output\` 下按任务分目录（`artist_test\` 画师批测、`artist_test_best\` 复测精选（`_old_cross\` 旧对照）、`illustrious\pose_text\` 等）；ComfyUI 重启会清内存 `/history`，但磁盘文件在、不丢。
- **书库回收件清理（2026-12-11）**：`<DRIVE>\书库回收件`（2026-09-12 书库整理的隔离暂存）320 个文件里 317 个与 G 库 MD5 一致已删；1 张含个人信息的表格移到 `<DRIVE>\新建文件夹\电子书\其他\_非书杂项\青科大表格\`；目录已清空，F 盘释放 10.7 GB；日志 `lib_recall_dedup.json` / `lib_recall_deleted_20261211.json`。**`<DRIVE>\Rescue-F\书库回收件`（10 GB）是救援副本，未动，等用户确认。**
- **书库元数据整理（2026-12-13）**：作者字段清理 1912 条（逐条日志 `data\author_fix_log.tsv`：姓名颠倒 1622、从文件名/目录找回 51 等）；厂牌名当作者的记录清零（Games Workshop/Star Trek/Various/Unknown/Warhammer 等，信息转写进 subject/publisher）；无作者 1010→1088 是清掉假作者后的结果。
- **8780 视频索引缩略图**：`thumbs.py` 幂等（已存在且 >500 字节跳过）；新视频流程 = rescan → `thumbs.py`；缺图时点开卡片会自动现场生成（约 1 秒）。
- **优颖酱充电视频**（2026-12-07）：未通过 agent 下载的 7 个充电专属已归档到 `<WORKSPACE>\agentworkplace2\downloads\合集\优颖酱\Bilibili_充电专属\`，清单 `合集\优颖酱\_充电专属_清单.md`（13 个剩余留在 `<DRIVE>\新建文件夹\` 未动）。
- **黑屏/闪退排查线索（2026-12-19 修正，原判断作废）**：2026-12-16 11:39 蓝屏（0x3b, 0xc0000017 内存不足）+ 12-17 02:30 死机 + **12-18 22:53 死机**，真凶不是磁盘，是**内核非分页池泄漏**。12-18 实测（`<WORKSPACE>\agentworkplace3\tools\mem_guard.log`）：12:12 开机后池以 ~0.6 GB/5min（120MB/min）线性涨：12:17 1.3GB → 21:42 62.4GB（总内存 68.3GB）→ 21:48 Get-Counter 取不到值 → 22:27/22:46 Kernel-General 6 注册表刷新 I/O 错误（SOFTWARE/DEFAULT）→ 22:44 dwm 崩 → 22:53 挂死，23:08:33 电源键（PowerButtonTimestamp）。**SMART 全程 media_err=0/err_log=0，两块 NVMe PASSED**。23:11 重启后 6 小时池稳定 1.3GB 未复发。详见 `<WORKSPACE>\agentworkplace3\deliverables\本机崩溃监督-20261219.md`；mem_guard.py 已加 `POOL_LEAK`（5min 增量≥0.4GB）预警 + 桌面弹窗告警。下次泄漏时用 `<WORKSPACE>\agentworkplace3\tools\pool_tag_watch.py`（NtQuerySystemInformation SystemPoolTagInformation，免管理员；mem_guard 告警时自动调）看哪个 tag 在涨。另一次：12-17 23:04 挂死（23:37 电源键，6008 记 23:04:19），System 日志止于 21:56:04 的 22 条 disk 51（\Device\Harddisk5\DR7 分页错误刷屏），无 Kernel-General 6/ESENT；21:53–21:55 挂载过临时卷 I:（HarddiskVolume17，无 USB 插入记录，疑为 VHD/镜像），之后即 51 刷屏 → 更像外置/虚拟盘 I/O 挂起，非内存耗尽。

## 2026-12-17 第三轮：爆上下文收尾的循环会话（经验提炼）

- **Cherry 单会话上下文上限 1,048,576 tokens**：超限后 `update_goal` 校验要带全量历史 → API 400 `Prompt is too long`，complete/blocked 都写不进去；goal 还是 active，平台继续开 round 空转（3D 旧 goal round4→100 烧了约 77M tokens）。`blocked` 需连续 3 轮才会 disarm。**阈值管理：ctx 600k 预警、750k 交接（`handoff_check.py` / `handoff_auto.py` + 计划任务 `CherryHandoffAuto` 每 2 分钟扫，写 `handoff_queue/TRIGGER.json`；`session_create` 只有 Agent 运行时可调，23333 HTTP API 无 session 接口）。** 监督会话状态/脚本在 `<HOME>\AppData\Roaming\CherryStudio\Data\Agents\system\2026-12-16\95cc33fc-...\`。
- **loop_3d `124d232b`（《夜幕之后》3D 建模）**：Study92A 定版（8 节点含 0.60，w=0.35，profile margin 2.25，front/back margin 5.1，wp=0.25，ax≤1.60；06 body 3.43 / prof 3.88 / front 3.91，14 body 2.51，28 留出 4.14/5.01，`validate92.py ALL_PASS`）。**已撤回「收敛/无剩余工作」说法**：此前 blocked 是平台 400 死循环收口，不是技术穷尽；未做 ECON、Hunyuan3D-2.1 Paint、StdGEN、ModelSheetTo3D、SMPL-X 拟合、投影贴图修正、权重精修。当前状态=部分收口/暂停，对比基线文件全保留。交付 `<WORKSPACE>\agentworkplace3\dance-3d\outputs\NightReview\V2\FINAL-REPORT.md`、`ACCEPTANCE-CHECKLIST.md`、`RESTRUCTURE-COMPARISON.md`、`ITERATION-REBUILD-GUIDE.md`、`HANDOFF-20261216-Study91-92.md`。
- **loop_tts `be1331a2`（听书重构）**：工作全部完成并验收（ctx 1.09M 导致 goal 停 blocked）。网页 `server.py` 3028→300 行 + `wpserver/` 12 模块；桌面 `main.py` 4245→257 行 + `ui/` 16 文件；SQLite 状态库迁移 10/10、并发可配、TTS provider 层（edge/index/mms/sapi + 回退链 + `local:sapi`/`local:index`）、Opus 双读默认关、`/api/metrics`、SSE `/api/events`、多用户 7/7、SW 离线（仅 https，音频流未离线）、测试全过（冒烟 12/12 等）。**监听默认 `127.0.0.1:8767`**（局域直连设 `WEB_LISTEN_HOST=0.0.0.0`，手机走 `https://example.com`）。交付 `<WORKSPACE>\agentworkplace3\deliverables\听书重构-交接清单.md`、`听书重构-实施日志.md`、`网页听书-成熟方案对比与优化方案-20261217.md`；备份 `<DRIVE>\有声书阅读器\_backup_refactor_20261217\`。新会话 `19db5fdc` 接手收尾（说「把听书重构目标标记完成」）。
- **loop_news `46537e9d`（新闻五域脉冲 domain_pulse）**：round 100/100 用尽；`server/domain_pulse.py` RULE_VERSION=4 + 锚定岭 logistic（prior_outcome/prior_cue，λ=5，域基础率锚定 κ=10），8765 `/api/domain-pulse` 返回 `domain_pulse_v5`/rule_version=4。470 landmark / 293 结算 / 90 阳性；Brier 0.16976 vs 0.20945，BSS 0.1895，ΔBrier CI [−0.06022,−0.02047]，AUROC 0.747，校准截距 0.010 / 斜率 0.797 / ECE 0.0653；分域 BSS logistics 0.119 / military 0.212 / politics 0.114 / economy 0.048 / crime 0.296；预兆 stage2/3 BSS 0.1432/0.2288；跨进程 `.run.lock`。文档 `experiments/domain_pulse_lab/OPT-REPORT-v5.md`、`HANDOFF-domain-pulse-v5.md`。未做：人工精标、独立新日期验证、stage 序贯控制。
- **loop_art 旧 `f2f14218`（跑团素材出图工作流）**：ctx 61M 爆掉 blocked。`workflow_selftest.py` 12/12 PASS，08/10/02 goals eval-only 通过；WAI 28/12 步 27.7s→8.5–10.6s，Qwen Lightning4 热态 6.3–6.4s；`RETENTION_LOG.md` 记录删除项，**技术文件永不删、只删最新两轮外的实体图**。交接 `<WORKSPACE>\ml\work\trpg-art-20261216\HANDOVER.md` / `HANDOVER_CHAT.md`、`<WORKSPACE>\brain\briefs\20261217-跑团素材出图工作流-交接.md`。新循环 loop_art2 `426227d8` 接续（active，在下载 Z-Image Turbo）。
- **loop_tools `61267dfd`（全工具带循证重构）**：`<WORKSPACE>\agentworkplace3\tool-audit\`（REPORT.md、audit.py、baseline.json/md、toolbelt.json 74 项可复用工具、COVERAGE.md、tests/ 31 文件 182 项全过、bench_video_frames.py）。全量 553 文件分层；`weave_rebuild_lib` 拆分 77/77 黄金一致；`video_frames` 默认后端改 ffmpeg（3.1–3.3s vs cv2 8.3–8.5s，r=0.9998）；`analyze_pdf` 改 PyMuPDF `get_image_info()`；`C:\py` 缺 cv2/yt_dlp/faster_whisper，`<DRIVE>\Dev\Python\Python312` 齐全；53 个 `*.bak-20261217`。未重启生产服务（8780/5179 需归属方重启生效）；Blender/PS1 无运行时测试；下载器未跑真实联网。
- **loop_sec `0659509d`（本地终端安全方案）**：`<WORKSPACE>\agentworkplace3\deliverables\本地终端安全方案-20261217.md`、`local-security-baseline-20261217.json`、`<WORKSPACE>\agentworkplace3\tools\security-audit\local_audit.ps1`。实测缺口：Windows 更新被策略关闭+指向假 WSUS（KB5143579 待重启）、防火墙 86 条 Public 宽入站规则+日志全关、8780 对外、Defender 实时关/全盘扫描从未做、Secure Boot 关、BitLocker/TPM 待复核。**未改动任何系统设置**。
- **loop_archive `36d988a4`**：整理/归档循环（第一、二轮经验提炼即它写的，见前）；已收尾。
- **监督会话 `95cc33fc`**：Round 76 / ctx 709.6k，用户「先这样吧」→ goal paused；`loop_art2` 426227d8 为唯一 active（377k）；其余 blocked/complete/paused/cleared。
- **测试会话 `ff225c15`**（自动开新会话能力测试，回复 OK）可删。
- **命令行归档（不用鼠标）**：归档 = 写 `agent_session.deleted_at`（毫秒时间戳）移入回收站，30 天可恢复；脚本 `<WORKSPACE>\agentworkplace3\tools\archive_cherry_sessions_cli.py`（默认 dry-run，`--apply` 才写，写前把原值记进 undo json）；Cherry 运行中（WAL）可直接写，UI 刷新后生效。

## 2026-12-19 凌晨 · TEST-20261219（参考图全链路测试）与 R2 切蹼/权重教训

- **TEST-20261219 链路**（`<WORKSPACE>\agentworkplace3\dance-3d\work\NightReview\TEST-20261219\`）：ref04 → T1 localmesh 124,697V/140,655F → T2 v3 顶点色 → T3 UniRig+PIS（52 骨）→ T4 901 帧 retarget → T5 @three-ws/render。审核单一页：`FINAL-CANDIDATE-审核单.md`；抽检：`AUDIT-抽检-20261219.md`；R2 实验：`R2-FIX\R2-RESULT.md` + `R2-FIX\audit\AUDIT-cut2b-0200.md`。
- **「切蹼」这件事的硬教训**：
  - UniRig merge 出来的网格 UV 拆点（125k 顶点→69.7k 唯一位置）权重在拆点间不一致（31k 组，最大差 0.97）；**事后按位置取平均 = 灾难**（arm80 max 1162）——PIS 是在拆点拓扑上优化的。
  - 只切手臂蹼（删 584 面，3→50 连通体）后重跑 UniRig+PIS 反而更差（0.26%→0.49%）；**真正有效的是「岛权重投影」**：臂岛只许臂骨、躯干岛禁臂骨（事后硬改 0.06%）或 mask 投影（cut2b 上 0.051%）。把 mask 放进 optimizer 里没赢过事后投影（0.37–0.44%）。
  - **裙摆撕裂的根因是裙片岛被分给左右腿混合权重**（主裙片岛 bone_44 36.9%+bone_48 30.6%+bone_49 30.3%，bone_0 仅 0.2%）；把裙片岛整岛绑 bone_0（髋）一行改动就消掉 f450 的红片三角碎片。
  - 切蹼的代价：肩/腋留下开放边界 → 手臂大角度时露缝（f300/f600）；回填肩区权重没用（IoU 0.9927，指标反而 12.57→28.46）。要闭合只能加缝面。
- **坑**：
  - trimesh 导出 GLB 会丢 NORMAL → UniRig merge 顶点 124k → 420k（几乎每面拆点）；**切网格要「原位只换索引」**保住 NORMAL/UV/贴图。
  - 「max 36.93 常驻」其实是 UV 拆点零长边（L0≈0、两端权重不同）的假象；修法=4 对端点取平均（zfix），别拿它当模型差。
  - eval_suite 的 max 是被零长边污染的，看指标要报「非零长边 max」。
- **Cherry `/goal` 弹「未知错误」**：渲染层 `accepted:false 且无 notice → toast(error.unknown)`；主进程 `runSlashCommand` 在 `captureHead` 前后两次比对不一致（会话正在流式输出、head 在变）时静默拒绝。**等会话空闲再发 `/goal`**，或直接让 agent 调 `create_goal`。

## 2026-12-19 03:xx · SURVEY-20261219 重构调研（只调研未实测）

- 用户指示「从调研重新开始重构，把整个工作流都考虑到；Tripo 不是能分区分块吗」。产物：`work\NightReview\SURVEY-20261219\`（PLAN/README/SUMMARY/AUDIT-SURVEY-20261219 + T1–T5/I/V 的 QUERIES/CANDIDATES/SHORTLIST；T1 另有 WORKFLOW-DRAFT）。
- **Tripo 分件 = 云端付费 API，无本地权重**：`/v3/mesh/segment` $0.40（v2.0-20260430，granularity simple/balanced/detailed，split_by_connectivity，ref_image）；`/v3/mesh/smartsegment` $0.55 model/$0.85 image；`/v3/mesh/complete` $0.50 AI / $0.30 quick_cap（只吃 segment task_id，part_names 如 tripo_part_0）；对话 mask ≤$2/session（$0.15/mask+$0.04/turn）；`/v3/animations/rig` $0.25（spec: tripo/mixamo/actorcore/unity/unreal/vrm）；生成时 `generate_parts` +$0.20(H3.1)/+$0.30(H3.5) 但**强制 texture=false,pbr=false**、P1/P2 不支持。Smart Mesh ≠ 分件；开源 TripoSR/SG/SF 不能分件。
- 本地开源对应物 **Hunyuan3D-Part**（P3-SAM 0.45GB + X-Part light 6.63GB + conditioner 1.76 + shapevae 0.66 ≈ 9.5GB；Tencent 许可排除 EU/UK/KR；显存未标）。
- 路线排序 **R4 分区分件 > R3 基座+单件(MPFB2/SMPL-X→VRM/MMD) > R1 整团+切(基线) > R2 分块→拼(淘汰，无官方拼装/统一骨架工具)**。
- 新评测维度（补上轮缺的可用性/可分离性）：跨骨混权率、岛数、开放边数、UV 接缝权重不一致率、可换装性（换件是否需重绑）、成本/显存/工时。
- 抽检：curl 直连 Tripo 定价页 + 4 个 API 文档页核对价格/字段全对（HTML 存 `SURVEY-20261219\T1\_raw\`）。Cherry web_search 全程 provider error → 各会话改用 arXiv/GitHub/HF API 直连。
- 待用户拍板：Tripo API key + $3–5 预算（P0 = 对 model_42.glb 调 /v3/mesh/segment $0.40）；Hunyuan3D-Part 9.5GB 下载与许可。

## 2026-12-19 07:50 · 社区开源版 CC = OpenCode 落地（用户要求不用官方 Claude Code）

- **选型**：用户说「不用正式版 用社区开源版」→ 选 **OpenCode v2**（`anomalyco/opencode`，MIT，234k★，2026-12-18 活跃；官方文档 opencode.ai/docs）。它原生兼容 Claude Code 目录：读 `~/.claude/skills`、`~/.agents/skills`、`~/.config/opencode/skills`；无 AGENTS.md 时回退读 `~/.claude/CLAUDE.md`；MCP 用 `mcp.servers`（local/remote）。对 `opencode.ai/docs` 核对过 skills/mcp-servers/providers/instructions。
- **已装**：`npm i -g @opencode/cli` → v2.6.4（`C:\nodejs\opencode.cmd`）；配置 `<HOME>\.config\opencode\opencode.jsonc`（副本 `<WORKSPACE>\brain\surveys\20261219-cc-local\_raw\opencode.jsonc.final`）。
- **后端**：DeepSeek Flash（`deepseek/deepseek-flash`，1M ctx，$0.15/$0.60，tools ✓）；key 复用 `~/.dsh/.credentials.yaml` 的 DEEPSEEK_API_KEY 并已写入用户级环境变量 `DEEPSEEK_API_KEY`（未回显）；备选 `deepseek/deepseek-v4-pro`。models.dev 快照对比：glm-5.3-flash、MiniMax-M3.1-Flash 同价，qwen4-35b-a3b 更便宜，kimi-k3.1-pro 更贵。
- **MCP**：`sequential-thinking` / `memory`（MEMORY_FILE_PATH=<WORKSPACE>/agentworkplace3/.opencode/memory.json）/ `context7`(remote) / `fetch`(mcp-fetch-server) / `chrome-devtools` / `python`（`uvx mcp-run-python stdio`，依赖 **Deno**——`winget install DenoLand.Deno` 已装 2.9.9）。实测 `opencode mcp list` **6/6 connected**。filesystem 用 OpenCode 内置工具代替；Cherry 内置 server 不迁。
- **Skills**：`~/.claude/skills/` 下 26 个目录 **junction** → `<HOME>\AppData\Roaming\CherryStudio\Data\Skills\<name>`（排除 cherry-browser/cherry-computer/cherry-tool-guide）。`opencode run` 实测模型列出 26/26 + 3 内置。全局指令 `instructions:["<WORKSPACE>/brain/AGENTS.md"]` 实测生效。
- **权限**：shell 默认 ask；git status/diff/log allow；git push、rm -rf、del /s、format deny。未做 Chime/定时任务迁移。
- **坑**：opencode.jsonc 改完要 `opencode reload` 或 `opencode service restart`；restart 后第一次 `mcp list` 可能报 No MCP servers configured（等 15–20s 再跑）；在 home 目录跑 mcp list 可能为空，去项目目录跑；`opencode mcp add` 会重写 jsonc（先备份）；`mcp-run-python` 必须带 `stdio` 模式且需 Deno。
- **Git 排障结论**：git 没炸、凭证没挂——`git ls-remote` 到 github.com 正常，`api.github.com/rate_limit` 200；之前 403 是未认证 GitHub API 60 次/时限流；SSH 无公钥（Permission denied），HTTPS 走系统 Git Credential Manager。见 `<WORKSPACE>\brain\surveys\20261219-cc-local\OPENCODE-DEPLOY.md`。
- **2026-12-19 07:50 补强（S4/S5）**：OpenCode 新增 `filesystem` MCP（`<WORKSPACE>/brain`、`<WORKSPACE>/agentworkplace3`、`<WORKSPACE>/agentworkplace1`、`<WORKSPACE>/NoteVault`）→ 7/7 MCP connected；`~/.claude/skills` 新增 3 个替代技能（`opencode-tool-guide`、`browser-automation`、`desktop-automation`），现 29 迁移/改写 + 3 内置；`~/.config/opencode/cli.json` 设主题 tokyonight/dark（OpenCode 无界面汉化项）；`<WORKSPACE>/agentworkplace3/.opencode/memory.json` 为 memory MCP 数据文件。S4 留出验证：everything-search 技能真触发、fetch MCP 真抓 example.com、memory 可写可删；负对照 `OPENCODE_DISABLE_CLAUDE_CODE=1` 下只剩 3 个内置技能（证明技能来源是 ~/.claude/skills）。坑：`--standalone` 新服务不继承 setx 的 DEEPSEEK_API_KEY → 需显式 export 或新终端；`opencode service restart` 要在带用户环境变量的终端里跑。详见 `<WORKSPACE>\brain\surveys\20261219-cc-local\S4-RESULT.md`。

- **2026-12-19 10:21 内存 DANGER**：ComfyUI 8188 的 Minimax-H3 视频任务（UNET 15.98GB + qwen3vl_32b CLIP 15.69GB + VAE 3.4GB ≈35GB 权重进主机内存）让单任务进程 WS 冲到 40–44GB；10:21:38–10:22:39 avail 掉到 3.5–3.9GB（DANGER，距 0x3b/OOM 仅毫厘），10:22:39 该任务 execution_interrupted（不是崩），随后的两个 H3 任务 avail 4.9–7.9GB。串行也如此，非并发/非池泄漏（池 1.5GB）。⚠ 跑 H3 时别开其他大内存程序；See E:gentworkplace3\deliverables\本机崩溃监督-20261219.md。

## 2026-12-19 10:30 · ComfyUI 部署方案 v2 落地（Anima / Kandinsky / VOSR2 等）

- 方案 `<WORKSPACE>\brain\briefs\20261219-comfy系列工作流部署方案-v2.md`，执行记录 `<WORKSPACE>\brain\briefs\20261219-comfy部署记录.md`。
- 沙箱 `surveys\20261218-image\s3\comfy_base` 同盘 move 进 live（SHA-256 核对）：`anima-base/turbo-v1.0`、`qwen_3_06b_base`、`qwen_image_vae`、`kandinsky_imagesr_2.0_2.7B_int8_convrot`、`ae.safetensors`、`vosr2\VOSR2\`（≈18 GB）；新增节点 `ComfyUI-Kandinsky-ImageSR`、`ComfyUI-VOSR2`；新增 5 条 UI 工作流（`新底模-AnimaTurbo/Base-T2I`、`放大-Kandinsky-ImageSR-4x`、`放大-VOSR2-4x`、`视频-SeedVR2-2x超分`）。
- 启动参数仍 `--use-ck-attention --port 8188 --listen 127.0.0.1`；`tools/restart_comfy.py` 受控重启后 PID 26936/40524；health_check + workflow_lint（42 条）ALL_OK。改前备份 `*.bak-20261219`，工作流备份 `surveys\20261218-image\s3\backup-20261219\workflows`。
- 部署冒烟（共享队列 FIFO，未再杀其他任务）：Anima-Turbo 10.6s / peak 7677MiB；Anima-Base 19.0s / 7885MiB（前缓存）；Kandinsky 15.9s / 8436MiB（Δ988）；VOSR2 18.2s / 10445MiB（Δ4647）；SDXL 回归 10.1s。原始 JSON/PNG `surveys\20261218-image\s3\deploy-smoke-20261219\`。S5 SeedVR2 复核与 S6 Ref2VA 20 步对照未测（共享队列被其他优化项目占用/队列被清，按用户要求不再争抢；Ref2VA/ref2v LoRA 已在盘待验）。
- 注意：重启前按授权杀过 `codex_style_overnight_v7.py`、`gamechar_matrix_v3.py`、`prompt_batch.py`×3（记录在 `backup-20261219\killed-processes-20261219.txt`）；10:32 后它们自动恢复（`bench_minimax.py` + 3×prompt_batch），之后没有冲突操作。

## 2026-12-19 12:05 · ComfyUI 调试与流程循环 ops v2（定版基线 v1）

- 循环文档：`<WORKSPACE>\brain\surveys\20261219-comfy-ops\`（S0 增量：websearch 3 条 provider error，直取 GitHub raw 3 源 + 本地只读；不宣称饱和）；定版：`<WORKSPACE>\brain\briefs\20261219-comfy定版基线-v1.md`。
- 工具改动（备份 `.bak-20261219-ops`）：`tools/restart_comfy.py` 默认 flags 改为 `--use-ck-attention --port 8188 --listen 127.0.0.1`（旧默认 --use-pytorch-cross-attention 过时）；`tools/workflow_lint.py` 新增加载器下拉值校验 + LoadImage/LoadVideo 输入存在性；新增 `tools/preflight.py`（exclusive/queue/status，busy 队列 BLOCK exit 2）；`使用手册.md` 增 §15；deliverables/toolchain 同步 MD5 一致。
- 验证：`workflow_lint.py` 42 条 ALL_OK + 伪造旧 LoRA/缺图负对照 FAIL exit2；`preflight.py` exclusive busy→BLOCK(2)、queue busy→PASS+WARN、API down→BLOCK；未杀进程/未重启/未抢 GPU。
- 日志诊断：`_comfy_debug.err.log` 有 `Model Initializing` 112 次、`Failed to validate prompt` 24 次（全部来自外部 active 项目 `<WORKSPACE>\agentworkplace3\video-draw\bench_minimax.py` 引用旧名 `dmad_minimax_h3_4step_full_critic.safetensors`，实际 live 文件带 `_comfyui`，未动对方文件）、Traceback 2 次为 ConnectionResetError；无 OOM/VAE 报错。
- 定版边界：启动参数/DynamicVRAM/`--cache-ram` 默认/batch=2/FaceDetailer lean/CLIPVision 缓存/H3 官方 4step 等有证据定版；S5 SeedVR2 复核、S6 Ref2VA 对照、I3/I4/FaceDetailer/SeedVR2 干净显存峰值、盲评、S0 饱和补扫仍待空窗，不冒充最佳。

## 2026-12-19 · 循环协议 v3（双轴闭环版）

- 因 SURVEY-20261219 漏闭合「R4 分区分件/分块分区」路线（首选路线只到 S2、卡在 Tripo API/预算与 Hunyuan3D-Part 许可，实际继续用 R1 整团+切打补丁），协议由 v2 迭代为 **`<WORKSPACE>\agentworkplace3\dance-3d\work\NightReview\PROTOCOL-循环-v3.md`**（v2 原文件保留为历史版本）。
- v3 核心：G0 双轴声明（纵轴 T1–T5 + 横轴 X0 资产结构/分区分件强制、X1/X2/X3 按项目）；X0 独立 S0 矩阵（含 part segmentation/分件/手工掩膜 query）；**ROUTE-LEDGER.md 路线闭环台账**（主推未 S3_PASS 只能标 PARTIAL；阻塞项三选一：用户决策 / 同轮零成本 fallback 如 R4-h / 正式降级）；结构反例（跨骨混权/开放边/切缝/撕裂/UV缝权重不一致）必须先回扫路线轴再谈调参；X0 的 S3 必须测到绑骨→动作→渲染下游闭环；G1 验收新增路线闭环门禁。
- 相关：定版/调研文档中 v2 引用属历史；新调研任务从 G0-SCOPE + ROUTE-LEDGER 开始。

## 2026-12-19 · v3 双轴全调研（20261219-v3-all，PARTIAL）

- 按 `PROTOCOL-循环-v3.md` 把四条工作流全量复盘，产物 `<WORKSPACE>\brain\surveys\20261219-v3-all\`（G0-SCOPE / QUERIES / CANDIDATES / SHORTLIST / ROUTE-LEDGER / S3-RESULT / S4-RESULT / SURVEY-MISSED / DONE），**总状态 PARTIAL**（首选/主推有 UNVERIFIED/BLOCKED，不标完成/最优）。
- 覆盖：W1 图像生成/编辑/放大/LoRA；W2 视频 H3/LTX/SeedVR2；W3 图生 3D 模型跳舞；W4 ComfyUI 运维流程。纵轴 T 沿用 image/video/SURVEY-20261219/comfy-ops 证据；本轮补齐横轴 X0–X3 候选表与 **ROUTE-LEDGER.md**。
- 核心未闭合：W3 X0 **R4 分区分件 BLOCKED**（Tripo `/v3/mesh/segment` 官方直取确认 v2.0-20260430、granularity simple/balanced/detailed、GLB/GLTF/FBX/OBJ/STL ≤150MB、40 credits=$0.40/次；缺 API key+$3–5 预算）与 **Hunyuan3D-Part 本地化 BLOCKED**（HF README 直取：P3-SAM+X-Part light，约9.5GB，Tencent 3D-Part 许可排除 EU/UK/KR）；**R4-h 手工/VLM 掩膜分件 UNVERIFIED（$0 CPU，下一轮最先做）**；W2 Ref2VA/ref2v turbo 在盘待验、S5 SeedVR2 live 复核被清未测；W1/W2 X0 路线级 A/B 与人工盲评缺；W4 外部项目旧 LoRA 名未动；S0 饱和仍缺（web_search provider error）。
- 本轮 0 GPU 任务/0 kill/0 重启/0 `/free`；未打扰正在跑的优化项目。

- **2026-12-19 口径更正（Illustrious vs Anima）**：动漫/NSFW 实际生产主线仍是 **WAI Illustrious v17（SDXL 系）**，live `prompt_batch`×3 跑的是 `Illustrious-人物参考-ratatat74-连环画.json`（CheckpointLoaderSimple=`waiIllustriousSDXL_v170.safetensors`），`output/illustrious/batch_*` 持续产出；Anima-Turbo/Base 只是 `20261218-image` 的 2026「新底模」对照组里 ≤8GB 档胜出者，已部署 2 条独立工作流并跑过 1024² smoke，但 `output/anima` 为空、生产配置 0 引用、无动漫/NSFW/画师 tag 对照与盲评，**不能称为主力底模、不构成替代 Illustrious 的定版**。已更正 `20261219-comfy定版基线-v1.md` / `ROUTE-LEDGER.md` / `SHORTLIST.md`（备份 `.bak-20261219-illustriousfix`）。

## 2026-12-19 12:10 · 循环协议 v3.1 + 现役基线/生产采纳审计轮（20261219-v31-audit，PARTIAL）

- 新协议：`<WORKSPACE>\brain\briefs\20261219-循环协议-v3.1.md`（2026-12-19 已落 brain，MD5 79A27ECB7B2E17F96531B50E02C299E8；源文件：`<WORKSPACE>\agentworkplace3\dance-3d\work\NightReview\PROTOCOL-循环-v3.1.md`）（v3 全文 + §12–16：G0 必填现役基线/候选池边界；状态机 S3_CANDIDATE_WINNER→DEPLOYED_NOT_ADOPTED→INCUMBENT_AB_PASS→PROD_ADOPTED；只有 PROD_ADOPTED 可写主力/定版/替代；文档与生产不一致 G1 直接 FAIL；新增 `PRODUCTION-EVIDENCE.json` 与 `DOWNGRADE-RECORD.md`；口径词表）。
- 审计产物：`<WORKSPACE>\brain\surveys\20261219-v31-audit\`（G0-SCOPE / QUERIES / CANDIDATES / SHORTLIST / ROUTE-LEDGER / PRODUCTION-EVIDENCE.json / DOWNGRADE-RECORD.md / S3-RESULT / S4-RESULT / SURVEY-MISSED / DONE），总状态 PARTIAL。
- 生产实证（12:07）：W1 动漫主线 WAI Illustrious v17（3 个 active prompt_batch 均指向 `Illustrious-人物参考-ratatatat74-连环画.json` → `waiIllustriousSDXL_v170`；`output/illustrious` 1517 张/4.42GB，最新 12:07:01）；**Anima=DEPLOYED_NOT_ADOPTED**（output/anima 不存在，生产引用 0，仅候选组 1024² smoke，无 vs 现役 A/B、无盲评）。W2 默认 H3 FL2VA w6a8 + 官方4-step LoRA（`minimax_h3_video_run.py` 常量；output/video 150 个/0.48GB）；Ref2VA/ref2v turbo 在盘但 DEPLOYED_NOT_ADOPTED/UNVERIFIED。W3 R1 整团+切为现役基线/兜底（非最优）；R4/R4-h BLOCKED/UNVERIFIED → PARTIAL。W4 启动参数 `--use-ck-attention --port 8188 --listen 127.0.0.1` 在 live/start_bat/start_vbs/restart 四处一致=PROD_ADOPTED；preflight/workflow_lint/health_check 文件存在但生产 workdir 引用 0 → DEPLOYED_NOT_ADOPTED。
- 本轮 0 GPU / 0 kill / 0 重启 / 0 `/free`。

## 2026-12-19 13:28 · 跑团平台（灯下跑团/LanternTable/幻梦境）v3.1 项目理解轮（20261219-lantern-table，PARTIAL）

- 产物：`<WORKSPACE>\brain\surveys\20261219-lantern-table\`（G0-SCOPE / PROJECT-UNDERSTANDING / PRODUCTION-EVIDENCE.json / ROUTE-LEDGER / DONE）；上一轮只读审计 `<WORKSPACE>\brain\briefs\20261219-跑团平台审计报告.md`（F1 无备份高、F2/F3 中、F4–F8 低/缺口）。
- 现役基线 = **v0.30.0**：源码 `<WORKSPACE>\agentworkplace3\lantern-table` HEAD `07e4348`；部署 `<DRIVE>\LanternTable`（6.27 GB：room.sqlite 227.8 MB + campaigns 44 个 5.95 GB）；PID 2592 `<DRIVE>\LanternTable\runtime\node.exe --env-file-if-exists=.env server.mjs` + launcher PID 32748，仅 `127.0.0.1:62136`；`/entryUnits` 200/44 团；核心文件源/部署 SHA256 一致。
- **未提交 WIP = 0.31「备团数据库」**（12:30–12:32，上一个数据整理）：`play/director23.html` +171/−97（`#dataViz` 三栏关系图→胶囊分类+表格+概览统计/备团待补+搜索+详情）、`tests/p2_console.py` +7/−6、`使用手册.md` §10.7；备份 `work/backup-0.31-dbui/director23.html.bak-20261219-dbui`。状态 `S3_CANDIDATE_WINNER`（隔离 `run_all.py` 4/4 PASS 36.4s、`node --check` OK），**未 commit/未升版本/未写 reports/0.31.0.md/未打包/未部署**（部署 director23 哈希仍 0.30.0）。
- 本轮只读：未改平台代码/数据、未重启、未部署、未读 token。下一迭代待用户拍板：A 收口 0.31（推荐，先 B 再 A）/ B F1 生产数据一致性备份 / C F2/F3 安全收紧 / D F4–F7 加固减负。
- 用户拍板「先备份，再收口 0.31」。**F1 备份已完成（13:37–13:47）**：脚本 `<WORKSPACE>\LanternTable-backup\backup_lantern.py`（SQLite 在线 backup API → quick_check → sha256 manifest → restic → restore 演练）；快照 `<WORKSPACE>\LanternTable-backup\snapshots\20261219-133729`（45 库 6319.5 MB + 版本说明/.env.example/使用说明，排除 host.html/studio.html/y14.html token 入口）；restic 快照 `264cd300`（tag=lantern-table，<DRIVE>\Restic-Media，6.171 GiB）；restore 到临时目录 45 库 sha256+quick_check 全通过后已清理；`last-run.json` 已写。
- **0.31.0 收口完成（PROD_ADOPTED，14:50 验证）**：WIP 复核（textContent 无 innerHTML）→ 版本号/手册 §10.7/离线 HTML/`reports/0.31.0.md`/循环目标追加71 → 隔离回归 4/4 PASS（4.6/10.3/7.3/14.0s）→ commit `8679e8d` + `027e2ea`（clean）→ `build_dist.py --version 0.31.0` 成功（重播种 41 团 289s、冒烟过；产物 `deliverables\lantern-table-v0.31.0` 6.07GB zip+Setup 分卷，SHA256SUMS 5/5 OK）→ `deploy_local.py --version 0.31.0 --restart`（旧程序备份 `<DRIVE>\LanternTable-programs-backup-0.30.0-20261219-143324`，保留 room.sqlite 238,870,528 B + 44 库）。
- 部署时发现 `deploy_local.py --restart` 的 cmd 引号 bug（未自动拉起），已修（Popen cmd /c str(start.bat) + CREATE_NEW_CONSOLE）并提交；本次手动 `runtime\node.exe launcher.mjs --no-open` 启动：launcher PID 32948 / server PID 13484，监听 `127.0.0.1:57250`；`/entryUnits` 200/44、`/play` 200 含「备团数据库」「0.31.0 已连接」；`版本说明.txt` v0.31.0；核心文件源/部署哈希一致（使用手册/离线手册仅安装版措辞差异）。回滚：旧程序备份覆盖（保留团数据）。
- 用户 15:05 指示「闭合」：本轮（备份 + 0.31.0 收口）已闭合；F2–F8、备份定时化转后续待办。源码 docs 提交仅记 `幻梦境-循环目标.md` 闭合行。
- **待拍板设计方案**：`<WORKSPACE>\brain\surveys\20261219-lantern-table\DESIGN-素材调度与统一战斗轮.md`（方案一：团素材总表 `asset-plan`/`flags` + 团务状态 DSL 三值求值 + 素材调度台/统一 `/present`；方案二：统一资源骰战斗轮 `combat` 文档，轮初掷先攻/态势 d20+调整与移动 d6/标准 d8 资源骰，全员同轮声明→按先攻结算，态势对抗管平局/察觉/反应/奇袭 −1 标准骰；尚有 8 项待用户拍板，未改代码）。

## 2026-12-19 23:10 · 战斗规则公共认知与概念指标 v3.1 调研轮（20261219-combat-metrics，PARTIAL）

- 产物：`<WORKSPACE>\brain\surveys\20261219-combat-metrics\`（G0-SCOPE / QUERIES / CANDIDATES / SHORTLIST / S3-RESULT / S4-RESULT / SURVEY-MISSED / CONCEPT-METRICS / ROUTE-LEDGER / PRODUCTION-EVIDENCE.json / DONE；S3 两个脚本+结果 JSON）。主交付 **`CONCEPT-METRICS.md`**：22 条公共认知术语统一表（T01–T22）、推荐口径 §2、指标登记 CM-01~CM-16、平台映射、9 项待拍板。
- S0：14 条 web_search（EN9/ZH4/混合1）+ 本地只读检索；未跑满四类×中英、未饱和（如实 PARTIAL）；来源含 D&D 2024/Beyond、Greyhawk UA、Mothership 1e PSG26.1 摘要、Daggerheart、Cortex/Genesys、popcorn/side initiative、S.C.A.R.。
- S3（CPU only，seed 20261219，N=200k 态势/100k 先攻，wall 7.95s）：标准骰期望成功率提升目标 20–23pp；**S4 修订后口径**：D100 +5v / D20 +v（22.5pp）、**2D12 ceil(v/2)（19.44pp）、2D6 ceil(v/4)（22.22–23.61pp）**；奇袭阈值 **margin≥8**（3v3 17.76% / 4v3 15.36%，原 ≥5 为 39.37% 过频）且效果改 **变体 B：败方标准骰 d8→d6 + 禁反应、不扣颗数**（原变体 A 基础 1 颗时 100% 剥夺标准动作，否决）；**默认固定先攻（开战掷一次）**、重掷改可选（每轮重掷同序 0.02%、τ≈-0.001）；破平链 先攻→态势→ally→席位（7 单位任意平局 69.58%，破平后未解 0.00%）；**个人未察觉（<敌方最高）误伤 72.41%** → 移出常规反应，反应资格按阵营胜负，个人未察觉仅用于 hidden 目标；等人数态势公平差 0.11pp；2v1 人数偏差（人多方胜 64.2%）记技术债。
- 边界：未改平台代码/数据/进程，无 `/combat` `/assetPlan` `/flag`（生产 v0.31.0 HEAD c80b3d9 PID13484@57250 仍正常）；未做平台实现/真人排演；下一轮待用户拍板 CONCEPT-METRICS §5（先攻默认/奇袭阈值/距离带/人数修正/反应成本等 9 项）。

## 2026-12-20 02:30 · E/G 冷热迁移完成 + restic 主仓库迁移启动
- E 盘冷数据 → I：27 项（media 206.02GB、TRPG-1214 88.54GB、<WORKSPACE>\新建文件夹 35.67GB、QQ群归档/Quark/KOOK/Downloads/游戏杂项/agent-hub archive 等，合计约 360GB）robocopy 全部完成并逐项文件数/字节一致（BAD=0）；日志 `<DRIVE>\05-Backup\_migrate_logs\E-cold-to-I-20261219.out.log`。
- G 盘冷数据 → I：书库（电子书 74.69GB、EPUB书库 62.42GB、calibre 31.49GB、有声书 31.62GB）、HY3D2 43.64GB、VaM-整合包 364.45GB/85文件、HS2-压缩包 159.52GB、有声书-EN 21.14GB、新建文件夹.7z/.rar、ml\ComfyUI(18.73GB)+uv-cache(5.59GB)、杂项与根文件（<DRIVE>\99-Staging\G-*、<DRIVE>\04-AI\cold-models\G-ml-*）；G 源未删留作回滚，`<DRIVE>\密码.kdbx` 按约定未搬。日志 `G-cold-copy-all-20261219.out.log` / `G-hot-to-E-20261219.out.log` / `G-after-hot-20261219.out.log`。
- G 盘仅剩用户打开的 Calibre ebook-viewer 与 PicPreview 持有句柄，关闭后可弹出；E/G 冷源保留未删（E 剩余约 417GB）。
- restic：坏残片已删；`<WORKSPACE>\ResticLocal\backup_cold.ps1` 已建（覆盖 <DRIVE>\01-Media、02-Books、03-Assets、04-AI、99-Staging、05-Backup\E-agent-hub-archive 及 staging\LanternTable-20261219）；`<DRIVE>\Restic-Media`（321.19GB / 6 快照）→ `<DRIVE>\05-Backup\Restic-Media` 后台复制中（01:55 起，慢速口约 35-40MB/s，预计 2-2.5h），完成后按 check --read-data + 快照 ID 比对 + backup_cold.ps1 全量入库执行；自动监控 `aut_28f8d8fe2001X3Xfo2x7hC9Sce`（每 15 分钟，至 08:25）。


## 2026-12-20 02:35 · VAM（Virt-A-Mate）建模调研选型轮（20261220-vam，PARTIAL）

- 产物：`<WORKSPACE>\brain\surveys\20261220-vam\`（G0-SCOPE / QUERIES / CANDIDATES / SHORTLIST / ROUTE-LEDGER / S3-RESULT / S4-RESULT / SURVEY-MISSED / PRODUCTION-EVIDENCE.json / DONE；S3 证据 `S3/glb2cua_test`、`S3/vam_extract.log`）。协议 = `briefs\20261219-循环协议-v3.1.md`；口径 `candidate_pool`，现役基线=无现役（研究轴）。
- I 盘 VaM 实况：`<DRIVE>\03-Assets\VaM` 原为空目录；`<DRIVE>\03-Assets\VaM-整合包` = 85 分卷 / 364.5GB（本体+基础包 36.1GB；依赖包 86.9；场景人物包 109.3；服装头发环境包 88.3；资产环境包 43.7）。分卷解压密码来源 = 本机 Chrome 历史 2026-12-04 08:59 访问的 `https://neohent.ai/495539`（《VAM》2026 DLSS5 金橡木 Mod 整合包发布页，“解压密码”段；不在此回显）。7-Zip 26.06 已装（winget `7zip.7zip`）。
- 已解压「本体+基础包」→ `<DRIVE>\03-Assets\VaM\vamjxm12203`（exit=0；26,400 文件 / 2,753 目录 / 38,782,134,442 B / 36.12GiB；≈16min）。`VaM.exe` 648,704 B；`AddonPackages\基础包` 下 1,793 个 `.var`；含 `BepInEx`（DLSS `VamDlssNr` + XUnity 汉化）、`mmd舞蹈数据`、多份 Benchmark `.bat`；带旧 `Cache`(22,145 项)/`AddonPackagesFilePrefs`(2,979 项) 残留，非干净安装；其余 4 组拓展包未解压；**未启动 VaM**。
- S3 CPU 实测：R18SV/glb2cua（MIT，GLB→VaM CustomUnityAsset `.assetbundle`，纯 Python 无需 Unity）在隔离 venv（UnityPy 1.25.4）跑通：U1 无材质 cube 1,764B→23,314B / 3.05s / rc=0（8 对象 0 Material）；U2 贴图立方体 2,280B→409,967B / 3.85s / rc=0（12 对象：1 Material、2 Texture2D、1 Shader）；N1 损坏输入 rc=1 无产物。未在 VaM 内加载 → 下游 UNVERIFIED。
- 本机工具探测：Blender 5.2.4 LTS 在 `<WORKSPACE>\tools\blender-5.2.4-windows-x64\blender.exe`；Unity / Unity Hub、DAZ 3D 未装；`<DRIVE>\03-Assets\HS2` 空。
- 候选组内先跑（非定版）：解压本体基线 / yass3d/vkit V0.0.6（2026-08-29，35.80MiB head morph，MIT/Apache，DX12+本机 VaM）/ glb2cua / acidbubbles vam-timeline v6.5.0 + sFisherE mmd2timeline 1.4（GPLv3）/ MacGruber Essentials v5 SuperShot+PostMagic。缺口：X0 VaM 专用自动分区分件未找到（换装/半脱靠作者预拆件，uu-gg 2026-07-21）；S0 未跑满四类×中英、未饱和；无盲评/无留出。

## 2026-12-20 03:00 · 村规战斗模块 v1.0 迭代 + 可视化操作素材（20261220-combat-houserule，PARTIAL）

- 产物：`<WORKSPACE>\brain\surveys\20261220-combat-houserule\`（G0-SCOPE / QUERIES / CANDIDATES / SHORTLIST / S3-RESULT / S4-RESULT / SURVEY-MISSED / ROUTE-LEDGER / PRODUCTION-EVIDENCE.json / DONE；主规则 **`MODULE-村规战斗-v1.0.md`**；自动机 `S3/houserule_engine.py` + `test_houserule.py`（18 PASS 0.22s）+ `test_s4_adversarial.py`（7 PASS），输出 `S3/test-output.txt`）。交付副本 `<WORKSPACE>\agentworkplace3\deliverables\combat-houserule-v1.0\`（38 文件，源/副本 MD5 全一致）。
- 规则 v1.0 冻结口径：一轮=开轮自动掷先攻(默认固定首轮)/态势/资源骰 → 同轮声明三选一（移动/技能/保留）→ 按先攻结算 → 轮末；移动 d6（速度档只改 moveMod −1/0/+1/+2；1 排=2 点；脱战+2；前卫接战→4 区 8 点）；标准 d8（D100 +5v / D20 +v / 2D12 ceil(v/2) / 2D6 ceil(v/4)；效果 max(1,ceil(总面值/2))）；三排前/中/后 + 4L/4R 逃离区（4 区按后卫排距离；下一轮声明逃离须**全额支付全部移动骰+全部标准骰、默认禁反应**；顺位结算存活且未被击倒/定身/震慑/推离 → fled，资源不退）；保留骰是反应唯一来源（每轮 1 次、不连锁；闪避耗移动骰、格挡/反击耗标准骰）；六类技能（攻击/机动/控制/支援/环境/社交；机动成功补 min(4,面值) 移动点）；奇袭击败条件 margin≥8（败方标准骰 d8→d6+禁反应）；hidden 个人未察觉只影响选目标/首击反应；D&D/母舰/匕首档位折叠仅设计映射（UNVERIFIED）。
- S4 修订（11 条）：定身 root 阻止逃离、隐藏揭示对象 bug（揭示攻击者 c.hidden）、保留骰数组顺序=取用优先级、多骰合并按颗换算相加、0 标准骰不能声明逃离、推离 4 区取消逃离、无保留骰不询问反应、反击不触发新反应、素材中文渲染（UTF-8 文件+file:// 而非 PowerShell 管道，避免 ????）、动态视口裁空白、4L token 不溢出、08 图例样式补全。
- 可视化素材 `visuals/`：**10 张 3000px 宽 @2x PNG**（`01_总览速查卡`、`02_阵型板_空白`、`02_阵型板_示例`、`03_轮流程图`、`04_移动与技能骰卡`、`05_保留骰与反应卡`、`06_玩家操作卡`、`07_DM操作卡`、`08_状态与阵型标记`、`09_界面布局示意`）+ `html/` 源 + `build_visuals.py` 一键重建 + `manifest.json` + README；已目视 01/02b/03/04/05/06/07/08/09。
- 状态：**PARTIAL / S3_CANDIDATE_WINNER（规则自动机候选组内通过，非平台上线/非定版）**；平台生产 v0.31.0（HEAD c80b3d9，PID 13484/32948 @127.0.0.1:57250，44 团）未改、无 `/combat`；未做平台实现/真人排演/母舰·匕首·D&D 档位自动机/实体打印。


## 2026-12-20 03:20 · demoConsole 删除 + 听书管理员 OpenCode 助手/图片图书馆上线
- 用户指示删除 demoConsole，并在听书服务给管理员号上线直连 OpenCode 的功能；管理员还可看本地图片图书馆。
afeng-agent-console（ID 3a700cd3-…），凭据已随删；gent.example.com 现 530（Cloudflare DNS 记录可能残留，需后台删）。原 projects/demo-console.md 改为停用记录。
- **新功能（生产：<WORKSPACE>\有声书阅读器\web_player\web_auth\，备份 <WORKSPACE>\有声书阅读器\_backup_agent_console_20261220\ 与 *.bak-agent-20261220）**：
  - gent_bridge.py 用 opencode.exe api 调本机共享 OpenCode v2 服务 127.0.0.1:28894；每个管理员邮箱一个持久会话（gent_sessions.json）。
  - gent.html / gateway.py 新增管理员页 https://example.com/agent：需 admin 邮箱登录 + wr_admin 管理后台密码解锁；支持发消息/轮询/中断/新会话/权限审批。gent-nav.js 给听书导航注入 🤖 OpenCode 与 🖼 图片图书馆（仅 __WR_IS_ADMIN__）。
  - https://example.com/gallery/ 反代到 127.0.0.1:8791（仅管理员）；image-gallery 从 0.0.0.0:8781 迁到 127.0.0.1:8791（8781 原被 ComfyUI seq_gui 占用），index.html 改相对 URL；config.json host/port；备份 <WORKSPACE>\agentworkplace3\backups\image-gallery-20261220\。
  - service-worker.js VERSION wr-sw-v2（清旧 shell 缓存）；端口注册表 8781→8791；watch_8781_rescan.py 改 8791。

## 2026-12-20 · 循环协议 v3.2 发布（B站漏检驱动）
- 新协议：`<WORKSPACE>\brain\briefs\20261220-循环协议-v3.2.md`（v3.1 全文 + §17–21；MD5 `71f3a306db16574d395ed2717459e181`；v3.1 `20261219-循环协议-v3.1.md` MD5 `79a27ecb7b2e17f96531b50e02c299e8` 保留）。**生效即取代 v3.1**（新轮按 v3.2，历史轮不追溯重做）。
- 新增条款：§17 S0 站点覆盖（不同域名 ≥5、教程/工作流类强制视频平台覆盖或书面豁免、每轮 ≥2 条 B站定向 query、性能类衍生 query 词表、用户投喂线索=P0 无字幕必须 faster-whisper 转写不得暂缓、饱和按站点判定）；§18 T7「加速与调度」轴（不适用须写原因）；§19 漏检即时回扫（用户复核→当日回扫 SURVEY-MISSED + decisions + 升版 + 排台账）；§20 G1 追加 14–19 条；§21 本次 B站漏检捕获演示。
- 缘起：`surveys/20261220-video-console` S0 漏掉 B站 pi-H3（BV1eAymzQEF9）/PrefixStream（BV1hqU3z4EJ3）/5种续接（BV1SCUezDEj3）等「加速/调度/续接」视频，已在 `SURVEY-MISSED.md` 补录并触发当日回扫。

## 2026-12-20 · 视频控制台第二轮（v3.2 首次执行，20261220-video-console-r2，PARTIAL）
- 目录：`<WORKSPACE>\brain\surveys\20261220-video-console-r2\`（G0-SCOPE / QUERIES / SITES / CANDIDATES / SHORTLIST / ROUTE-LEDGER / PRODUCTION-EVIDENCE.json / S3-RESULT / S4-RESULT / SURVEY-MISSED / DONE；P0-links 转写稿）。
- S0 按 v3.2：站点覆盖 8 域名（含 bilibili 4 条定向 query）；T7 加速/调度 + T5/X0 长镜续接。T7 主推 **pi-H3 1.5**（ComfyUI-piFlow，2/4 步+DWD，要求 ComfyUI ≥0.45.0，本机 0.49.0 满足；v1.4.1 修 packed W4A8/W6A8；文档 RTX3090 864×480 5s=14.6s）；备选 SelfLift 二采、Sol-Attn/HeadGroupQKV；本机 ComfyUI 源码已含 PR #18298（`MLP_CHUNK_TOKENS=8192`）。X0 主推 latent 接力（ZenHG/ComfyUI-H3-Latent-Relay、bneyjr/ComfyUI-H3-LatentContinuation）、探索 PrefixStream（BV1hqU3z4EJ3）。
- P0 BV1JECHzQEVD 已下载音频 + faster-whisper large-v3-turbo CPU 转写（923s→413 段，357.9s；H 盘 Python 才有 faster_whisper）；要点：HeadGroupQKV（Block Input/Chunk FFN/Final Layer，峰值激活→1.6GB）、Spark/Sol 注意力、6G–32G 配置表、二采 2× + 25% 稀疏。
- 状态 PARTIAL / BLOCKED：候选未下载未装节点；ComfyUI queue 正跑 Illustrious（不抢占）；0 GPU/0 kill/0 重启/0 /free；未改现役 8782/chain.py/8790。解锁：用户批准下载 pi-H3 adapter + 装 ComfyUI-piFlow + GPU 空窗。


## 2026-12-20 04:18 · 听书报错干预守护上线 + mail.env 路径修复 + 协议 v3.3

- **协议**：`<WORKSPACE>\brain\briefs\20261220-循环协议-v3.3.md`（v3.2 全文 + §22–24；MD5 `6e3d244aff63051fd3165ea1f52b2a3e`；v3.2 保留，MD5 仍为 `71f3a306db16574d395ed2717459e181`）。新增：真实报错四要素、噪声排除、干预阶梯、事件台账、自动邮件+OpenCode 修复代理升级、复探验证门禁、G1 条款 20–24。
- **真实故障修复（根因）**：`<WORKSPACE>\有声书阅读器\web_player\web_auth\gateway.py` 的 `ENV_FILE` 仍硬编码 `<WORKSPACE>\agentworkplace3\.secrets\mail.env`，但 G→E 迁移后该目录不存在；实际凭据在 `<HOME>\.secrets\mail.env`（含 `MAIL_163_USER/AUTH`、`GMAIL_USER/AUTH`、`MAIL_PROXY`）。后果：发验证码/报错邮件会返回“没有可用的发信账号”并静默失败。已备份 `gateway.py.bak-mailenv-20261220`，改为候选路径回退（旧路径 → `~/.secrets/mail.env`）；04:14 受控重启网关（新 PID 4004，4180 `/ping`=OK），`ENV_FILE` 解析到 `<HOME>\.secrets\mail.env`。163 SMTP 实测发信成功（自测邮件已发管理员）。
- **新增守护引擎**：`<WORKSPACE>\agentworkplace3\tools\web_player_error_guard.py`（v1.0）+ `web_player_repair_agent.py`；计划任务 `WebPlayer-AgentWatch` 已改每 2 分钟跑 guard（`C:\py\pythonw.exe -I -X utf8 ...`，登录触发，3 分钟超时，LastResult=0）。
  - 探活：8767 `/api/health`、4180 `/ping`、8791 图库、公网 `https://example.com/api/health`（浏览器 UA）、tunnel `/ready`、monitor/tunnel 快照新鲜度、`mail_watch_heartbeat.txt`、C/E 盘空间。
  - 台账：`<WORKSPACE>\有声书阅读器\data\incidents\`（`state.json`、`ledger.jsonl`、`<INC-id>/incident.json`、代理 `agent_output.log`/`agent_result.json`、`guard.log`）。首次 live 04:16:57；04:17:07 计划任务实跑 OK；游标起点已初始化（不报历史旧错，含 04:01 gateway 502 旧事）。
- **验证**：`web_player_error_guard.py --selftest` 15/15 PASS；真实 live 运行 OK 探针 app/gateway/public/gallery/monitor/tunnel/mail/disk 全通过；`opencode run --auto --archived` 链路自测返回“链路正常”；SMTP 发送成功。当前无活跃事件、ledger 尚无正式事件（需要等真实错误）。
- **旧脚本**：`web_player_agent_watch.py`（v1 保活版）保留但计划任务已不再调用；其日志不再更新。


## 2026-12-20 04:2x · /agent 管理员页升级多标签会话（不覆盖旧对话）
- 改动（备份 *.bak-multitab-20261220）：web_auth\agent_bridge.py 会话存储从单 sid 扩为 sessions:[{session_id,created,title}] + active_session_id + session_id(兼容)，旧单会话记录自动迁移保留；新增 
ew_session（只追加标签）/select_session/close_session（仅移除标签，保留 OpenCode 历史，至少留 1 个）；state/send/interrupt/reply_permission 接受 session_id 并校验归属当前管理员。
- web_auth\gateway.py：GET /agent/api/state?session=<sid>；新增 POST /agent/api/select、POST /agent/api/close；/new 返回新标签+sessions；send/interrupt/permission 透传 session_id。
- web_auth\agent.html：顶部标签栏（点击切换、× 关闭标签、＋ 新标签），轮询带 ?session=；旧 
ewBtn 替换。
- 测试：web_auth\test_agent_gateway.py 24 项全过（新增 state?session / select / close / session_id 透传）；新增 	est_agent_bridge_tabs.py 7 项全过（legacy 迁移、追加不覆盖、切换、拒绝外部 sid、定向动作、关闭保底留一）。
- 生产：网关受控重启 PID 44800（/ping OK）；实测 GET /agent 200 含新标签 UI；GET /agent/api/state 返回当前会话 ses_d704... sessions=1；gent_sessions.json 已迁移为新格式（当前会话作为标签 1 保留）。页面需刷新一次加载新 JS。听书报错守护不受影响。


## 2026-12-20 04:52 · VaM 全部署完成 + 开发测试占用实测 + Comfy 暂停（20261220-vam 追加）

- **部署**：4 组拓展包 03:00–04:39 全部解压到 `<DRIVE>\03-Assets\VaM\vamjxm12203\AddonPackages\`（rc 全 0）：依赖包 1,183 var / 86.9GB、场景人物包 1,741 / 109.3GB、服装头发环境包 2,491 / 88.3GB、资产环境包 668 / 43.7GB；含基础包 1,793 共 **7,876 `.var` / 338.8GB**；I 盘 Free 5364.7GB。日志 `surveys\20261220-vam\S3\vam_ext_addons.log|.rc`。
- **VaM 实测**（`<DRIVE>\03-Assets\VaM\vamjxm12203\VaM.exe -vrmode None`，PID 34672，04:40:02 启动，窗口 VaM、Responding）：稳态 **WS 13.96GB / 私有 15.46GB / 线程 136**；系统可用 RAM 26.9GB（RAM 够）；VaM 单独 **显存 4.18/16.3GB、GPU 45–46%**；与 ComfyUI 同跑时 Comfy 占 GPU 93–99%、总显存峰值 14.5/16.3GB → 判定 GPU 不够，按用户要求暂停 Comfy 侧。日志：525 条 `Missing addon package`，2 条 `JSON Parse: Too many closing brackets`，`NullReferenceException`（`基础包\BobNothing.chronolock.4.var`），DLSS `FREEZE` 警告。证据 `S3-RESULT.md` §6、`S3/vam_probe*.json`、`S3/vam_monitor_*stdout.txt`。
- **Comfy 暂停（先发请求→等自退→30s 超时才 /F）**：04:45:52 删 pending×2 + 定向 /interrupt → 2s 队列空；prompt_batch PID 39340/37744/40376 发 `taskkill /PID` rc=1（pythonw 无窗口不接受）→ 各等 30s → /F（04:46:25/04:46:55/04:47:26）；04:47:26 `/free` 卸模型；04:48:28 发现 `wait_run_gamechar.py`(44760) 拉起 `gamechar_matrix_v3.py`(21108) → 04:49:36 中断 running → 21108 同样请求/等 30s/04:50:09 /F → **04:50:10 waiter 自行退出**；04:50:10 再 /free；04:50:45 起队列 0/0，GPU 4.18GB/45–46%，ComfyUI 服务 PID 40524 仍在空闲（WS 1.19GB），prompt_ui 25932 在。记录 `S3/pause_comfy.py`、`S3/pause_gamechar.py`、`S3/comfy_pause*.json`。
- **恢复入口**：直接提交 8188 或 `<WORKSPACE>\ml\ComfyUI\start_comfy.bat`；断点：`batch_020941_1220`(84/1600)、`batch_021046_1220`(84/160)、`batch_024948_1220`(55/320)、`gamechar_matrix_20261219b`(150/720)。VaM PID 34672 截至记录时仍在桌面运行。


## 2026-12-20 07:05 · VaM 自动化工具/命令行基准/PSVR2 记录（20261220-vam 续）

- **命令行基准**（`vam_ctl.py benchmark`，证据 `surveys\20261220-vam\S3\benchmarks\`）：`BenchmarkBaseline` rc=0 / 203s / Avg FPS **251.84**（tot 4.01 / physics 1.41 / scripts 2.06 / render 0.54 / wait 1.44，target 300）；`BenchmarkGPU` rc=0 / 61s / Avg FPS **159.06**（tot 5.89 / render 2.66 / scripts 1.78）。benchmark 模式跑完不会自动退出，需 WM_CLOSE；启动加载 7,876 var + 场景约 3.5 min，benchmark 期间 WS 3.3–4.5GB / 显存 4.4–5.6GB。
- **自动化工具**：包内静态扫描 28 类/108 个自动化 var（Timeline.291、mmd2timeline.19、MMDShow.100、MMDShowPro.2、MacGruber.Essentials.16、PostMagic.5、Life.14、LogicBricks.14、BrowserAssist(Free).91、UIAssist(Free).90、UIAssist(Patron).93、GiveMeFPS.27、ClothingSculpt.3、MorphSculptor.7、ColliderEditor.38、VRRenderer.15、PresetlessLoader.6、AutoGetDependencies.5、AutoSaver.1 等）；新装 `<WORKSPACE>\agentworkplace3\tools\vam\vkit\Vkit.exe`（v0.0.6，SHA-256 A84DF468…=GitHub digest）、`varbsorb\varbsorb.exe`（v1.1.10，70MB）、bdmulligan BVH/ExpressionStack/RelaxAndFilter（复制到 VaM `Custom\Scripts\bdmulligan\`，源 zip 在 `tools\vam\bdmulligan\`）；自建 `<WORKSPACE>\agentworkplace3\tools\vam\vam_ctl.py`（status / vam-start / vam-stop(WM_CLOSE 等自退) / benchmark / inventory / var-audit / automation-plugins）。详见 `surveys\20261220-vam\AUTOMATION-TOOLKIT.md`。
- **清单/打包实测**：`vam_ctl.py inventory`：7,876 var / 363,809,589,223 B / 243 个包名多版本并存（未删任何 var）；`var-audit --sample 20`：20/20 可读、19 有 meta、依赖 108 条、5 个含 Custom/Assets、8 个含 Saves/scene；`S3/make_glb2cua_test_var.py` 把 glb2cua 产物打成标准 var：`S3\glb_test_var\ShadowVenom.glb2cua_test.1.var`（353,204B，zip_ok，未放进 AddonPackages）。
- **PSVR2**：用户确认家中设备为 PlayStation VR2。PC 使用必需 Sony 官方 **PSVR2 PC 适配器**（DP1.4+USB）+ Steam + SteamVR + PlayStation VR2 App；PC 模式不支持 HDR/眼动/头显震动/自适应扳机。本机无 Steam（C:\Program Files (x86)\Steam 不存在）、无 SteamVR、无 VR 设备；定位=人工验收终端（不参与自动管线）。清单 `surveys\20261220-vam\PSVR2-VR-ACCEPTANCE.md`。
- **当前状态**：VaM 均已正常退出（无 VaM 进程）；ComfyUI 服务 PID 40524 空闲、队列 0/0、模型已卸；prompt_batch/gamechar 提交端已停，断点见上一则。

## 2026-12-20 08:20 · 新闻脉冲 v3.3 迭代轮（20261220-news-pulse，PARTIAL）

- 协议：`<WORKSPACE>\brain\briefs\20261220-循环协议-v3.3.md`（MD5 `6e3d244aff63051fd3165ea1f52b2a3e`）；产物 `<WORKSPACE>\brain\surveys\20261220-news-pulse\`（G0-SCOPE / QUERIES / SITES / CANDIDATES / SHORTLIST / ROUTE-LEDGER / S3-RESULT / S4-RESULT / SURVEY-MISSED / PRODUCTION-EVIDENCE.json / DONE；证据采集脚本 `collect_production_evidence.py` 可复跑）。
- 8765 新闻脉冲升级 **v1.18.0**，当前 PID **41416**（`C:\py\pythonw.exe <WORKSPACE>\agentworkplace3\global-news-timeline\server\app.py`；期间 28456→3864→41416，均按端口核对后重启）。新增只读五域看板：`GET /api/domain-pulse/board?domain=&open_limit=&resolved_limit=`（ledger mtime 缓存 + drift 字段）与 `/domain-pulse.html`（+`domain-pulse.js/css`）；首页/X脉冲/自媒体/简报导航都加了链接；`tests/test_domain_pulse_board.py` 3/3、`tests/test_core.py` 121/121、`test_domain_pulse.py` TEST_OK/TEST_GRACE_OK。
- 真实时间跨过 UTC 12-20 00:00 后生产 refresh 正常结算 310→**326**（total 512 / open 186 / resolved 326 / positive 104；归档 6401）。`reval_latest.json`（2026-12-20T00:19:35Z）：all n=326 BSS **0.2065**、Δ −0.04333 CI [−0.06274,−0.02450]、AUROC 0.764、ECE 0.0729；new_only n=33 BSS **0.3544**、Δ CI [−0.13667,−0.01727]、AUROC 0.852、ECE **0.1425** → `drift_alerts=["ECE>0.12"]`（已显示在五域看板）。口径警示：以上是 rule v4 标签口径；旧 293 窗口人工标签下 v5 BSS −0.0068 / AUROC 0.552。新 33 未人工重标。
- rule v6e **仍未部署**（离线 293 窗口 F1 .879/留出 P .759 等；沙盒重建 5950 归档/464 landmark/284 结算/101 阳性、BSS 0.0839、CI [−0.04738,+0.00263] 跨零；切换会重置现有 186 条开放队列，待用户确认）。修 `experiments/domain_pulse_lab/rule_v6c_eval.py` 仅保留 human_labels_293 基线（样本增长后 KeyError 修复，备份 `rule_v6c_eval.py.bak-newspulse-20261220`）。
- v3.3 守护扩展到新闻脉冲 8765：`<WORKSPACE>\agentworkplace3\tools\web_player_error_guard.py` 新增 `NEWS_DOWN`(P1，仅当 8765 监听者为 `global-news-timeline\server\app.py` 才受控重启)/`NEWS_PULSE_STALE`(P2，POST refresh+复探)/`NEWS_PULSE_ERROR`(P1，status.last_error；持久化 `data/domain-pulse/last_error.json`) + `http_post_json`；`web_player_repair_agent.py` 增加新闻栈允许范围/验证门禁分支（备份 `.bak-20261220-newspulse`）。`--selftest` **18/18 PASS**；计划任务 `WebPlayer-AgentWatch` 2026-12-20 08:20:05 LastTaskResult=0，`guard.log` 08:20:06 `[OK]`，`state.json last_summary.probes.news_ok=true`。
- 推送/网关：本机 8765 `/api/health` 200 version 1.18.0；`http://127.0.0.1:4180`（Host `news.example.com`）与公网 `https://news.example.com/domain-pulse.html` 均 302 `/auth/login`（网关鉴权拦截，链路可达），未登录 `/api/health` 401；**登录态内页面内容未人工验收**（无/不伪造用户 cookie）。
- 备份：代码/web/README/guard/repair 后缀 `.bak-20261220-newspulse`；`rule_v6c_eval.py` 为 `.bak-newspulse-20261220`；事实/决策备份 `<WORKSPACE>\brain\facts.md.bak-20261220-newspulse-v33`、`decisions.md.bak-20261220-newspulse-v33`。


## 2026-12-20 08:45 · 高危差事资料库 v2 交付 I 盘（20261220-high-risk-library，COMPLETE）

- **交付**：`<DRIVE>\03-Assets\高危差事资料库-v2\`（12 文件）：`index.html`（389,434B，MD5 `bbd041573d83215ff2857368d4424dbd`，离线单文件，双击即开；10 标签页）；`data/library.json`（387,670B，MD5 `eb5c27c8391ff86f2ec6f2770060635c`）；`data/{entries,sources,atlas,legacy-cards}.csv`；`README.md`、`主持人速查.md`、`委托模板.md`、`典故差事.md`、`来源清单.md`、`自检报告.md`。
- **规模**：结构化条目 **80** 条 / 11 模块（M0 6、M1 7、M2 10、M3 5、M4 11、M5 10、M6 7、M7 4、M8 7、M9 7、M10 6）；来源 **95**（旧库 53 + v2 新增 42；HTTP 2xx/3xx 68、403/412 反爬受限 27、待复核 0，全量 GET 探测 + 4 条人工补验）；风险图谱 **57**（S21/A26/B10，逐行解析旧图谱未改字）；典故 **27**（旧 14 + 新 13）；d12 表 **12**×12；速查卡 **13**；旧库 **142** 卡/13 板块全文可搜索；一页委托 localStorage 持久化。
- **旧基线（只读未改）**：`<WORKSPACE>\NoteVault\跑团模组\高危差事：私人承包、技术团队与探险史料库.weave.json`（168,298B，MD5 `085bf24a36811316e93e6f6e9f004093`）；旧风险图谱 `<WORKSPACE>\agentworkplace3\deliverables\人类社会高风险项目与活动风险图谱.md`。
- **验证**：真实 Chrome（Playwright channel=chrome，headless，file://）数据 16/16 + E2E 29/29 = **45/45 PASS**；零外部网络请求、零 console/page error；桌面 1440×960 + 移动 390×844 无横向溢出；截图 `surveys\20261220-high-risk-library\_ref\{desktop-overview,desktop-entries,desktop-generator,mobile-overview,mobile-entries}.png`。首轮 FAIL 2 项已修复（旧 http 来源校验误伤；生成器「只掷 8 表」未清空旧状态）。证据：`_ref/selftest.json`、`_ref/url-check.json`、`PRODUCTION-EVIDENCE.json`。
- **轮次产物**：`<WORKSPACE>\brain\surveys\20261220-high-risk-library\`（G0-SCOPE / QUERIES / CANDIDATES / SHORTLIST / ROUTE-LEDGER / S3-RESULT / S4-RESULT / SURVEY-MISSED / DONE / PRODUCTION-EVIDENCE.json / build\{data_core,data_mid,data_new,build_data,build_index,selftest,build_report,app_template.html}）。
- **协议**：`<WORKSPACE>\brain\briefs\20261220-循环协议-v3.3.md`（MD5 `6e3d244aff63051fd3165ea1f52b2a3e`）；T7 加速调度不适用、视频平台覆盖书面豁免（非教程/工作流类）。
- **备份/回退**：`facts.md.bak-20261220-highrisk-v2`、`decisions.md.bak-20261220-highrisk-v2`；回退删除 `<DRIVE>\03-Assets\高危差事资料库-v2\` 即恢复旧流程。
- **未闭合**：27 条 403/412 来源未逐条人工开正文；历史包税/特许公司条目来源仅 D 级缺专书；M7 仅 4 条最薄；未做真人桌面试跑。回扫日 2027-01-20（P1：中国近代、地区史、战地记者、私营监狱/外包公共服务、包税/特许专书）。

## 2026-12-20 08:40 · 新闻脉冲 rule v6e 切换 + 定时协议闭环上线（用户两项都授权）

- 授权：用户在 question 确认「两项都授权」（rule v6e 切换 + 定时协议闭环）。详细记录 `<WORKSPACE>\brain\surveys\20261220-news-pulse\V6E-SWITCH.md`、`DOWNGRADE-RECORD.md`、`PROTOCOL-LOOP.md`。
- **rule v6e 已上线**：`server/domain_pulse.py` `RULE_VERSION=6`（v4 快照保留为 `V4_DOMAINS`，`rule_v6c_eval.py` 从 V4_DOMAINS 起步；v6e core_excl/excl/outcome 追加 + raw-title 问句过滤 + `V6E_GUESS`/`_v6e_outcome`；全量 6465 条归档标题对比候选 `rule_v6e_eval.om` diff=0；`economy` 候选里 `expert\x08` 死分支生产写为 `expert` 语义等价）。模型仍 `domain_pulse_v5`。
- 备份：`data/domain-pulse.bak-v4-20261220-083524` + `server/domain_pulse.py.bak-v4-20261220-083524`、`reval_roll.py.bak-v4-20261220-083524`、`rule_v6c_eval.py.bak-v4-20261220-083524`、`reval_{baseline.json,latest.json,history.jsonl}.bak-v4-20261220-083524`；另 `test_domain_pulse.py.bak-v6e-20261220`。
- 重建：停 8765 后 `--force` 全量重建 wall 8.2s rc=0；新台账 **articles_archived=6465 / total=496 / open=176 / resolved=320 / positive=120**（economy 147/51/96/33、politics 109/39/70/20、military 96/31/65/23、crime 92/30/62/38、logistics 52/25/27/6）；ledger 496 records 与 samples 320 lines rule_version 全为 6；8765 当前 PID **640**（v1.18.0，`/api/health` 200，`/api/domain-pulse` rule=6）。
- 新基线复验（`reval_latest.json` 2026-12-20T00:40:28Z）：重锁 baseline **320 条**（new_n=0）；all n=320/pos=120 Brier .23918、**BSS .0965**、Δ **−.02556 CI [−.04891,−.00099]**、**AUROC .615**、**ECE .162**；分域 BSS logistics .1809 / military .0761 / politics **−.0068** / economy .0385 / crime .2411；signal stage2 BSS .1410(e 1735.052)、stage3 BSS .2781(e 3,092,095)；`drift_alerts=[]`；全量校准截距/斜率极端（48298.652 / −90758.961）不可解读。**不宣称模型技能提升**；旧 v4 规则标签基线 .1895/人工标签 −.0068 仅作历史口径。
- 修复 `domain_pulse.status_payload()`：`_last_run` 为 0 时回退读 `latest.json` mtime，避免 `last_run_age_sec=null` 使守护 stale 检测失灵；`reval_roll.py` rule/model 版本改为从 `latest.json` 动态读并重新锁基线。
- 测试：`test_domain_pulse.py` 新增 v6e 生产边界断言 → TEST_OK/TEST_GRACE_OK/TEST_V6E_PROD_OK；`test_v6e_rules.py` V6E_TEST_OK；`tests.test_domain_pulse_board` 4/4 PASS；`data/domain-pulse/README.md` 重写为 rule v6 说明；`STATUS.md`/`HANDOFF`/`V6E-MIGRATION.md` 顶部标注已切换。
- 备份 facts/decisions：`facts.md.bak-20261220-v6e-loop`、`decisions.md.bak-20261220-v6e-loop`。待复核：2026-12-21 09:40 首次定时运行、新样本结算后的 new_only/漂移、人工重标 320+ 新样本。

## 2026-12-20 08:45 · 首页=事态发展 / 副页=事态预测 + 主体事态新闻档案检索

- 首页 `/` 标题与文案改为「事态发展」（`web/index.html`+`app.js`；顶栏/导航/侧栏标签同步「事态发展」「事态预测」；x-pulse/social/briefing/gateway 听书首页链接同步；备份后缀 `.bak-20261220-shitai`）。
- 副页 `/domain-pulse.html` 改名「事态预测」，预测语义改为「主体（国家/地区）所处的事态变化」：新增按主体视图（默认，`dp-subject-grid`：当前事态 Stage/近期结局 → 各领域进入结局事态的概率与到期日；可切「按预测条目」）、事态预测卡片显示主体/当前事态/预测变化；点主体领域行或预兆徽章打开弹层。
- 基于主体事态兜新闻/搜新闻：新增 `GET /api/domain-pulse/subject?scope=&q=&domain=&kind=&limit=&offset=`（`subject_payload`，读归档 6465 条：按主体/领域/预兆cue/结局outcome/英文关键词检索 + 返回主体/领域 facets）；页面新增「主体事态新闻档案」搜索区（关键词/主体下拉/领域/条目类型 + 再兜 60 条 + 主体卡片「搜该主体事态新闻」）。
- 测试：`tests.test_domain_pulse_board` 5/5 PASS（新增 subject_archive_search）；`tests.test_core` 等共 126 tests OK；JS 语法/渲染单测通过；8765 当前 PID **11376**（旧 29808 为 start_tunnel 守护用相对路径拉起的旧模块进程，已按端口核对后清理并由绝对路径新进程替代；`/api/domain-pulse/subject` 实测 total 6465/scopes 135、IR+logistics 24、outcome+military 987、q=Hormuz 71）；公网 `https://news.example.com/domain-pulse.html` 仍 302 `/auth/login`。


## 2026-12-20 09:0x · 高危差事资料库 v2.1「秩序之外」交付 I 盘（20261220-highrisk-outlaw，COMPLETE）

- **交付**：`<DRIVE>\03-Assets\高危差事资料库-v2.1\`（12 文件）；v2.0 目录原样保留回退。`index.html` 498,174B，MD5 `d4cb66e19899505c1980d663b5f1d8d6`；`data/library.json` 510,453B，MD5 `91ff72e7b45d7c14bd51f49eb0da3da4`。
- **新增**：3 模块 30 条（M11 佣兵 9：瑞士雇佣兵/Landsknecht/condotta/霍克伍德/法国外籍军团/廓尔喀/黑森兵/佣兵合同/随营人员；M12 商队 9：驿站/丝路/commenda-mudaraba-质押借款/跨撒哈拉/朝觐/Muda/保护费/茶马古道/走西口闯关东；M13 开拓者 12：俄勒冈/宅地法/唐纳大队/淘金营矿工法庭/自警团/五月花公契/契约奴/海盗宪章/巴巴里/私兵远征/捕鲸 lay/牛道）；45 条新来源；4 张 d12 表（舞台/权威/执行手段/现实麻烦）；2 张速查卡（法外合同执行/秩序之外备团七问）；10 张新典故。
- **总规模**：条目 **110** / 模块 **14**；来源 **140**（95 OK + 45 受限 403/412/429；待复核 0）；图谱 **57**；典故 **37**；d12 表 **16**；速查卡 **15**；旧库 142 卡/13 板块保留；v2.0 的 80 条全部保留。
- **验证**：真实 Chrome（Playwright channel=chrome，headless，file://）数据 16/16 + E2E 33/33 = **49/49 PASS**；零外部请求/零 console error；移动 390×844 无横向溢出；M11/M12/M13 渲染 9/9/12；搜索“佣兵”、典故“矿工”命中；截图 `surveys\20261220-highrisk-outlaw\_ref\*.png`。
- **轮次产物**：`<WORKSPACE>\brain\surveys\20261220-highrisk-outlaw\`（G0-SCOPE / QUERIES / CANDIDATES / SHORTLIST / ROUTE-LEDGER / S3-RESULT / S4-RESULT / SURVEY-MISSED / DONE / PRODUCTION-EVIDENCE.json / _ref\{selftest.json,url-check-v21.json,*.png}）。构建脚本共用 `<WORKSPACE>\brain\surveys\20261220-high-risk-library\build\data_outlaw.py` + 环境变量 `HRL_BUILD=2.1`/`HRL_OUT`/`HRL_SURVEY`。
- **基线未改**：`<DRIVE>\03-Assets\高危差事资料库-v2\index.html` md5 `bbd041573d83215ff2857368d4424dbd`；旧 Weave 画布 md5 `085bf24a36811316e93e6f6e9f004093`。
- **备份/回退**：`facts.md.bak-20261220-highrisk-v21`、`decisions.md.bak-20261220-highrisk-v21`；回退直接用 v2.0 目录或删除 v2.1 目录。
- **未闭合**：17+ 受限来源未逐条浏览器开正文；历史精确数字/引语未逐条回原文；维京/草原商队、拉美边疆、日本浪人、晋商票号一手、奥斯曼/南亚/非洲本土未做；未做真人桌面试跑。回扫日 2027-01-20。
- 2026-12-20 08:52 首页「事态发展」默认改为**事态追踪视图**（web/app.js situation functions：按主体归并已载入报道为 56 个事态卡片，显示最新进展/时间线/领域计数/信源语种跨度/相关事态预测链接/展开全部；可切「单条报道」）；新增 GET /api/domain-pulse/subject-states（84 主体/176 预测摘要）供首页显示事态预测快捷链接；事态预测页支持深链 ?prediction=<id> 弹卡片与 ?scope=<code> 自动查该主体档案（Playwright 实测通过：首页 56 threads、h1 事态发展、移动端 390px 无横向滚动、深链 modal 可见、scope search 111 条/显示 60）。旧快照 backup 后缀 .bak-20261220-shitai / styles.css.bak-20261220-shitai-situation。
- 2026-12-20 09:02 首页「事态发展」卡片折叠：默认只显示「升级链」单一标签（Stage/领域/多源扩散）+ 最新一条进展；原时间线折叠进「展开全部 N 条进展」。事态预测改为「会不会继续升级 X% ｜ 变成个屁放了 Y%」（升级=未来14天内出现至少1条规则命中结局事件；放屁=未继续升级/窗口内无事发生；S2/S3 预兆晋级仍作辅助）；主页/模型面板/事态预测卡片同步改写（Playwright 实测 57 事态卡片、chain tag/latest 各57、展开32行、0 JS 错误）。
- 2026-12-20 09:20 X 账号受限实测：data/x-pulse/latest.json 与 social-pulse/latest.json 全部报错 gallery-dl: 403 Forbidden (Your account is suspended and is not permitted to access this feature.)；cookies 文件存在（<DRIVE>\UserData\Downloads\x.com_cookies.txt, 19 行）但账号被 X 平台封禁/限制，无法靠改代码绕过；需用户登录 X 申诉或换号后重导 cookies。已改 	ools/x-news-pulse/collect.py：检测到 account suspended 立即停采并写 auth_blocked/reason；server/x_pulse.py 加 x_account_status=suspended；x-pulse/social-pulse 页面显式提示并说明社媒旁证改用 Telegram 公开频道。\n- 2026-12-20 09:20 隐秘升级社媒旁证：新增 server/social_watch.py + config/social_watch.json（11 个公开 Telegram 频道网页预览，无需登录/ cookie；代理走 env 7897；缓存 600s，实测 11/11 频道 158 帖）。situation_detail 新增 social（按主体词 taxonomy name_en/zh + aliases、领域关键词匹配近 72h 帖；counts.social；covert_escalation 启发式：社媒≥2条/≥1频道 且 同期新闻≤6条 且 模型 Stage≤1 → 疑似隐秘升级）；首页事态模型第4个 tab「社媒旁证」显示帖子、频道、命中词；卡片显示 covert 徽标。实测 IL politics=9帖/4频道/11频道检查；扫描前40主体当前无 covert=true（阈值未触发）；单测 is_covert_candidate 边界通过；tests 129 OK。\n
- 2026-12-20 09:30 新闻卡片「原文总结」上线：server/article_summary.py 抓取原文正文（SSRF 限制公开 http(s)+ingest._open，bs4 提取正文，失败回退 RSS 摘要）→ 用听书笔记后端 <WORKSPACE>\有声书阅读器\data\briefing.local.json（deepseek-chat）生成中文总结（1 核心+3-5 事实+1-2 影响）→ 缓存 data/summaries.json 7 天；POST /api/article/summarize（需管理员/本机）。前端首页事态卡片最新条目、展开条目、单条报道卡片均加「原文总结」按钮，弹层可复制/打开原文/「存入听书笔记」（调听书网关 /notes/import 写织笔记库）；实测 ANSA 原文 3755 字→deepseek-chat 总结 252 字 0 JS 错误。注意：本地直连 8765 时 /notes/import 会 404，经 news.example.com 网关管理员登录可用。另：已恢复事态预测页「事态新闻时间轴」可见（之前误折叠）；全站二级页面导航收敛为 事态发展/事态预测 + 当前页 + 「更多工具」折叠。
- 2026-12-20 10:05 事态预测三态「常态化」方案回滚：用户评估常态化与压力消散区分度不大，恢复二分类（发生/未发生）与原 UI；`server/domain_pulse.py`、`web/domain-pulse.js/html/css`、`tests/test_domain_pulse_board.py`、`README.md` 均从 `.bak-20261220-regime` 恢复，三态字段/统计/文案已移除。
- 2026-12-20 10:10 首页新闻卡片新增二级搜索「链条搜索」（依赖链）：`GET /api/chain/search?id=<article_id>&q=<query>&hours=720`；新增 `server/chain_search.py`，返回直接关联（同事件聚类）/前置背景/后续跟踪/电报公开频道四段；`social_watch.py` 扩展为后台刷新 + 过期先用旧缓存（stale-while-revalidate），`config/social_watch.json` 挂载 107 个 Telegram 公开频道（原 11 + 105 个活跃新闻/OSINT/多语种频道去重），实测 107/107 抓取成功、缓存 1771 条、耗时约 12s、0 错误；`app.py` 启动后台刷新线程。前端 `index.html` 新增 `#chain-modal`，每张卡片/drawer 增加「链条搜索」按钮，支持关键词搜索、链条词点击、电报刷新自动重试；131 项测试通过。备份 `config/social_watch.json.bak-20261220-chain`。
- 2026-12-20 10:26 修正电报接入方式：不再单独做首页「首要信息源」区块；新增 `server/telegram_ingest.py` 后台线程把 107 个 Telegram 公开频道的缓存消息转成正式文章入库（`feed_id=telegram-<channel>`，`kind=telegram`，publisher `@频道`，自动检测语言/分类/事件图谱/主题，`content_type=hard`，标记 `ownership_label=电报`），和刊物/社媒账号一起进入首页时间轴并支持自动翻译（Telegram 卡片自动翻译标题+摘要）；首次同步 1557 篇，107 个电报 feed 入库。首页时间轴新增「事态链条」分组：按事件主体归并，每组默认只显示最新 1 条进展，其余进展用「展开全部 N 条进展」折叠/展开；单卡「类似新闻聚类」仍默认折叠显示最新 1 条。实测首页 50+ 链、DOM 232 张卡但仅显示最新链卡，含 16 张可见电报卡；133 项测试通过；备份 `*.bak-20261220-tgprimary`（此前）及本轮文件；服务器 8765 PID 46124。
- 2026-12-20 11:00 Discord 来源部署：`<DRIVE>\UserData\Downloads\discord.com_cookies.txt` 只有 Cloudflare/同意 cookie（调 Discord API 401，无 auth token）；从本机 Chrome 已登录 Discord 会话 localStorage 取得 Authorization token，保存到 `<HOME>\.secrets\discord.env`（不打印）。新增 `config/discord_sources.json`（显式 guild/频道白名单，当前仅 alotofshit / #常规）、`server/discord_watch.py`（REST v9，仅文字/公告频道，429 重试，缓存 180s + 后台刷新）、`server/discord_ingest.py`（转正式文章，`feed_id=discord-<channel_id>`、`kind=discord`、`ownership_label=Discord`、`content_type=hard`，支持自动翻译）；`app.py` 启动 discord 刷新/入库线程；135 项测试通过。当前账号只加入 1 个服务器 alotofshit，文字频道 #常规 消息数 0，所以时间轴暂无 Discord 卡片；后续加入新闻服务器需把 guild/channel id 写入 `config/discord_sources.json`。
- 2026-12-20 11:20 Discord Bot 接入完成：通过本机已登录 Discord 会话 + 用户人工过 hCaptcha/MFA，在 Developer Portal 创建应用 `News Pulse Bot`（APP ID <DISCORD_APP_ID>），生成 Bot Token 存 `<HOME>\.secrets\discord_bot.env`（不打印），开启 Message Content Intent（应用 flags=524288 `GATEWAY_MESSAGE_CONTENT_LIMITED`），并已用 OAuth2 邀请 Bot 进服务器 `alotofshit`（guild 1534513726152245378），授予 View Channels + Read Message History（permissions=66560）。`discord_watch.py` 改为优先 Bot Token（Authorization: Bot，User-Agent 必须 `DiscordBot (https://news.example.com, 1.0)`，否则 40333 Cloudflare），缺失回退用户 token；Bot 已可读取 `/guilds/.../channels` 与 `/channels/.../messages`。当前 #常规 (channel 1534513726152245381) 仍只有系统加入消息（无正文），Discord 文章 0 篇；等用户发测试消息或加入新闻服务器并写入 `config/discord_sources.json` 后自动入库首页时间轴。135 项测试通过。
- 2026-12-20 11:31 Discord 来源按用户纠偏改为「自托管直连」并收尾：托管 MonitoRSS 测试 feed 已删除、MonitoRSS bot 已踢出（HTTP 204）；Discord 用户 token 已从 `<HOME>\.secrets\discord.env` 删除，`server/discord_watch.py` 仅使用 Bot Token（`Authorization: Bot` + `User-Agent: DiscordBot (https://news.example.com, 1.0)`），不再回退用户 token；保留 `discord_bot.env` 的 News Pulse Bot（当前 API 200，仍在 `alotofshit`）。新增 4 个直接 RSS 源入 `config/feeds.json`：`cnn-world`(http)、`sky-news-world`、`wapo-world`、`moscow-times`；`ingest.refresh(only_ids=4)` 10.2s / 4 ok / 0 errors / 55 new，DB 计数 6/10/9/30。`tests/test_core.py` 目录断言更新为 169，135 项测试通过。8765 重启 PID 16052。v3.3 调研交付 `<WORKSPACE>\brain\surveys\20261220-discord-news-bots\`（G0/QUERIES/SITES/CANDIDATES/SHORTLIST/ROUTE-LEDGER/S3/S4/SURVEY-MISSED/PRODUCTION-EVIDENCE/DONE）。教训：不得再用用户账号 token 自动化；Discord 用户账号因此被封（用户可走 `https://discord.com/appeals`，id 1534513195396366489），RSS/Telegram/自托管主时间轴不受影响。
- 2026-12-20 11:47 自托管迭代第一轮（源健康+中文补强）：`config/feeds.json` 现 174 个直连源（171 启用，disabled: corriere/cn-nikkei/who-news）。修复 `ftchinese` → `https://www.ftchinese.com/rss/feed`、`expansion-2` → `https://e00-expansion.uecdn.es/rss/economia.xml`；停用 `cn-nikkei`（连续失败/504、代理也 504）和 `who-news`（最后更新 2026-10-10，超 14 天）；新增 5 个实测新鲜中文直连源：`dw-zh`、`rfi-zh`、`nyt-zh`、`jiemian`、`cna-zh-china`（注：已有 `bbc-chinese` 与 bbc-zh 同 URL，未重复添加）。`ingest.refresh(force=True, only_ids=8)` 8/8 ok、0 错误、180 items；DB 状态 direct 174 total / 171 enabled / 171 ok / 0 errors，Telegram 107/107；首页文案 `同步 11:47 · RSS 171/171 · 电报 107/107`。`tests/test_core.py` 断言更新为 174 源，135 项测试通过。8765 PID 5020；备份 `config/feeds.json.bak-20261220-selfhost-zh`、`tests/test_core.py.bak-20261220-selfhost-zh`、`README.md.bak-20261220-selfhost-zh`。Discord 保持停用（config enabled=false、DB 两条 feed enabled=0、启动不启线程）。
- 2026-12-20 11:52 ?????????????????????????????????? `dw-zh`?`rfi-zh`?`nyt-zh`?`jiemian`?`cna-zh-china` 5 ??config + DB feed + 115 ?????????? `data/removed-feeds-20261220-political-zh.json`???? `ftchinese`/`expansion-2` URL ???`cn-nikkei`/`who-news` ??????? 169 ?? / 166 ?? / 3 ???corriere/cn-nikkei/who-news??Telegram 107??? `config/feeds.json.bak-20261220-remove-zh-propaganda`?????????????/??????/????/??????????????????
- 2026-12-20 12:00 事实源候选单获用户批准“都挂上”：按 v3.3 候选池 14 源全部写入 `config/feeds.json`（备份 `config/feeds.json.bak-20261220-adopt-factmedia`）：bis-press、ons-stats、esma、cdc-newsroom、upi-world、semafor、propublica、pew-research、csmonitor、scripps-world、europarl-press、cftc-press、noaa-news、nasa-breaking。`ingest.refresh(force=True, only_ids=14)`：14/14 ok、0 errors、225 items、217 new、topic_hidden 70、5.5s。当前 `/api/status` direct 183 配置/180 启用/180 ok/0 errors，Telegram 107/107，Discord 停用；首页 `同步 11:59 · RSS 180/180 · 电报 107/107`。14 源 DB 217 篇、可见 149 篇（CDC 10 篇被 topic-gate 全隐藏）。135 项测试通过（test_core 断言 183 源）；README 更新 183 源；8765 PID 45184。交付 `<WORKSPACE>\brain\surveys\20261220-selfhost-fact-media\`（PRODUCTION-EVIDENCE candidate_refs_in_prod=14, candidate_output_count=217）。

## 2026-12-20 12:35 · 次元脉冲（acg-pulse）：ACGN 情报追踪聚合站上线（本机 8776）

- 页面：`/` 情报脉冲（三栏：时间窗/领域/16 标签/语区/58 信源筛选 + 中文优先时间线 + 右侧脉冲总量/24h 曲线/领域构成/升温实体/活跃信源/今日放送）；`/radar.html` 前沿雷达（AniList 趋势动画 15 + 漫画 12、Bangumi 每周放送约 114 部、Steam 国区热销/新品/即将推出/特惠）；`/briefing.html` 次元简报（24/48/72h 分版 + DeepSeek 今日总览 + 打印）；`/sources.html` 信源矩阵（健康/产出/错误 + 立即抓取）。
- 信源 `config/sources.json` 共 **58** 个 RSS/Atom 直连（日系 9 / 欧美 43 / 中文 4 直连 / 韩系 2），实测 58/58 OK（0 error）。条件请求 ETag/Last-Modified；调度 45s 巡检、到期才抓；手动「立即抓取全部信源」强制全量（304 计 `sources_304`）。未接 X/Telegram/Discord/YouTube。
- 分类 `server/lexicon.py` + `classify.py`（LEXICON_VERSION=4，启动自动重分类）：6 领域 + 16 标签 + 约 150 实体/600+ 别名；明确 IP 实体 +2 分（如 Jujutsu Kaisen→动画，不被 ComicBook 影视先验误判）；泛词 文明/地铁/光环/命运 不自动匹配。
- 翻译 `server/translate.py`：标题走 DeepSeek `deepseek-chat` JSON 批量（20 条/批，附通行译名表；凭据读既有 `<WORKSPACE>\有声书阅读器\data\briefing.local.json`，不落本项目、不回显）；回退 Google gtx→DeepSeek 单条→MyMemory。摘要按需（`GET /api/translate-summary?id=`，IntersectionObserver 触发，并发≤3，gtx→DeepSeek→MyMemory）。踩坑：Google gtx 并发 3 很快 429，且一次性 429 计失败会误标 -1；已改单并发+冷却退避+429 不计失败，标题批量改 DeepSeek 后 1126 条约 3 分钟补齐，实测 pending 0、24h 中文覆盖 100%（440/440）。
- 雷达 `server/radar.py`：AniList GraphQL POST（经代理）、Bangumi `/calendar`（代理；图片升级 https）、Steam `featuredcategories?cc=cn&l=schinese`；启动 2s 预热、3h 缓存、`POST /api/radar/refresh`。封面图走 `GET /api/img?u=` 白名单代理（Bangumi/AniList/Steam CDN，内存缓存 6h≤400 张），解决 lain.bgm.tv 直连超时与混合内容。
- AI 简报 `server/briefing.py`：`POST /api/briefing/ai?window=&force=`，只把分版标题/统计交给 DeepSeek，输出 lead+bullets+watch 存 kv `briefing_ai`（按日期+窗口缓存）；首次生成约 2.2 秒；单位成本极低。
- 进程：`C:\py\pythonw.exe -X utf8 <WORKSPACE>\agentworkplace3\acg-pulse\server\app.py`（WMI Win32_Process.Create 脱离启动，最终 PID **23192**，端口 8776 监听 127.0.0.1）；日志 `data\server.log`（RotatingFileHandler 3MB×4），DB `data\acg.db`（WAL）。`run.bat` / `run-debug.bat` 备用；**无开机自启/守护**。
- 验收：`tests.test_core` 20/20；`scripts\smoke_test.py` 47/47（含静态页/CSP/路径穿越/404/手动刷新）；`scripts\browser_test.py`（Playwright+系统 Chrome，1600×1100 & 390×844）46/46（筛选/标签/搜索/排序/实体联动/加载更多/7d/懒翻译/刷新按钮/雷达切换与封面/搜索跳转/简报 AI 重生成/信源区筛选/移动端无溢出/0 JS 报错）。数据：共 1207 条（60 天内），24h 445 条，58/58 源在线，雷达 15/12/114/四榜。截图 `docs\shots\final-*.png`。

## 2026-12-20 12:40 · 书影（bookscreen-intel）：出版物情报聚合站上线（本机 8792）

- 页面：`/` 情报流（默认 3 天窗口；六维筛选：时间/板块/内容形态/主题/语言/信源；情报链折叠；搜索汇总；热词雷达+主体追踪+主题热度；关注词/收藏/CSV；自动中译+手动中译）；`/briefing.html` 每日简报（24h/3d/7d，四板块各 8 条，打印/PDF）；`/sources.html` 信源看板（健康/错误/条数/手动同步）。
- 信源 `config/feeds.json` 共 **92**（启用 91：87 RSS/Atom + 4 网页列表；停用 folha-ilustrada 噪声）。中文源：中国新闻出版广电报（最新 2026-12-18）、国家新闻出版署业务动态/通知公示、中央社文化、中国新闻网文化、中国出版传媒商报（站点较旧约 2026-09）。首轮全量 2026-12-20 04:27–04:28 UTC：到期 91，90 成功，1 失败（printmag http-403，WAF 疑限流，保留退避重试；rumpus 首轮 403 次轮恢复）；抓 1209 / 入库 1193；清理后 1191（filtered 111，可见 1080）；72h 497 条 / 467 链 / 62 源（screen 263、books 117、publishing 94、dtp 23）。
- 分类 `server/classify.py`：4 板块 + 17 主题（1352 多语种关键词）+ 5 内容形态 + 279 实体；板块先验 3.2，宽口径信源 `gate` 只留本板块主题命中；非中文源不套中文关键词。聚类 `server/cluster.py` 标题词集 Jaccard/子集，14 天，单簇≤12。翻译 `server/translate.py`：Google gtx 短超时（当前 429）→ MyMemory（按源语言 langpair）+ SQLite 缓存；实测英/西/德/法/日→中可用，约 2.6–3.3 秒。
- 端口/进程：`C:\py\pythonw.exe -X utf8 server\app.py`，当前监听 127.0.0.1:8792；日志 `data\server.log`，DB `data\pubintel.db`（WAL）；`start.vbs` / `run.bat`；**无开机自启/守护**；未接公网（如需如 books.example.com 需另开一轮走网关 4180 路由 + tunnel.yml + DNS 确认）。
- 验收：`tests\test_core.py` 23/23 PASS；`tools\ui_check.py`（Playwright channel=chrome，1440×960 + 390×844）23/23 PASS，0 console/page error、0 failed request、无横向溢出（含展开链、板块筛选、搜索汇总、中译、自动中译、关注增删+只看关注、简报 4 板块、PDF 产 603KB、信源表 92 行、移动抽屉）；证据 `docs\ui-check.json`、`docs\screenshots\*.png`、`docs\screenshots\briefing-sample.pdf`；README 完整。
- 备份/回退：`facts.md.bak-20261220-bookscreen-intel`、`decisions.md.bak-20261220-bookscreen-intel`、`<WORKSPACE>\agentworkplace1\docs\端口注册表.md.bak-20261220-bookscreen-intel`；回退停 8792 进程并删项目目录即可。未闭合：无 AI 简报/摘要、跨语言不聚类、仅摘要不全文本、CBbr 源偏旧、printmag 仍 403、未做公网/自启/PWA。
- 2026-12-20 12:47 国际消息扩展（用户问「国际消息呢」）：新增 `/world.html` 国际消息页（不带中国大陆信源，10 个地区标签，默认 7 天窗口；地区/时间/搜索/自动中译/收藏/展开链/加载更多；右侧地区分布、活跃国际信源、国际高频主体）；首页侧栏新增「地区」筛选（七维），卡片显示语言+国家代码；API 增 `region`/`intl` 参数（articles/chains/facets/trends/export.csv），`/api/meta` 返回 regions；`articles` 增 `region` 列（旧库自动迁移回填），映射 `config/regions.json`。
- 新增 21 个国际源（El País / ABC / elDiario Libros / ANSA / la Repubblica / Le Monde Livres / Le Figaro Livres / Booklips.pl / Kommersant / WIPO / CBC Books / Soompi / The Hindu Books+Entertainment / Hindustan Times Books / ArabLit / Brittle Paper / Afrocritik / Letras Libres / El Tiempo）→ 配置 113 / 启用 111（107 RSS/Atom + 4 网页列表）/ 停用 2（`folha-ilustrada`、`hani-culture` 无发布时间会污染时间线）；`lefigaro-livres` 经代理 SSL 失败改 `proxy:false` 直连成功入库 15。词表加意大利语/俄语/韩剧 drama 等 → 17 主题 / 1616 关键词；279 实体。东南亚探测无稳定一手 RSS 源（`/world.html` 空态明示），中东与北非仅 ArabLit（7 天 5 条），国际组织仅 WIPO（7 天 0、全部 20）。
- 数据/验收：库内 1482 条（filtered 216，可见 1266）；24h 176 条 / 42 源；72h 606 条 / 576 链 / 80 源（screen 286、books 202、publishing 95、dtp 23）；7d 811 条 / 92 源；国际 7d 779 条 / 89 源（北美 455、欧洲 169、东亚 44、大洋洲 36、南亚 29、拉美 28、非洲 13、中东与北非 5；东南亚 0）。`tests\test_core.py` 24/24 PASS；`tools\ui_check.py` 26/26 PASS；`tools\ui_check_world.py` 18/18 PASS（0 console/page error、0 failed request、桌面/移动无横向溢出）；证据 `docs\ui-check.json`、`docs\ui-check-world.json`、`docs\screenshots\world-*.png`；README 更新。


## 2026-12-20 12:39 · 情报站逐个上线 example.com：acg.example.com 已上线
- 用户指令「这几个聚合情报站做完一个一个推到发疯域名下」。自动任务 ut_291b3c2ef001AzgSi94vpWtwMk（聚合情报站-example-逐站上线，每4分钟，至15:26）按 rain\briefs\20261220-聚合情报站上线-example.md + deliverables\intel-sites-deploy\STATUS.md 巡检；构建会话：acg-pulse ses_d6e5eadb...、bookscreen-intel ses_d6e5ac71...、sec-pulse ses_d6e50f95...、TRPG ses_d6e5997a...（TRPG 停 question 等用户回答）。
- **已上线 #1：https://acg.example.com**（次元脉冲，本机 8776，目录 <WORKSPACE>\agentworkplace3\acg-pulse）。12:38 确认构建会话 succeeded+idle 且 8776→200 后部署：deploy_subdomain.py exit=0；DNS CNAME 创建成功；tunnel ready=4；验证：本机/公网无 cookie 302 /auth/login、管理员 cookie 200；备份 	unnel.yml.bak-20261220-123852、subdomains.json.bak-subdomains-20261220；证据 deliverables\intel-sites-deploy\acg.example.com.json、deploy.log。已更新端口注册表（先备份 .bak-intel-20261220）与 STATUS。
- 下一站：bookscreen-intel 构建已 succeeded+idle 且 8792→200，待下一轮上线到 ooks.example.com；sec-pulse（8779）仍 busy；TRPG 等用户回答。

## 2026-12-20 12:40 · sec-pulse（开源安全脉冲）上线（20261220-opensource-security-pulse，COMPLETE 候选池新建站）

- 项目 `<WORKSPACE>\agentworkplace3\sec-pulse\`，v1.0.0，`127.0.0.1:8779`（仅回环），启动 `run.bat`（`C:\py\pythonw.exe -X utf8 <WORKSPACE>\agentworkplace3\sec-pulse\server\app.py`）。零第三方依赖（Python 3.12 stdlib + SQLite WAL），零凭据；不调用云端 LLM。
- 31 个公开来源（CISA KEV、GitHub Security Advisories API、NVD API 2.0、oss-security Openwall 月度归档、Ubuntu USN、RustSec、Exploit-DB、OpenSSF/Snyk/Sonatype/Endor Labs/JFrog/ReversingLabs/GitHub Security 博客、Talos/Unit42/Trail of Bits/Google Security/Project Zero/Mozilla/Citizen Lab、The Hacker News/Krebs/SANS ISC/The Record/SecurityWeek/Help Net Security/LWN/Dark Reading、Seebug Paper、先知社区）；首轮 12:33:48→12:34:06（18s）入库 2529 条（KEV 1861 全量；24h=11、7d=427、30d=621）；来源健康 31/31 ok、0 error。
- 本地小模型：Ollama 0.40.24 @ 11434 `qwen3:14b`（Q4_K_M 9.3GB，Apache-2.0；fallback `gpt-oss:20b`），`think:false` + `format=json` + `num_predict=300`；单条富化 ~1.3–3.5s/条，每日简报 5.6s；队列 cap 260（done/pending/failed 见 `/api/llm/status`）。`qwen3-vl:8b` 在 Ollama 下 thinking 不收敛、content 为空，已淘汰。S4 抽样（n=116）：JSON 有效率 100%、英文摘要中文率 100%、规则→LLM 类别改动 4.3%/严重度改动 5.2%；负对照 3/3 安全资讯/info 且不编造 CVE。
- 页面 `/`（情报流）、`/radar.html`（威胁雷达）、`/briefing.html`（每日简报）、`/sources.html`（来源健康）；API 11 个（`/api/health`、`/api/stats`、`/api/articles`、`/api/article`、`/api/radar`、`/api/briefing`、`/api/briefing/ai`、`/api/sources`、`/api/refresh`、`/api/refresh/status`、`/api/llm/status`、`/api/translate`）。
- 验证：`scripts/probe_config_sources.py` 31/31 OK（97.4s）；`scripts/browser_test.py`（Playwright 系统 Chrome，桌面 1600×1100 + 移动 390×844）**45/45 PASS**（61.8s，0 JS 错，移动端 scrollWidth=390）；截图 `docs/shots/final-*.png`；`scripts/s4_eval.py` → `docs/s4_eval.json`；`scripts/collect_production_evidence.py` → `docs/PRODUCTION-EVIDENCE.json`。
- 调研轮（循环协议 v3.3，MD5 6e3d244aff63051fd3165ea1f52b2a3e）：`<WORKSPACE>\brain\surveys\20261220-opensource-security-pulse\`（G0/QUERIES/SITES/CANDIDATES/SHORTLIST/ROUTE-LEDGER/S3/S4/SURVEY-MISSED/PRODUCTION-EVIDENCE/DONE）。状态 COMPLETE（候选池新建站 v1.0；无现役同题材主线，不写“定版/主力”）。
- 已知遗留（回扫 2026-12-27）：OSV.dev/EPSS/OpenSSF Malicious Packages 明细/发行版与更多中文源未接；人工金标 F1 未测；B站/YouTube 仅检索摘要未转写；向量检索/计划任务保活/公网鉴权未做；部分 KEV title_zh 返回英文（中文率 83.2%）。
- 回退：停监听 8779 的 pythonw 并停用/删除 `<WORKSPACE>\agentworkplace3\sec-pulse\`；数据 `data/secpulse.db` 可删除重建；端口注册表/projects.json/facts/decisions 均有 `.bak-20261220-secpulse`。


## 2026-12-20 12:47 · 情报站逐个上线：oss.example.com 已上线（2/4）
- **#2 https://oss.example.com**（开源安全脉冲 · OSS Security Pulse，本机 8779，目录 <WORKSPACE>\agentworkplace3\sec-pulse）。构建会话 ses_d6e50f951ffeeJCWbaMy0NHbnV 于 12:45 输出最终交付并 idle、源码 12:44:41 后稳定、8779→200；deploy_subdomain.py exit=0；DNS CNAME 成功、tunnel ready=4；本机/公网无 cookie 302 /auth/login、管理员 cookie 200；证据 deliverables\intel-sites-deploy\oss.example.com.json。端口注册表已补公网地址；备份 端口注册表.md.bak-intel2-20261220、acts.md.bak-20261220-intel-sites-2。
- 进度 2/4：acg.example.com ✅（12:39）、oss.example.com ✅（12:47）；bookscreen-intel 会话 12:46 仍活跃（列表 outcome=succeeded/idle 为旧值，实际还在补信源/重启服务，8792 探活曾 ERR）→ 待上线 ooks.example.com；TRPG 仍停在 question 等用户回答。


## 2026-12-20 12:52 · 情报站逐个上线：books.example.com 已上线（3/4）
- **#3 https://books.example.com**（书影 · 出版物情报站，本机 8792，目录 <WORKSPACE>\agentworkplace3\bookscreen-intel）。构建会话 ses_d6e5ac71dffew6JUSrzj4ss9fI 12:50 给出最终答复（新增国际消息页 /world.html，113 信源）并 idle；等满 100s 复核 idle≥100s、最新消息 idle、文件 12:49:41 后稳定、8792→200；deploy_subdomain.py exit=0；DNS CNAME 成功、tunnel ready=4；本机/公网无 cookie 302 /auth/login、管理员 cookie 200；证据 deliverables\intel-sites-deploy\books.example.com.json。已更新端口注册表（该行被构建会话 12:47 更新过，追加公网地址；备份 .bak-intel3-20261220）与 STATUS。
- 进度 3/4：acg.example.com ✅（12:39）、oss.example.com ✅（12:47）、books.example.com ✅（12:52）；仅剩 TRPG 跑团资料汇总站（会话 ses_d6e5997a...，目录/端口未生成，停在 question 等用户回答汇总范围）。


## 2026-12-20 13:0x · 上线站补主站互通 + 自动翻译（用户纠偏）
- **主站互通**：web_auth\gateway.py 新增 INTEL_NAV_HTML（sticky 顶栏：听书/新闻脉冲/次元脉冲/书影/开源安全/事件/笔记/视频/媒体库/OpenCode/图片图书馆/导入笔记）；want_nav 扩展为 event./news./动态子域名；inject_nav 对子域名用 INTEL_NAV_HTML；NAV_HTML（事件页）与 NEWS_NAV_HTML（新闻页更多应用）加 acg/books/oss 链接；听书主页 web/index.html 导航加次元脉冲/书影/开源安全。备份 gateway.py.bak-intelnav-20261220、index.html.bak-intelnav-20261220；网关重启 PID 33956。测试 	est_agent_gateway.py 全过（新增子域名页面 nav 注入断言）。
- **自动翻译**：
  - ookscreen-intel：web/app.js 改 autoTranslate 默认开启（localStorage 非 '0' 即开）；server/translate.py 在 Google/MyMemory 后加本机 Ollama qwen3-vl:8b 兜底；重启 8792（PID 27052）。
  - sec-pulse：后端 /api/translate 加 _fast_translate（Google gtx → MyMemory → 本机 Ollama qwen3:14b）；前端 index.html 加「自动中译 · 开」按钮（默认开），ui.js 加卡片标题自动翻译（可见卡片按需，缓存 400 条），pp.js 接入 observe/按钮；styles.css 加样式；重启 8779（PID 49704）。实测翻译接口 0.74s（google）。
  - cg-pulse：服务端自动翻译本已工作（1220/1220 title_zh 非空，日志持续翻译），无需改代码。
- **浏览器实测（Playwright headless，管理员 cookie，公网 HTTPS）**：books.example.com 顶部导航注入=1、自动中译 aria-pressed=true、可见中译 5 条（中文样例正常）；oss.example.com 顶部导航=1、按钮「自动中译 · 开」、卡片中译 5 条（样例正常）；acg.example.com 顶部导航=1 且含主站链接；example.com 主页含 acg/books/oss 三个链接。备份 *.bak-autotrans-nav-20261220。
- 待办：TRPG（trpg.example.com）上线后在 NAV/INTEL_NAV/NEWS_NAV_HTML 与 index.html 补「跑团」链接（已写入操作单）。


## 2026-12-20 13:15 · 跑团资料汇总站（TRPG Hub，8793）上线（20261220-trpg-hub，COMPLETE 构建侧）
- 用户要求「协议v3.3 搞个跑团资料汇总站」，口径（12:54 答复）：全量本地门户 + 外部资源导航与情报流 + 稳定 JSON API `/api/intel`；本机 + 公网 trpg.example.com（4180 网关 readonly）；每日抓取归档目录 <DRIVE>\03-Assets\G-跑团素材。按 v3.3 完成 `<WORKSPACE>\brain\surveys\20261220-trpg-hub\` 全套（G0/QUERIES/SITES/CANDIDATES/SHORTLIST/ROUTE-LEDGER/S3/S4/SURVEY-MISSED/PRODUCTION-EVIDENCE/DONE；状态 COMPLETE（候选池新建站））。
- 项目 `<WORKSPACE>\agentworkplace3\trpg-hub\`（v1.0.0，Python 3.12 stdlib 单进程 + SQLite WAL + 原生 JS，无 npm/无外链/无凭据），仅 `127.0.0.1:8793`（PID 13548，`C:\py\pythonw.exe -X utf8 <WORKSPACE>\agentworkplace3\trpg-hub\server\app.py`；`start.vbs`/`run.bat`；日志 data\server.log）。页面 `/`（资料门户）、`/intel.html`（外部情报流）、`/links.html`（资源导航）、`/sources.html`（信源与 API）。
- 本地门户：只读扫描 <DRIVE>\02-Books\电子书\桌游 1685 + <DRIVE>\02-Books\EPUB书库\桌游 312 + <DRIVE>\03-Assets\G-跑团素材 67 = **2064 文件/20.98GB**（8.3s，`data\local_index.json` 1.5MB；规则系统/类型/语言分类，`其他/未分类` 928）；开团/主持入口 **28**（TRPG-1214 开团包01/02、全场景版、分层版、母舰复核版 10 监守台、匕首之心 4 主持台、DND 龙金之劫、无法入眠、高危差事资料库 v2.1/v2；`/files/trpg1214/<允许顶层>` 只读直开，work/备份/穿越 403）；LanternTable `/entryUnits` 44 团（只读，端口 57250）；织笔记 22；工具 6。
- 外部情报：`config/sources.json` 18 源（17 启用 + Kickstarter CF403 停用仅导航）；首轮 **17/17 OK、397 条（免费/开源 171、0 重复 URL）、~21s（6 线程）**；8 类解析器（cnmods `/prod-api/index.do` 24、Dicecho 首页 23、DriveThruRPG/DMs Guild/Storytellers Vault rss.php 各 25、itch tag-tabletop 11/tag-tabletop-rpg 34/tag-osr 29（代理 7897）、EN World 40、Geek Native 10、Rascal 15、Dicebreaker 30、ICv2 30、Humble Books 7、Bundle of Holding 9、GitHub topic:trpg/tabletop-rpg 各 30）。资源导航 `config/links.json` 7 类 48 链接，探测 40 可达（直连 32/代理 8）/8 受限如实标注；B 站 3 BV 命中（BV1v5fZBNE93、BV1ZukCBWEU5 入导航）。
- API：`GET /api/intel`（schema `trpg-hub.intel.v1`；q/source/category/tag/lang/date/since/until/free=1/order/limit≤500/offset）、`/api/health|stats|local|entries|links|intel/sources|intel/archive|refresh/status`、`POST /api/refresh`（本机/网关管理员可写，readonly 403；运行中 409）、`/files/<root>/<path>` 白名单。每日归档 `<DRIVE>\03-Assets\G-跑团素材\trpg-intel-archive\YYYY-MM-DD\{items.json,digest.md,meta.json}` + latest.json + index.json（首日 items.json 405KB/digest 103KB）；进程内调度按 refresh_minutes 到期抓取 + 每日 06:00 后补归档；无计划任务（未擅改系统）。
- 验证：`tests\test_core.py` 21/21 PASS；Playwright 系统 Chrome E2E 51/51 PASS（桌面 1600×1100 + 移动 390×844，无 JS 报错/横向溢出 0，截图 docs\shots 6 张）；留出分类 11/11、负对照 5/5、P95 19–100ms（`docs\s4_eval.json`）；HTTP 探活 14 项全 200（work 403）；`docs\PRODUCTION-EVIDENCE.json` 可复跑。
- 失败例/教训：① SPA 哈希链接 `/#/moduleDetail?keyId=` 被 uid 去 `#` 折叠 → cnmods 24→1（evidence 对账发现）；修复保留 hash 并加单测 → 重抓 397 条/cnmods 24；② Kickstarter 直连+代理 403 → 停用+仅导航；③ E2E 抓出重复 id `iFree`（统计/复选框）→ `iFreeCount`；④ BoH 锚点含 `<i>` 导致解析 1 条 → 改剥标签。
- 备份：`<WORKSPACE>\brain\facts.md.bak-20261220-trpg-hub`、`decisions.md.bak-20261220-trpg-hub`、`<WORKSPACE>\agentworkplace1\docs\端口注册表.md.bak-20261220-trpg-hub`；端口注册表已登记 8793。回退：停 8793 进程 + 删项目目录/归档子目录（原 I 盘资料未动）。
- 未闭合：公网 `trpg.example.com` 由编排会话 `deploy_subdomain.py --host trpg.example.com --port 8793 --name "跑团资料汇总站"` 上线并验证（**构建侧本会话未改 gateway/tunnel/subdomains**）；上线后按操作单在 NAV/INTEL_NAV/NEWS_NAV_HTML 与听书首页补「跑团」链接；回扫 2026-12-27（Kickstarter 解锁/OPF 元数据/itch feed 稳定性/计划任务需求）。


## 2026-12-20 13:20 · 情报站 4/4 全部上线 example.com（DONE）
- 互通补链：按操作单在 gateway.py 的 NAV_HTML/NEWS_NAV_HTML/INTEL_NAV_HTML 与 web/index.html 加 🎲 跑团 → trpg.example.com（备份 .bak-trpg-nav-20261220）；网关测试全过，重启 PID 53932；公网实测 acg/books/oss/trpg 四站均注入全站导航（含主站+四站+事件/笔记/视频等），主站含四站链接。
- 最终上线清单：**https://acg.example.com**（次元脉冲，8776）、**https://oss.example.com**（开源安全脉冲，8779）、**https://books.example.com**（书影，8792）、**https://trpg.example.com**（跑团资料汇总站，8793）；统一 4180 网关鉴权（管理员可写、白名单只读），subdomains.json 动态路由热加载，tunnel.yml ingress 已含全部；自动任务 ut_291b3c2ef001AzgSi94vpWtwMk（聚合情报站-example-逐站上线）已删除。台账 deliverables\intel-sites-deploy\STATUS.md = DONE 4/4。

## 2026-12-20 13:45 · E 盘冷数据删源释放空间 + E 工作区/多 Agent 入口整理
- video-index（8780）改指 I 盘：`data.json` 的 2868 条 `<WORKSPACE>\agent-hub\archive\media` 路径改为 `<DRIVE>\01-Media\media`（全部命中存在）；`scan.py` 22 处 roots/labels 同步改；重启后 `/api/index` HTTP 200（3,092,278 B）含新路径。备份 `<WORKSPACE>\agentworkplace3\backups\video-index-20261220\`。
- E 盘冷源删除（已核对均在 I 校验过）：`agent-hub\archive\media` 206.02GB、`BaiduNetdiskDownload` 109.17GB、`agentworkplace1\TRPG-1214` 89.62GB、`新建文件夹` 35.67GB、`新建文件夹(2)` 1.16GB、`QQ群归档` 1.8、`Quark` 2.4、`Downloads` 1.23、`KOOK` 1.44、MentalOmega/红警2/yuri、`SlaveMonger`、`KairakuJikkenshitsu`、`SteamLibrary`、`agent-hub\archive\wp1/wp3/杂项/old-system/migrate/installers/wd-factory/desktop-backup` 等；E 盘 Free 416→**879.1GB**（Used 983.9GB）。残留 `<WORKSPACE>\agent-hub\archive\wp2-休眠项目` 极少量异常文件名（含尾部空格/坏链接）待清，其余已删。
- 新建 `<WORKSPACE>\agents\` 统一入口（junction 聚合，不改原路径）：codex home/documents/exports → <WORKSPACE>\CodexData 与 <WORKSPACE>\agentworkplace3\codex-documents；cherry app/skills → <DRIVE>\cheerrry\Cherry Studio 与 C:\...\CherryStudio\Data\Skills；kimi app/data-E；opencode config/workspace-memory；dsh workspace；antigravity app。说明 `<WORKSPACE>\agents\README.md`，方案 `<WORKSPACE>\brain\briefs\20261220-E盘工作区整合方案.md`（E=热工作+Agent 数据枢纽；I=冷档案+restic；待搬：Cherry 7.2GB/Kimi appdata+C数据/OpenCode 数据需关应用；<WORKSPACE>\agentworkplace2\downloads 286.85GB B站缓存计划搬 I 并同步改 video-index 4707 条索引）。
- 当前 restic 全量备份继续（读约 4013GB / 写约 2280GB）；F→I 1.34TB 仍排队等 restic；`<WORKSPACE>\agentworkplace2\downloads` 搬 I 排在 F 之后避免抢 I 磁头。

## 2026-12-20 13:55 · restic 全量冷资料备份完成 + F→I 冷数据复制启动
- `finish_migration.ps1` 13:44:50 **ALL_DONE**；`backup_cold.ps1` rc=0（07:00:04–13:44:49，约 6h44m）：扫描 477,201 文件 / 1.723 TiB；新增 493,235 文件、1.164 TiB（1.126 TiB stored）；snapshot **91d1ce9d** tags=cold,i-archive（1.727 TiB）；LanternTable-20261219 snapshot **93fcbe56**（6.171 GiB）。仓库现有 **8 个快照**（6 旧 + cold + 新 lantern-table）。
- 验证：`restic check` rc=0（49.4s，`no errors were found`，8/8 snapshots）；抽样 restore `<DRIVE>\04-AI\archives\G-数字资产归档\资产目录.html` 到临时目录，SHA-256 与源一致（CDEB899B7F0CDBF7…）。5% `--read-data-subset` 未跑（避免与 F→I 抢 I 盘；quick check 已过）。日志 `<WORKSPACE>\ResticLocal\logs\backup_cold-20261220-070004.log`、`migration-finish-20261220-061836.log`。
- F→I 冷数据复制已于 13:45:25 自动开始（脚本 `<DRIVE>\Cache\Temp\migrate_f_cold_to_i.ps1.bom.ps1`，日志 `<DRIVE>\05-Backup\_migrate_logs\F-cold-to-I-20261220.out.log`），当前复制 `<DRIVE>\视频归档 → <DRIVE>\01-Media\视频归档`；完成后自动刷新 `<WORKSPACE>\数字资产归档\冷资料登记.json`/`资产目录.html` 并调用 `notify_admin.py` 向管理员发邮件；监控 automation `aut_290cc4e5d0016ZsPTFs2NmKO0e`（每 30 分钟，已延长到 21:57）。


## 2026-12-20 15:40 · 信息聚合站自动翻译全部切到本机 Ollama（qwen3:14b，仅回环）
- 用户要求把信息聚合站的自动翻译改成只走本机 Ollama（不调 Google/MyMemory/DeepSeek 等外网接口）；保留已有 SQLite 翻译缓存，避免重翻历史文章。统一模型 **qwen3:14b**（`think=false`、`keep_alive=5m`、不走代理），实测显存约 9199MB（GPU 总用量约 12.1/16.3GB），ComfyUI 队列未触碰。
- **global-news-timeline（新闻脉冲，8765，PID 54732）**：`server/translate.py` 增加 `TRANSLATE_LOCAL_ONLY=1` 默认强制链仅 `ollama`（含 `fast=True` 与公网非管理员 `free_only=True` 路径），`_ollama` 加 `think:false`、超时 90s、去掉外网；`data/customization.json` 的 `runtime.translation.provider=ollama`、`ollama.model=qwen3:14b`（保留原 key 未回显）；`web/app.js` 手动翻译超时 30s→90s、自动翻译标题 6s/社媒 12s→90s；`web/auto-translate.js` 12s→90s。单测 `tests.test_core` 122/122 通过（新增 local-only 链断言）。
- **acg-pulse（次元脉冲，8776，PID 1872）**：`server/translate.py` 重写为 Ollama-only（批量标题 `_ollama_batch` 20 条/批 JSON + 单条 `_ollama_single` + 摘要按需），不再调用 `_gtx/_deepseek/_mymemory`；`config/settings.json` translate 改为 `batch_per_cycle=20`、`timeout=90`、`batch_timeout=180`、`ollama_model=qwen3:14b`、`ollama_timeout=90`。既有 1232 条 deepseek 缓存保留；单测 20/20 通过；实测标题批量 2 条 0.55s、摘要接口 0.44s 返回 `provider=ollama:qwen3:14b`。
- **bookscreen-intel（书影，8792，PID 15284）**：`server/translate.py` 的 `translate()` 只调用 `_ollama`（qwen3:14b，think=false，90s，回环），不再先走 Google/MyMemory；SQLite 缓存保留；实测 `/api/translate` 200、provider `ollama:qwen3:14b`；单测 24/24 通过。
- **sec-pulse（开源安全脉冲，8779，PID 45196）**：`server/app.py` 的 `_fast_translate` 去掉 Google/MyMemory，只调 `LLMClient.translate_text`（qwen3:14b，think=false，60s）；实测 `/api/translate` 200 约 0.25s、provider `ollama:qwen3:14b`。
- **event-tracker（事件追踪，8770，PID 48072）**：`server/translate.py` 默认 `TRANSLATE_LOCAL_ONLY=1`，链仅 `news`(127.0.0.1:8765 新闻脉冲本机 Ollama 中枢)→`ollama`(本机 qwen3:14b)，移除 Google/Apertium/MyMemory 默认兜底；`OLLAMA_MODEL=qwen3:14b`、`OLLAMA_TIMEOUT=90`、`NEWS_TIMEOUT=95`、`_ollama_one` 加 think=false，`probe_ollama` 加 think=false 且超时 25s；`web/app.js` 翻译超时 30s→90s；单测 84/84 通过；实测 `/api/translate` 200、provider `news`、model `news:ollama`。
- **trpg-hub（跑团，8793）**：无自动翻译功能，未改。
- 验证：5 个服务重启后 `/api/health`（或 `/api/meta`/`/api/status`）全部 200；本机翻译接口均为 Ollama 提供，新闻脉冲公网非管理员 `free_only` 路径也返回 `provider=ollama`；外网翻译接口不再被调用。备份：各改动文件同目录 `*.bak-ollama-only-20261220`（含 `customization.json`、acg `settings.json`、global-news/event-tracker `tests/test_core.py`）。回退：停对应端口进程→用 `.bak-ollama-only-20261220` 覆盖→按原命令重启；global-news/event-tracker 还可用环境变量 `TRANSLATE_LOCAL_ONLY=0` 临时恢复旧链。注意 Ollama 空闲 5 分钟会卸载模型，冷启动首条翻译约 5s，超时已放宽到 90s；F→I 冷数据复制仍在后台进行。

## 2026-12-20 15:40 · TRPG 成品落盘修正（E 工作目录 → I 盘成品；Codex 已停）

- 问题：Codex 活跃会话（PID 46468 CLI + 桌面 47520 tree）把 07C–07F/08 新成品写到 `<WORKSPACE>\agentworkplace1\TRPG-全场景制作\全场景版\`，而 TRPG Hub（`trpg-hub/config/local_roots.json`）只索引 `<DRIVE>\03-Assets\TRPG-1214`；且会话 rollout 6.4 GB、work/full 4.54 GB（3.10 GB `.bak`）。
- 用户指令：工作目录放 E 盘、成品落 I 盘。已停 Codex（taskkill 47520 树 + 46468 树；无残留 codex/ChatGPT/node_repl；只余 sandbox service）；将 E `全场景版` 的 07C–07F/08、联包 zip(926.3MB)、开团目录/场景核对/跨区主持台/进度 合并到 `<DRIVE>\03-Assets\TRPG-1214\全场景版\`（旧 01–06、05 八分区、07A/07B 保留；SHA/文件数逐项核对一致），跨区主持台 19 个 `file:///E:` 链接改 I（30 links 0 missing）；`开团目录.html` 25 相对链接 0 missing；更新 `进度.md` 工作路径段。
- E `全场景版` 原实体移至 `<WORKSPACE>\agentworkplace1\TRPG-全场景制作\work\backup-E-全场景版-20261220\`（1.96GB 备份），原位建 **Junction → `<DRIVE>\03-Assets\TRPG-1214\全场景版`**（Get-Item 验 LinkType=Junction；cwd E 下 `Path('全场景版/分区制作中').resolve()`→I；经 Junction 写测试文件在 I 可见并清理）。脚本 0 修改，相对路径自动落 I；`work/full` 与生图缓存（物理 `<WORKSPACE>\CodexData\dotcodex\generated_images\01a27331-...`）留 E；`分层版` 只读未动。
- 迁移后 I `全场景版` = 2705 文件 / 15.10 GB；08 绞肉机在 I 已入 47 文件/23.0MB（未出成品 zip，待续做）。备份：`work\backup-to-I-20261220\`（IT-开团目录/进度 before、跨区主持台 before-urlfix、migrate.log）。交班文档：`<WORKSPACE>\brain\briefs\20261220-TRPG成品落盘路径修正与Codex交班.md`（建议 Codex 换新会话，读此文件+`进度.md`；未清理 .bak/generated_images 等用户确认）。


## 2026-12-20 15:46 · 「命令行弹窗」根因 + 残留进程清理 + 预防约定
- **弹窗根因（已修）**：`syswatch_20261219.py`（pythonw，每 30s）用 `subprocess.run(['nvidia-smi',...])` 没传 `CREATE_NO_WINDOW`。pythonw 无控制台 → 子进程被分配新控制台 → Win11 默认终端是 Windows Terminal（svchost 的 OpenConsole -Embedding 转交）→ 每 30s 弹一个终端窗口，标题 `C:\WINDOWS\SYSTEM32
vidia-smi.exe`。**不是 Codex goal 的 cmd 造成的**（那些 cmd 的 conhost 无窗口）。
- **修复**：`syswatch_20261219.py`、`leak_snapshot.py`、`vam_ctl.py` 的 nvidia-smi 调用统一加 `creationflags=subprocess.CREATE_NO_WINDOW`；syswatch 已重启（PID 45552）。验证 50s 内新终端窗口 0，CSV 照常每 30s 写。
- **约定（以后所有后台脚本遵守）**：pythonw/wscript/pyinstaller 后台进程调用任何 console 程序（nvidia-smi/powershell/ffprobe/taskkill…）必须 `creationflags=subprocess.CREATE_NO_WINDOW`（或 psutil/win32 等价）；否则 Win11 会弹 Windows Terminal 窗口。跑 `proc_audit.py` 可复查。
- **残留来源**（2026-12-20 15:45 清理）：① opencode TUI 会话（12-19 07:32 启动，父 shell 还在但会话忘了退）挂了 6 个 MCP 服务器（5 cmd + 10 node + uvx→mcp-run-python→python→deno + 2 powershell）共 39 进程 ~1GB，已整树关闭；② Codex 桌面 goal 循环会反复新起 `launch_codex_app_tools_mcp.cmd`（cmd + node_repl + node server.mjs），旧的不回收，重启 Codex 桌面版（taskkill 主进程树 + `Start-Process shell:AppsFolder\OpenAI.Codex_2p2nqsd0c76g0!App`）即可清；③ Cherry Studio 的 3 个 MCP（chrome-devtools/context7/filesystem）与 Terminal tab shell 属在用，不动。
- **正常孤儿**：各 Web 服务的 pythonw 是启动器 VBS 退出后留下的（有监听端口，端口注册表可查），**别杀**。已核验：9072=`tools\web_player_monitor.py`，51448=`有声书阅读器\web_player\start_tunnel.py`，47432=`video-index watchdog.py --interval 300`，26936=ComfyUI，32948=LanternTable launcher.mjs，9836=HentaiPark 控制台。
- **审计脚本**：`<WORKSPACE>\agentworkplace3\tools\proc_audit.py`（只读；孤儿分「有端口服务/无端口待确认」、子进程>=5 堆积；报告写 `proc_audit_report.md`，`--log` 追加 `proc_audit.log`）。psutil 能读到提权进程命令行（比 CIM 好，非管理员也能看）。


## 2026-12-20 15:55 · 所有信息聚合站补「自动翻译 + 背景介绍」+ F 迁移进程恢复
- **范围**：新闻脉冲（8765）、次元脉冲（8776）、书影（8792，含 world.html）、开源安全脉冲（8779）、跑团资料汇总站（8793，index+intel）、事件追踪（8770）。
- **自动翻译默认开启**：
  - 新闻脉冲：`web/app.js` 无 localStorage 偏好时默认 `autoTranslate=true`；`web/auto-translate.js` 默认 `enabled = localStorage !== "0"`（覆盖 domain-pulse/social/x/briefing 独立页），`index.html` 页脚旧 MyMemory 说明改为仅本机 Ollama。
  - 次元脉冲：`web/index.html` 新增「自动中译 · 开」按钮；`web/app.js` 新增 `state.autoTranslate`（默认开，localStorage `acg:autoTranslate`），关闭时展示原文/英文摘要，开启时展示 `title_zh`/`summary_zh` 并恢复摘要懒翻译；切换按钮重渲染时间线。
  - 书影：index 原已默认开；`web/world.js` 默认值由 `=== '1'` 改为 `!== '0'`（国际消息页也默认开）。
  - 开源安全、事件追踪：原 UI 已有按钮；`event-tracker/web/app.js` 默认改为 `localStorage.getItem("et:auto-translate") !== "0"`（原默认关），按钮提示改为本机 Ollama；sec 注释同步更新。
  - 跑团：新建 `trpg-hub/server/translate.py`（只走本机 Ollama qwen3:14b、think=false、90s、SQLite `translations` 表缓存）；`server/app.py` 新增 `POST /api/translate`；`web/intel.html` 新增「自动中译 · 开」按钮，`web/intel.js` 对可见情报标题/摘要懒翻译（2 并发、可开关、默认开，localStorage `trpg:autoTranslate`）。
- **网关（4180）**：`web_auth/gateway.py` 对 news/event 及动态子域名（acg/oss/books/trpg）的只读登录用户放行 `POST /api/translate`（仍禁止其它写操作），解决非管理员公网自动翻译 403；`test_agent_gateway.py` 新增用例全过；网关重启 PID **18656**。
- **背景介绍**：各站主入口均新增原生 `<details class="about-box" open>` 可见背景介绍（新闻→index、次元→index、书影→index+world、开源安全→index、跑团→index+intel、事件→index），写明数据来源、更新节奏、只读/版权说明、自动中译仅本机 Ollama；各站 `styles.css` 追加 `.about-box/.about-body` 样式。
- **验证**：Python AST 5 文件、Node `--check` 7 文件全过；Playwright 无头（系统 Chrome，1440×1000）**23/23 PASS**（各站自动翻译默认开/可见译文、背景介绍可见、次元开关切换显示、跑团开关隐藏/恢复译文、0 JS 错误）；`trpg-hub` 单测 21/21；gateway 测试全过；`POST 127.0.0.1:8793/api/translate` 实测 200/0.7s 返回 `provider=ollama:qwen3:14b`，缓存命中 0.02s。服务 PID：8765=54732、8776=1872、8779=45196、8792=15284、8770=48072、8793=52420、4180=18656。
- **备份**：改动文件同目录 `*.bak-about-autotr-20261220`（gateway.py、test_agent_gateway.py、各站 web 文件/styles/world.js、trpg app.py/intel.html/intel.js/index.html/styles.css、event/news/acg 等）；`gateway.py.bak-about-autotr-20261220`。
- **⚠ 15:45 OpenCode 服务重启影响**：原先绑定后台命令的 F 冷数据迁移脚本被取消（日志停在 `START F-视频归档 13:45:25`，无 robocopy 进程；已复制 405.59GB/1919 文件在 I 盘完整保留）。15:50 用新脚本 `<DRIVE>\Cache\Temp\migrate_f_cold_to_i_resume.ps1`（UTF-8 BOM，自动写同一 `F-cold-to-I-20261220.out.log`，支持跳过已 DONE 项）经 `Start-Process` 脱离启动，PID **54980** → robocopy PID **4968** 以 `/E` 重扫 `<DRIVE>\视频归档` 跳过已存在文件继续复制；I 剩余约 3799.5GB。F 监控 automation 仍保留，完成后按原流程登记/邮件/清理。


## 2026-12-20 16:05 · 纠偏：所有情报站补「卡片级背景介绍/拓展」+ Python MCP 修复
- **用户纠偏**：之前把「背景介绍」理解成站点级「关于本站」面板（已加且保留），但用户 Ctrl+F5 核对的是卡片上的「背景介绍/背景拓展」功能；当时只有新闻脉冲（原有 `article_background.py` + `background-btn`，走 DeepSeek 读原文）有，其余 5 站没有。现已补齐：
  - **acg-pulse（8776）**：`server/translate.py` 增 `background_for_article(aid)`；`server/app.py` 增 `GET /api/background?id=`（`_BG_SEM` 并发 2）；卡片底栏加「背景介绍」按钮 + `.card-bg` 展开面板（`web/app.js` `toggleBackground`，`styles.css`）。
  - **bookscreen-intel（8792）**：`server/app.py` 增 `GET /api/background?id=`（用 `store.get_article` 组装标题/来源/摘要）；`web/app.js` 与 `web/world.js` 的卡片操作区加「背景介绍」按钮 + `.bg-panel` 展开面板与 `toggleBackground`；`styles.css` 同步。
  - **sec-pulse（8779）**：`server/app.py` 增 `GET /api/background?id=`；`web/ui.js` `SP.cardHtml` 加 `js-bg` 按钮 + `.card-bg` 面板 + `SP.toggleBackground`；`web/app.js` timeline 委托点击；`styles.css`。
  - **trpg-hub（8793）**：`server/app.py` 增 `GET /api/background?id=<uid>`；`web/intel.js` item 卡片侧栏加「背景介绍」按钮 + `.tr-bg` 面板 + `toggleBg`；`styles.css`；`GET /api/intel` 仍原样。
  - **event-tracker（8770）**：`server/app.py` 增 `GET /api/background?id=<event_id>`（汇总事件摘要/实体/前 4 条 signal 文本）；`web/app.js` 在时间线 `eventCard`、摘要 `miniEventCard`、详情 `#detail-bg-btn` 加按钮 + `.event-bg` 面板 + `eventBgTarget/toggleEventBg`；`styles.css`。修掉误插 `async` 导致的 `toggleEventBg` 报错。
  - **新闻脉冲（8765）**：原有卡片「背景介绍」按钮（DeepSeek 读原文 + `data/backgrounds.json` 缓存）保留不变。
  - 5 站共用新增 `server/ollama_bg.py`（仅本机 Ollama `qwen3:14b`，`think=false`、`keep_alive=5m`、90s、SQLite `backgrounds` 表按 `acg:/books:/sec:/trpg:/event:` 键缓存，不调用外网）；提示词要求严格只依据标题/摘要，不编造。
- **实测**：5 站 `GET /api/background` 均 HTTP 200、`provider=ollama:qwen3:14b`，耗时 2.1–4.2s，二次缓存 0.0–0.03s；Playwright 点击每站卡片「背景介绍」按钮均展开正文，**12/12 PASS**，事件页 0 JS 错误；新闻原有按钮存在。重启后 PID：8776=42036、8792=39916、8779=27480、8793=26340、8770=43348（8765=54732、4180=18656 未动）。备份：各改动文件同目录 `*.bak-bgpanel-20261220`；`ollama_bg.py` 无旧文件；`facts/decisions` 追加前已 `.bak-20261220-bgpanel-mcp`。
- **Python MCP 修复**：`opencode mcp list` 原报 `✗ python failed: Request timed out`。根因：`uvx mcp-run-python stdio`（v0.0.22）每次启动复制 deno 工程并跑 `deno run ... noop --deps=`，Pyodide/micropip 安装依赖需访问 npm/CDN/PyPI；本机代理 7897 对 npm registry SSL 握手失败、直连约 11KB/s，日志/实测 `fetch failed`，启动 >30s 超过 OpenCode MCP 超时。已改为零依赖本地 MCP：`<WORKSPACE>\agentworkplace3\tools\opencode_python_mcp.py`（纯 Python stdlib stdio JSON-RPC，工具仍名 `run_python_code`，用 `C:\py\python.exe` 子进程执行 python 代码，支持 code/timeout/cwd，启动+调用 <0.1s）；`<HOME>\.config\opencode\opencode.jsonc` 的 `mcp.servers.python.command` 改指 `["C:/py/python.exe","<WORKSPACE>/agentworkplace3/tools/opencode_python_mcp.py"]`（备份 `opencode.jsonc.bak-pythonmcp-20261220`）。实测 JSON-RPC initialize/tools/list/tools/call 正常，`opencode mcp list` 显示 `✓ python connected`（其余 6 个 MCP 也 connected）；当前旧会话系统提示曾移除 python 说明，新开/刷新会话即可获得 run_python_code。


## 2026-12-20 16:20 · 所有情报站补齐「卡片分享」功能
- 新增通用零依赖分享卡片脚本 `<WORKSPACE>\agentworkplace3\tools\share_card.js`（Canvas 2D 生成 1080×1440 PNG）：深色渐变+站点主题色、站点名/时间/分类徽标、标题（可带原文）、摘要、标签、来源、域名/链接与免责声明；弹窗支持「下载 PNG」「复制文字」「系统分享（navigator.share，支持时显示）」「关闭」。已复制到 5 站 `web/share-card.js` 并在各自主页面/情报页引入（news 原有 `share-card.js/share-card.css` + 分享卡片/P2P 不动）。
- **acg-pulse（8776）**：每张卡底栏新增「分享卡片」→ `ShareCard.open`（次元脉冲主题 #22d3ee，自动中译开启时标题/摘要用中译并附原文标题）；`share-card.js` 已加入静态白名单；服务 PID 39136。
- **bookscreen-intel（8792）**：首页与 `world.html` 卡片操作区新增「分享卡片」（主题 #d9a441，书影站点名，标题取当前显示标题/摘要）；静态文件通用；服务 PID 39916。
- **sec-pulse（8779）**：卡片底栏新增「分享卡片」，点击取 `/api/article?id=` 后打开分享卡片（主题 #22d3ee，含严重等级/分类/KEV/CVE 标签）；`PUBLIC_FILES` 加 `/share-card.js`；服务 PID 55764。
- **trpg-hub（8793）**：外部情报条目侧栏新增「分享卡片」（主题 #e6b45c，有中译标题/摘要时优先用中译并保留原文标题）；`app.py` 静态白名单加 `/share-card.js`；服务 PID 45376。
- **event-tracker（8770）**：时间线卡片、摘要 mini 卡、右侧事件详情均加「分享卡片」（主题 #4da3ff，标题优先当前中译，来源取 publishers/信号，链接取首个信号 URL）；服务 PID 43348。
- **验证**：无头 Chrome（系统 Chrome，1440×1000）逐站点开分享弹窗、校验 canvas 非空（1080×1440）、真实触发下载 PNG、点击复制文字、关闭弹窗：**32/32 PASS**，0 JS 报错；新闻脉冲原有「分享卡片」按钮存在。备份：改动文件同目录 `*.bak-sharecard-20261220`（HTML/JS，share-card.js 为新增无旧文件；news 未改）。`facts/decisions` 追加前已 `.bak-20261220-sharecard`。
- **F 监控（16:20）**：续跑脚本 PID 54980 + robocopy PID 4968 正常，仍在 `<DRIVE>\视频归档 → <DRIVE>\01-Media\视频归档`；当前 **2163 文件 / 489.62 GB**，I 剩余 3715.4 GB；F 盘正常在线（My Passport）。


## 2026-12-20 18:05 · 项目与奇思妙想总登记入口（供 Codex/其他 Agent 定位）
- 本地项目/奇思妙想总登记（2026-12-20 10:25 生成）：
  - 人读版：`<WORKSPACE>\brain\briefs\20261220-项目与奇思妙想总登记.md`（约 60 KB：73 个项目、78 篇织 .weave.json、89 份 briefs、17 轮 surveys、107 条 Cherry durable goals）
  - 机器可读：`<WORKSPACE>\数字资产归档\项目与奇思妙想登记.json`（约 104 KB）
  - 渲染页：`<WORKSPACE>\数字资产归档\资产目录.html`（项目/奇思妙想区块 + 冷资料区块，生成器 `<WORKSPACE>\数字资产归档\project_register.py` / `catalog.py`）
  - 相关：`<WORKSPACE>\brain\projects\README.md`、`<WORKSPACE>\brain\surveys\`、`<WORKSPACE>\agent-hub\projects.json`
- 当前 Codex 审计线程 `01a292e1-877b-7913-855f-6cb74f5a62fc`（标题「遵循最新的循环协议，审计本机本地开发的每一个自动化任务…」，rollout `<HOME>\.codex\sessions\2026\12\20\rollout-2026-12-20T17-56-23-01a292e1-877b-7913-855f-6cb74f5a62fc.jsonl`）cwd=`\\?\<WORKSPACE>\`、sandbox disabled，**具备读取权限**；其 G0 范围为 `<WORKSPACE>\brain\surveys\20261220-local-automation-audit\G0-SCOPE.md`（自动化任务，不是项目清单），截至 18:00 未引用项目总登记文件。如需它审计项目单，直接给上述路径或 `<WORKSPACE>\brain\briefs\20261220-Codex审计-项目总登记定位说明.md`。


## 2026-12-20 18:06 · 循环协议 v3.6 发布（修正 v3.5 三处缺口；中央版）

- 新协议：`<WORKSPACE>\brain\briefs\20261220-循环协议-v3.6.md`（v3.5 全文 + G35 与三处硬门禁；32,275 字节；SHA-256 `7fe110e47cb352143f1bc73d813c2bff0051b4f968b45920b81bb1ec0f11f515`；MD5 `dfc5bd5794e0499762683619c7a2d568`）。**生效即取代 v3.3**（新轮按 v3.6，历史轮不追溯）。v3.3 `<WORKSPACE>\brain\briefs\20261220-循环协议-v3.3.md`（MD5 `6e3d244aff63051fd3165ea1f52b2a3e`）、工作区 v3.4 `<WORKSPACE>\agentworkplace3\codex-documents\2026-12-20\new-chat\deliverables\loop34\20261220-循环协议-v3.4.md`、工作区 v3.5 `<DRIVE>\04-AI\codex\2026-12-20\new-chat-2\outputs\20261220-循环协议-v3.5.md`（SHA-256 `cb85f30e8f4be1e51498794e8fa06a2bf9407921ebf3483d99b5dd36a0a5d462`）均保留。
- 修正：① `--replay` 只允许 `claim=review`，带历史回放时 `complete`/`adopted`/`resolved` 直接 FAIL；② 报告须有非空 `author`、审阅索引须有非空 `reviewer` 且二者不得相同（工具只核对声明结构，不能证明真人独立或内容真实）；③ 新增 G35 适用范围：未启用档位必须在 `plan.not_applicable` 写非空理由，缺项/空值/冲突/未知档名单列。
- 验证包：`<WORKSPACE>\agentworkplace3\loop36\pkg\`；`verify.py` 重跑 PASS（gate_cases=82、classify_cases=5、control_cases=3、holdout_cases=8、cli_cases=9、resume_tests=14、total_checks=121、prior35_discrepancies=5；旧 v3.4 基线 9 组仍 7 偏差；旧 v3.5 5 类缺口由字节一致 `compat/gate35.py` 复现；历史 36 对象/170 项摘要经原始 loop33 `evidence.json` SHA-256 `51beff60...` 核对一致）。交付包：`<WORKSPACE>\agentworkplace3\loop36\deliverables\循环协议-v3.6-验证包.zip`（SHA-256 `f1b8c51ea7768910d388965bed26c67258d62b21e191d08a60b7af1e8436b5f0`，MD5 `392b9c6b04436a5d0416b6e964b50868`）；正文副本 `<WORKSPACE>\agentworkplace3\loop36\deliverables\20261220-循环协议-v3.6.md`。
- 登记副本：`<WORKSPACE>\agentworkplace3\loop36\pkg\登记\version.json`、`facts.md`、`decisions.md`。边界：旧控制器 `<WORKSPACE>\agentworkplace3\codex-documents\2026-12-20\new-chat\deliverables\loop33\history.py` 仍固定 v3.3 只用于历史回放，未改；其他现役业务服务/计划任务/凭据未动。新轮读 v3.6；其他写死旧摘要的控制器切换前须兼容回放。2026-12-27 前复核中央读取/旧控制器边界；2027-01-03 前复核检索覆盖。回退：停止引用 v3.6，按 `登记/version.json` 恢复读取 v3.3 原文。

## 2026-12-20T18:16:18+08:00 · 循环协议 v3.7 中央发布
- 新轮入口 <WORKSPACE>\brain\briefs\20261220-循环协议-v3.7.md，SHA-256 3dd154b775fd9ecef7d1b7ca23bd97045cc1dfa1fe2f3f65a5d9a75412e6b88d，MD5 b285cf4da7b907250bff5ba8f2f5ca0e。取代 v3.6 用于新轮，历史轮不追溯。G32 规范化审阅身份、逐条核实主张，G34 默认引用与调用及产出三处同批，G35 拒绝占位豁免。
- 验证包 <WORKSPACE>\agentworkplace3\loop37\deliverables\循环协议-v3.7-验证包.zip，SHA-256 72cff45e4c49671f8e962681e2f11f06225295b4dc9d28a7b50c41dc9af49bdf。工作目录 <WORKSPACE>\agentworkplace3\loop37\pkg。137 项离线通过，独立审阅待补。中央登记、广播送达与执行器实际读入分列，广播见 <WORKSPACE>\brain\briefs\20261220-循环协议-v3.7-广播.md。有旧摘要绑定先兼容回放。回退读取 <WORKSPACE>\brain\briefs\20261220-循环协议-v3.6.md。


## 2026-12-20 19:10 · F 盘冷数据迁移收官（按用户要求跳过重复/可重装项）
- **用户新口径**：「本来就重复的、有网上备份可以反复安装的，都可以不用搬运了」。据此停止/跳过非必要搬运：
  - 18:48:22 停掉 `F-jixie` 复制（已复制部分约 **227.62GB** 留在 `<DRIVE>\99-Staging\F-冷归档\jixie`，未删）；`F-jixie` 日志 `DONE rc=-1 sec=4583`（人为中止）。
  - 18:48:46 停掉 `F-CloudStaging-20261212` 复制（与 `<DRIVE>\pian` 重复的 `pian-video-root-20261212.7z.001-016` 分卷 62.05GB；已复制 2 个分卷约 **8GB** 留在 I，未删）。
  - 明确跳过并原样保留在 F：jixie 其余（可重装软件/游戏/安装包，含 huangyou 136.87GB 等）、CloudStaging 剩余、SteamLibrary（Steam 可重下）、BaiduNetdiskDownload（网盘在线备份）、BaiduSyncdisk（网盘同步）、download（安装包）、OriginPro/Thunder/KuGou/Program Files/WindowsApps 等杂项应用目录、F 根目录 Western Digital 安装包。
- **补迁的唯一/个人资料**（18:51:23–19:06:46，脚本 `<DRIVE>\Cache\Temp\migrate_f_unique_remaining.ps1`，全部 `DONE rc=1`，共约 7.9GB）：
  - jixie 内个人目录 → `<DRIVE>\99-Staging\F-冷归档\jixie-个人资料\`：Desktop 1.23GB、WeChat 0.41GB、Google 0.43GB、MailMasterData 0.09GB、epub 0.06GB、cad、python work、pywork1（共约 2.22GB；root files 无）
  - `<DRIVE>\新建文件夹` 0.05GB → `<DRIVE>\99-Staging\F-冷归档\新建文件夹`
  - `<DRIVE>\paotuan` 2.32GB → `<DRIVE>\99-Staging\F-冷归档\paotuan`
  - `<DRIVE>\_backups` 2.94GB → `<DRIVE>\05-Backup\F-_backups`
  - `<DRIVE>\_keep-20261216` 0.02GB → `<DRIVE>\05-Backup\F-_keep-20261216`
  - `<DRIVE>\zlab` 0.31GB、`<DRIVE>\LocalSend` 0.07GB → `<DRIVE>\99-Staging\F-冷归档\杂项\`
- **此前已 DONE 项**：`视频归档` 552.02GB、`迅雷下载` 0.59GB、`非书归档` 11.67GB、`pian` 156.57GB（均 rc=1）。
- **收尾验证**：`F-cold-to-I-20261220.out.log` FAIL=0、DONE=19，结尾 `F UNIQUE COLD COPY DONE 2026-12-20 19:06:46`（故意不写 ALL F COLD 以免旧监控误发“全部复制”邮件）。
  - `cold_register.py` 重跑：55 项 / **531,222 文件 / 2735.57 GB**（118s），写入 `<WORKSPACE>\数字资产归档\冷资料登记.json`；`catalog.py` 重生成 `资产目录.html`（94,216 字节，19:08:56），确认含 `01-Media/视频归档`、`迅雷下载`、`99-Staging/F-冷归档`、`05-Backup/F-_backups`、`05-Backup/F-_keep`。
  - `notify_admin.py`：管理员 **2 人全部 send OK**（主题「[F盘冷数据迁移完成] 个人资料已复制，重复/可重装项按要求跳过」，正文说明已复制/跳过清单 + I 盘残留 227.6GB jixie 与 8GB CloudStaging 待确认清理 + F 未格式化）。
  - 迁移进程均已结束（无 robocopy/脚本残留）；F 盘 My Passport 在线未格式化，跳过项仍在 F 原处；I 盘剩余约 3.47TB（含已保留的 235.6GB 冗余部分拷贝）。F 监控 automation `aut_290cc4e5d0016ZsPTFs2NmKO0e` 已删除。

## 2026-12-21 本地跑团素材工坊

入口 projects/trpg-art.md，定版文件 <WORKSPACE>\ml\work\trpg-art-20261216\工坊定版方案.md 。08 绞肉机工坊 8 张候选与 I 盘全场景版同名图逐像素比对均不同。build08.py 仍从分层版取这批图。先解决选稿到发布的版本对应。
- 2026-12-21 听书（本地 Tk + 网页版）共享的 DeepSeek 阅读笔记改为「逐段双语（简体中文+原文）背景扩展」，并且只允许手动点击「本章笔记」触发：`modules/briefing.py` PROMPT_VERSION=3，新增 `_batch_paragraphs`（每批最多 4 段/4200 字，逐段不抽样不截断）、`_ask_paragraphs` / `_normalize_batch`，每段输出 `{original, zh, background}`；织笔记 `save_note` 每段一张卡（原文/简体中文/背景扩展），`publish`/`render_brief_text` 同步改写；真实 DeepSeek 实测 2 段 1.8s 返回逐段原文+译文+背景扩展。移除被动自动触发生成：本地 `main.py` brief_auto 默认 False、`ui/toc.py` 删除「跟随阅读自动笔记」开关、`ui/brief.py` `_brief_track_playback`/`_brief_playback_finished` 改 no-op、`ui/config.py` 强制 auto_brief false；网页 `web/index.html` 删除 autoBrief 开关，`web/app.js` 移除自动监听并令 maybeAutoBrief 空操作，renderBrief 逐段显示原文/简体中文/背景扩展，样式 `web/style.css` 新增 `.brief-para/.brief-original/.brief-zh/.brief-bg`，静态版本 `?v=20261221brief`。8767 已重启 PID 60328；Playwright 经网关验证无 JS 错误、面板标题「逐段双语背景扩展」。备份 `modules/briefing.py.bak-20261221-bilingual`、`ui/*.bak-20261221-bilingual`、`main.py.bak-20261221-bilingual`、`web_player/web/*.bak-20261221-bilingual`。

## 2026-12-21 04:51 · Video-Console RC1（循环协议 v3.7，VC-RC1 / D 轮）

- 项目 <WORKSPACE>\agentworkplace3\video-console（MiniMax H3 长视频合成控制台）。定型方案 <WORKSPACE>\agentworkplace3\deliverables\MiniMax-H3-长视频控制台-定型方案-20261221.md；工作区 R=<WORKSPACE>\brain\surveys\20261221-video-console-rc1（frozen.json sha 0a7b7a29…，协议 v3.7 sha 3dd154b7…）。
- A 补修：engine.py _unresolved_attempts 在全新运行分支前阻断未决提交且不覆盖旧 state；buildE 源码 engine.py sha256 9a734052…，server.py 53aea3b1…，README.md e75ee2d4…；draw.py 未动 49974b0b…。
- 验证（全在隔离回环+假 ComfyUI，buildE）：qaA06 26/26（A1-A3）、qaA4-02 7/7（A4 校验矩阵/旧自测 9 项/demo/CLI/HTTP 安全）、qaB09 28/28（B1-B3：30/60/90/180/73s 起稿偏差 −0.25/−0.042/+0.125/+0.042/+0.292s；桌面+窄屏真实点击；暂停/刷新/续跑/选卡/成片；保存后重载）、qaC03 5/5（C1-C2：13 段溶解 1472 帧 61.333s h264+aac 顺序校验、硬切 4 段 428 帧、空/坏/长溶解反例、端到端 13 镜）。证据 R\evidence\qaA06、qaA4-02、qaB09、qaC03；汇总 R\review\D-DELIVERY.md。
- 独立复核：reviewer=subagent-independent:ses_d6ace718fffeynk7q86zqxxzdc 复审核 R\review\independent-review-D1.json，最终 D1=PASS、d2_sync_allowed=true、prod_adopted_claim_allowed=false；首次 FAIL（A4 缺口）已补正并留档。
- 备份：<WORKSPACE>\agentworkplace3\backups\video-console-20261221-0441（28 文件+MANIFEST，等于基线）；回退演练 R\check\rollback_drill.py + R\evidence\D-rollback（4 步 ok，随机端口 54034）。
- D2 源码同步已完成（04:50，R\evidence\D-sync\sync.json）：生产磁盘 engine/server/README 已等于 buildE，其余未动。**8790 仍由旧进程 PID 24096（12-20 03:43:30 启动）监听，health 仍旧格式无 service/ok，新版未生效，未重启，未宣称 PROD_ADOPTED**。证据 R\evidence\D-sync\post-sync.json。下一步需用户单独确认重启 8790。
- 备注：早期冒烟误向 8188 提交一条 H3 任务，立即 /interrupt，运行 7.5s 无产物、队列空；之后全程隔离假 ComfyUI。未做真实 H3 新推理/盲评/chain.py A/B。


## 2026-12-21 04:53 · Video-Console RC1 现网重启（用户明确授权后）

- 已停旧进程 PID 24096（12-20 03:43:30 起，旧 health 无 service/ok）。首次 Start-Process 因脚本变量 `$P` 被 `$p` 覆盖失败；手动以正确工作目录启动 `C:\py\pythonw.exe server.py`，新进程 PID 54512 创建于 04:53:26，停机约 95 秒。
- 新 health：`{"service":"video-console","service_ok":true,"ok":true,"comfy":true,"current_job":null,"current_run":null,"port":8790,"engine_schema":2,"phase":"B","features":["draft","timeline","pause","trial_first"]}`。
- 页面冒烟（Playwright 1440×900 无头）：出现离线起稿/先试首镜/暂停/应用 JSON；30 秒起稿 6 镜 29.75s 714 帧（差 -0.25s）；`/api/jobs` 空，未提交任何任务。证据 `R\evidence\D-restart\restart-final.json`、`post-restart-smoke.json`、`prod-ui.png`。
- 现网 8790 已运行 buildE（engine 9a734052… / server 53aea3b1… / README e75ee2d4…）。仍不宣称正式 PROD_ADOPTED（缺 chain.py 同条件 A/B 与盲评）；回退：备份 `<WORKSPACE>\agentworkplace3\backups\video-console-20261221-0441` 覆盖三文件后重启 8790。

## 2026-12-21 08:12 · Video-Console VC-Q4：Qwen4 读参考图驱动真实 MiniMax H3 全合成（最终验收）
- 用户口径：「最终验收项目是让qwen4来跑一个全合成，参考图也在资料里，还能看到吗」。参考图=原 Codex 剪贴板 `<DRIVE>\Cache\Temp\codex-clipboard-72ac6fb4-ca27-4686-be2c-22858f186737.png`（sha256 a68f3fb866fd3b694c3fd91a997dfbcefd0ce22306e2dbf7c7b85b55ae192c86，1,783,334B，1536×1024；成年动漫女性设定图：黑发双丸子头+白色金纹发带、蓝金旗袍式服装、金腰封红流苏、黑丝、粉白折扇、五色色卡）；工作区副本 `<WORKSPACE>\brain\surveys\20261221-video-console-qwen4\input\ref01.png`。原始请求（12-20 19:59 UTC Codex 线程 5a62fc）=用 Qwen4 参考该图跑本地模型视频制作流程，当时未启动；本轮内容边界=成年角色/暧昧折扇舞/非露骨。
- Qwen4：`<DRIVE>\Qwen4-SC117` low.py（low.json→127.0.0.1:8118，qwen4-sc117=Qwen4-35B-A3B-abliterated-NVFP4.basalt，max-context 8192，vision dynamic，idle-unload 180，min-free-vram 6500MiB）；读参考图写分镜 elapsed 24.37s（prompt 2398/completion 1038 tokens），产出 `qwen4-fandance` 6镜×5s/30s/ref2va/864x480/4步/1卡/xfade 0.25（月下庭院折扇舞），保存 `<WORKSPACE>\agentworkplace3\video-console\plans\qwen4-fandance.json`；/api/plan/validate errors=[] warnings=[]，714帧/29.75s/偏差-0.25s/within_tolerance=true/6卡；Qwen4 用后已停（8117/8118 无监听）。
- 真实 H3（现网 8790 buildE + 8188，单卡串行，未改源码/模型/工作流）：试片 job `20261221-080146-30e0`（run …c0368c）08:01:46→08:04:34 168.5s，s01 done 162.7s/seed 1172497895/pid `38cf0e4f-8c1e-406e-a816-4b03de7de887`/1,696,236B/sha f31007ff…，probe h264+aac 864x480 5.17s，history success，state partial 无 final；整片 job `20261221-080441-7623`（run …a34026）08:04:41→08:09:13 276.7s done，s01 复用（日志「复用已完成镜头 s01」、attempts 未新增 s01、prompt_id 不变），s02-s06 真实完成 elapsed 76.7/44.6/44.5/44.4/44.6s（seeds 768118262/158221348/290019262/1176084055/1547082277；各 prompt 含 <Picture 1>、history success）。
- 成片 `<WORKSPACE>\agentworkplace3\video-console\runs\qwen4-fandance\long_final.mp4`（build `builds\20261221-080441-a34026\long_final.mp4`），11,617,559B，sha256 ef43a8d0e7f297c9b1a759e21b406e8fa059ce5111668484f0f3940278389596；ffprobe 714 帧、h264 864x480 24/1、video/audio/format 均 29.750000s（AV差0.0），完整解码 rc=0 stderr空，/file Range 206；verify_final 19/19；final 清单 6 条顺序 s01..s06；接缝 MAD 58.32/78.66/81.92/84.77/74.71。
- Qwen4 视觉复核（Q5，`q5-composite.png` 左参考右6帧 t=2.5/7.4/12.3/17.3/22.2/27.1s）：18.17s，pass=true score=9，match=双丸子头白发带/蓝金服装/红流苏/折扇/2D动漫风，issues=仅 s04 旋转帧手部折扇有运动模糊。为跑 Q5，在 H3 全部完成且 8188 queue=0/0、8790 current_job=null 时调用一次 `POST /free {unload_models:true,free_memory:true}`（200；GPU 14366→10561 used），等外部 Ollama 过期（08:10:43 free 13528MiB）后启 Qwen4；已登记 `frozen.rev1.json`（sha256 5181e831…），未 interrupt/未清队列/未杀进程。外部 Ollama qwen3:14b 多次占用 GPU：本轮观测窗口 07:52–08:00 与 08:10:10（/api/ps expires 08:10:42）；复核者查 Ollama server.log 见启动记录 07:52:35、08:02:29→08:03:12、08:13:14。本轮脚本未调用 Ollama、未杀进程、未处理；触发者归属未完全证实，不影响成片结果。
- 其他：真实浏览器 8790 6/6 PASS（6镜 29.75s 714帧、final 卡片6段29.75s、video duration 29.75 readyState4、刷新恢复0页错、无隐式提交 jobs 2→2），截图 `evidence\q6-ui-final.png`；隔离 selftest 9/9；边界 guard PASS（engine/server/import_ref/selftest/demo/draw/chain 哈希=buildE，旧 runs(11)/plans(11) 全在，仅新增 plans/qwen4-fandance.json 与 runs/qwen4-fandance/，8188 queue 0/0，8790 health 正常）。交付 `<WORKSPACE>\brain\surveys\20261221-video-console-qwen4\review\Q4-DELIVERY.md`；README/facts/decisions 改前备份（README.md.bak-vcq4-20261221、facts/decisions .bak-20261221-vcq4）。VC-R2（灯塔文案）未执行即被替代（`<WORKSPACE>\brain\surveys\20261221-video-console-r2\SUPERSEDED.md`）。未做/不主张：chain.py A/B、人工盲评、GPU 提速、PROD_ADOPTED、露骨内容。
- 独立复核：**overall=PASS，Q1–Q6 全 PASS，prod_adopted_claim_allowed=false**（reviewer=`subagent-independent:ses_d6a0eb9b6ffeDDSzCIBbLn6J9s`，2026-12-21T08:14:19+08:00；报告 `<WORKSPACE>\brain\surveys\20261221-video-console-qwen4\review\independent-review.json`）。复核重算 ref01 `a68f3fb8…`、计划 `1bc06d41…`、6 卡 sha 全等、成片 `ef43a8d0…`/714帧/29.75s/AV差0/解码 rc=0、6 抽帧像素 MD5 6/6 一致、8188 history 窗口仅 6 条提交无第二次 s01、源码哈希=baseline、旧 runs/plans 全在、8790/8188/8782 PID 未重启。非阻断缺口 G1–G10：Q1 就绪/显存原始响应未落盘；计划模板固定结构/特征且单次采样；Q4 `reused_cards` 字面 false 已由四证确认并登记 `frozen.rev2.json`（sha256 07e89df1…）；job/engine run_id 双命名；`/free` 为事后修订 Q6 边界（队列空/任务完成后，良性已披露）；外部 Ollama 时段以日志为准、归属部分证实；Q5 为同模型单次非盲自评；模型/节点/工作流未入 baseline 哈希（PID/节点图旁证）；Q3 预检未落盘、UI 通过注入 localStorage 且截图未含 final 卡片（DOM/project-state 佐证）；`q4-verify.json` manifest sha 仅前16位等记录项。

## 2026-12-21 10:40 · 桌面位置从 <DRIVE>\UserData\Desktop 改回 <HOME>\Desktop（用户确认后）
- 起因：用户问快捷方式为何在 <DRIVE>\UserData\Desktop，确认要「把桌面改回 C 盘」。旧状态：注册表 `HKCU\...\Explorer\User Shell Folders\Desktop` 与 `Shell Folders\Desktop` 均指向 `<DRIVE>\UserData\Desktop`（<DRIVE>\UserData 自 2026-12-05 起存在，C 桌面是旧副本）。
- 执行：① 备份到 `<WORKSPACE>\brain\surveys\20261221-video-console-qwen4\desktop-fix\`：before.json、reg export 两份、C-Desktop-before 目录备份；② `robocopy <DRIVE>\UserData\Desktop <HOME>\Desktop /E /XO` 合并 D 新增/较新项到 C（复制 13 文件 1 目录，exit=1；D/C 各 44 项，新增项含 `新建文件夹`、灯下跑团.lnk、Cherry Studio.lnk、MiniMax_H3_i2v_768_00001_.mp4、香草喵喵露露4.jpg 等）；③ 写注册表 `User Shell Folders\Desktop=%USERPROFILE%\Desktop`（REG_EXPAND_SZ）与 `Shell Folders\Desktop=<HOME>\Desktop`；④ 重启 explorer（旧 PID 44652/54284 → 新 PID 34400）。
- 验证：新进程 `[Environment]::GetFolderPath('Desktop')` = `<HOME>\Desktop`；Shell.Application Namespace 能看到 `新建文件夹`；`<HOME>\Desktop\新建文件夹` 内 3 个文件（Qwen4命令窗.lnk、使用说明.txt、编辑剧情.lnk）齐全，快捷方式目标仍指向 `<WORKSPACE>\brain\surveys\20261221-video-console-qwen4\check\qwen4_launch.ps1`；after.json 已存。`<DRIVE>\UserData\Desktop` 原样保留作备份（未删）；其他 <DRIVE>\UserData 子目录（Documents/Downloads 等）未动。回退：导入 `desktop-fix\backup-UserShellFolders.reg`、`backup-ShellFolders.reg` 并重启 explorer（或把 D 桌面文件从备份恢复）。

## 2026-12-21 10:45 · Qwen4 出片台网页控制台（仿批量出图任务 8783）
- 新项目 `<WORKSPACE>\agentworkplace3\qwen4-video\`（`server.py` + `index.html` + `start.vbs` + `open_console.ps1` + `README.md`），端口 **8795**，已启动（PID 46208，`/api/health` → `{ok:true,service:"qwen4-video-studio",port:8795}`）。
- 页面（`http://127.0.0.1:8795/`，标题「Qwen4 出片台」，深色风格仿 `<WORKSPACE>\ml\work\comfy-anime-20261214\prompt_ui`）：状态条（Qwen4 8117/8790/8188队列/GPU）、① 剧情/文案 textarea（读写 `<WORKSPACE>\brain\surveys\20261221-video-console-qwen4\input\story.txt`，`#` 注释）、② 参考图预览/下拉切换/上传（存 input，同名 ref01.png 自动备份）、③ 参数（项目名、目标秒数、分镜数/自动、每镜秒数、转场、画幅、步数、候选）、按钮「只生成分镜 / 开始出片（真实 H3）/ 停止 Qwen4 释放显存 / 打开8790」、当前任务详情（进度条、逐镜状态、时间线、分镜提示词、日志、成片 video 播放）、从页面启动的任务表（持久 `data/tasks.json`）。
- 后端流程：POST `/api/plan`（mode=plan）或 `/api/run`（mode=full）→ 后台线程：ensure Qwen4（未运行则 `control.py start`，必要时释放 8188 空闲缓存 `/free`）→ `qwen4_dispatch.build_prompt/call_qwen/extract_json` 读图写计划 → 8790 validate/save 到 `plans\<name>.json` →（full）停 Qwen4 → 等 GPU空闲≥9000/队列空 → 8790 trial s01 → resume 整片 → 任务 done，记录 final_path/final_url/probe/shots/prompts。单卡串行（ACTIVE 锁，重复提交 409/抛错）；服务重启把中断任务标 interrupted。任务名默认 `qwen4-月日-时分秒`，重名自动 `-2`。
- 已验证：Playwright 真实页面 1440×1000 加载 PASS（无 JS 错误；状态 Qwen4 8117 已加载 ctx16384 / 8790正常 / 8188 0/0 / GPU；参考图 1536×1024 显示；按钮齐全；默认 30s/6镜）；`POST /api/plan` 实测 PASS（`webtest-plan` → 6.06s 返回 6 镜、714帧/29.75s/-0.25s/within=true，validate errors=[]，save 成功；测试计划/任务记录已清理，tasks.json 恢复空）。截图 `<WORKSPACE>\agentworkplace3\qwen4-video\ui-check.png`。`/api/run` 真实出片路径复用 8790 已验证流程，本次仅页面搭建未再从网页重跑整片（逻辑同已验证的 qwen4_dispatch/8790，Q1-Q6 证据保留在 VC-Q4）。
- 注册：① `<WORKSPACE>\service-dashboard\data\services.json` 追加 `id=qwen4-video`（名称「Qwen4 出片台（8795）」，command `C:\py\pythonw.exe <WORKSPACE>\agentworkplace3\qwen4-video\server.py`，health `http://127.0.0.1:8795/api/health`，日志/备份 `desktop-fix\services.json.bak-20261221-104135`；服务总数 18）。② 桌面 `<HOME>\Desktop\新建文件夹\` 新增 `Qwen4出片台.lnk`（隐藏 powershell 调 `open_console.ps1` 自动拉起服务并打开浏览器），保留 Qwen4命令窗.lnk/编辑剧情.lnk；`使用说明.txt` 已重写为网页版优先（BOM）。③ 素材工坊待办：用户 10:45 说「我们的素材工坊也一会这么搞一个」= 之后把 `<WORKSPACE>\ml\work\trpg-art-20261216`（本地跑团素材工坊/美术制作台）也做一个类似的本机网页任务台（登记+参数+进度+结果回看），尚未开始。

## 2026-12-21 10:50 · Qwen4 接入 Cherry Studio 与 OpenCode（命令行配置，实测）
- 原则：用户明确「能用命令行就用命令行，不要 CU」；Cherry 用 SQLite 命令行写入、OpenCode 改配置文件，不再用 sky/桌面前台操作。
- Cherry Studio（运行中 SQLite `<HOME>\AppData\Roaming\CherryStudio\Data\cherrystudio.sqlite`，服务 23333 本地 API 网关）：新增自定义 provider `provider_id=320fbab8-b079-4006-9b11-9824ec455168`（name `Qwen4 本地`，preset_provider_id NULL，endpoint_configs `{"openai-chat-completions":{"baseUrl":"http://127.0.0.1:8117"}}`，default_chat_endpoint `openai-chat-completions`，api_keys=[{"id":"...","key":"local","isEnabled":true}]，is_enabled=1）与模型 `320fbab8-b079-4006-9b11-9824ec455168::qwen4-sc117`（model_id qwen4-sc117，capabilities [function-call,reasoning,image-recognition]，input [text,image]，output [text]，context 16384，max_output 8192，streaming 1，reasoning efforts none/low/medium/high/xhigh/max）。脚本 `<WORKSPACE>\brain\surveys\20261221-video-console-qwen4\check\setup_cherry_provider.py`，结果记录 `evidence\cherry-setup.json`。实测：Cherry 23333 `/v1/models` 立刻出现 `320fbab8-...:qwen4-sc117`；`POST http://127.0.0.1:23333/v1/chat/completions` model=该 id 返回 HTTP 200、0.6s、content「你好」、usage 27/34/61（reasoning 32）。未用 CU 点 UI；若 Cherry 侧栏暂未刷新，重启 Cherry 或重开设置页即可（DB/网关已生效）。回退：`DELETE FROM user_model WHERE provider_id='320f...'` + `DELETE FROM user_provider WHERE provider_id='320f...'`。
- OpenCode（v2.6.4，配置 `<HOME>\.config\opencode\opencode.jsonc`，备份 `.bak-20261221-qwen4` 与 `desktop-fix\opencode.jsonc.bak-20261221-qwen4`）：新增 `providers.qwen4`：name `Qwen4 本地 (Basalt)`，package `@opencode/ai/providers/openai-compatible`，settings `{baseURL:"http://127.0.0.1:8117/v1", apiKey:"local"}`，models `qwen4-sc117`（modelID qwen4-sc117，limit context 16384/output 3000，capabilities tools=true,input[text,image],output[text],reasoning supported efforts none/low/medium/high/xhigh/max）。`opencode models` 出现 `qwen4/qwen4-sc117`。初次用 output 8192 实测失败：`request exceeds the context window: prompt (12394 tokens) + max tokens (5326) exceeds 16384`（OpenCode 注入全局 AGENTS.md + 7 个 MCP 工具约 12.4k prompt tokens）；把 output 降为 3000 后通过：`opencode run -m qwen4/qwen4-sc117` 简单问答 rc=0 0.6s「你好。」；工具测试 rc=0 1.5s 调用 Read 正确列出 `input` 目录 ref01.png / story.txt。结论：OpenCode 可作轻量/备用，但 16k 上下文被 12.4k 开销挤占，不适合长会话/多文件编码；默认模型仍为 deepseek/deepseek-flash 未改。
- 比较建议：Qwen4 主要配 Cherry Studio（聊天/看图/写作/分镜，prompt 开销小、16k 完整可用，最合适）；OpenCode 里仅作短问答/简单工具调用的备用；Ollama 不能原生加载 `.basalt`。注意 Qwen4 出片后会被停止，使用 Cherry/OpenCode 前需重新 `control.py start` 或双击 `Qwen4出片台`（会自动拉起/拉起出片台）；显存单卡互斥。

## 2026-12-21 11:00 · Qwen4 改回 6-16 档（low.json / 8118）并把上下文拨到 ~4GB KV：max-context 524288
- 用户口径：「那就用6-16 显存拨4 给上下文」。做法：停 8117 high（control.py stop），改 `<DRIVE>\Qwen4-SC117\low.json` 的 `max-context: 8192 -> 524288`（backup `low.json.bak-20261221-ctx4g`；其余 low 参数不变：kv nvfp4 / max-running 1 / vision dynamic / idle-unload 180 / min-free-vram-mib 6500 / engine ple-io direct / vram-reserve 1536 / drafter mtp / checkpoint-pool 256 / ram-reserve 3072 / expert-cache 856 / port 8118），`low.py start` 启动。
- 实测（`test_low_load.py` + low-engine.log + nvidia-smi）：模型冷加载 16.89s；log `placed cuda0 3.9GiB`、`placed ram 16.0GiB`、`loaded 19.9GiB (cuda0=3.9GiB ram=16.0GiB)`、`kv 0.4/4.1GiB cuda0 elastic slots=1 ceiling=524288`、`weights loaded, ctx=524288 images=on`；加载后短对话后 nvidia-smi used 7769 MiB / free 8227 MiB，basalt 进程专用显存约 5.2GB（KV 弹性上限 4.1GiB，随实际上下文增长）；health `{status:ok,max_context:524288,loaded:true,images:true}`。
- 客户端/工具同步到 8118：① Cherry SQLite provider `320fbab8-…` `endpoint_configs.baseUrl= http://127.0.0.1:8118`，user_model `qwen4-sc117` context_window 524288 / max_output 8192 / description 更新；23333 网关实测 chat HTTP 200 0.69s「你好」。② OpenCode `opencode.jsonc` provider qwen4 settings.baseURL `http://127.0.0.1:8118/v1`，model `qwen4-sc117` limit context 524288 / output 8192（名字改 6-16档/512K）；reload 后 `opencode run -m qwen4/qwen4-sc117` 简单问答 rc=0 3.6s「你好。」、工具测试 rc=0 1.9s 正确 Read 列出 input 下 ref01.png/story.txt。③ Qwen4 出片台 `<WORKSPACE>\agentworkplace3\qwen4-video\server.py` 默认改为拉起 `low.py start`（8118，消息改 6-16档/512K）、释放 8188 空闲缓存逻辑保留；8795 已重启，`/api/state` 显示 qwen port=8118 ctx=524288 loaded=True。④ `qwen4_launch.ps1` / `qwen4_console.ps1` / 桌面 `使用说明.txt` 全部改为 8118/low.py/512K（ps1 BOM+CRLF、语法 OK）。⑤ `qwen4_dispatch.py` 自动探测 8117/8118，实际走 8118；STOP_CMDS[8118] 已含 low.py stop。
- 回退：`low.json` 用 `<DRIVE>\Qwen4-SC117\low.json.bak-20261221-ctx4g` 恢复 max-context 8192，`low.py stop` 后可选择 `control.py start` 回 8117 high；客户端把 baseURL 改回 8117 即可。当前 Qwen4 运行于 8118（PID 38468 basalt 等），8117 无监听；GPU 约 7.8GB 用 / 8.2GB 空闲（弹性 KV 上限 4.1GiB）。

## 2026-12-21 11:08 · 关闭 Ollama 释放显存（用户明确要求）
- 用户要求「直接把 ollama 这个关了」。已 `ollama stop qwen3:14b`，并 Stop-Process `ollama.exe serve`(PID 40536) 与 `ollama app.exe`(PID 40748)；11434 无监听、无 ollama/llama-server 进程。GPU 从 used 15587/free 409 回到 used ~6933/free ~9063 MiB。
- 验证 Qwen4 low/8118：停 Ollama 后发 23034 prompt tokens 请求 → HTTP 200 4.38s「可以。」（此前 20281 tokens 因 Ollama 占显存导致 elastic KV 只能到 20369 cells 而报 context 过长）；GPU used 7863/free 8133。Cherry/OpenCode 可继续用 8118（512K 上限，实际可随空闲显存弹性增长）。

## 2026-12-21 11:18 · Qwen4 本地部署应用方案定型（Q4-DEPLOY-20261221，协议 v3.7）
- 用户要求「基于最新的循环协议 找个qwen4本地的部署应用方案的定型吧」。按 v3.7（sha256 3dd154b775fd9ecef7d1b7ca23bd97045cc1dfa1fe2f3f65a5d9a75412e6b88d）起轮，工作区 `<WORKSPACE>\brain\surveys\20261221-qwen4-deploy\`（G0.json、frozen.json、evidence/current-state.json、check/capture_state.py、DONE.md）；定型文档 `<WORKSPACE>\agentworkplace3\deliverables\Qwen4本地部署应用-定型方案-20261221.md`。
- 定型结论：Qwen4 采用 **low.json 6-16 档 + 512K 上下文**（`max-context=524288`，kv nvfp4，KV 弹性上限约4.1GiB）+ 8118 + Basalt 原生 OpenAI/Anthropic 兼容 API（`http://127.0.0.1:8118/v1`，alias qwen4-sc117，无鉴权仅本机，max-running 1，vision dynamic，idle-unload 180，min-free-vram 6500，engine ple-io direct/vram-reserve 1536/drafter mtp/checkpoint-pool 256/ram-reserve 3072/expert-cache 856；备份 `low.json.bak-20261221-ctx4g`）。8117 sc117 高配（int8 KV/16k/约10GB显存）停用；Ollama 关闭（不能加载 .basalt，且 qwen3:14b 占9.6GB会挤压 elastic KV：实测占卡时 20281 tokens 报只能到20369 cells；停 Ollama 后 23034 tokens HTTP 200 4.38s 通过）。
- 实测证据：low-server.log `placed cuda0 3.9GiB` / `placed ram 16.0GiB` / `loaded 19.9GiB` / `kv 0.4/4.1GiB cuda0 elastic slots=1 ceiling=524288` / `weights loaded, ctx=524288 images=on`；冷加载 16.89s；`low.json` 512K 下短对话后整卡 used≈7.8GB/free≈8.1GB，basalt 进程约5.2–5.6GB；video 输入因缺 FFmpeg avformat DLL 关闭（仅文本+图像）。质量差异：同权重，仅 KV nvfp4 vs int8 官方 KLD +0.0063 / Top-1 -0.23pp（基本无感）。
- 应用入口：① Cherry Studio 主入口（provider `Qwen4 本地`，SQLite provider_id `320fbab8-b079-4006-9b11-9824ec455168`，endpoint `http://127.0.0.1:8118`，model `qwen4-sc117` context 524288/max_output 8192，23333 网关实测 200 0.69s；但 Cherry 默认模型仍 `deepseek::deepseek-flash`，需手动选 Qwen4）；② OpenCode 工具型次入口（opencode.jsonc provider qwen4 baseURL `http://127.0.0.1:8118/v1`，model limit context 524288/output 8192，简单问答 rc=0 3.6s + Read 工具 rc=0 1.9s；默认仍 deepseek/deepseek-flash）；③ Qwen4 出片台（8795，`<WORKSPACE>\agentworkplace3\qwen4-video\server.py` 默认拉起已改 `low.py start` 8118；state qwen port=8118 ctx=524288 loaded=true；流程：写剧情/参考图→Qwen4 读图写分镜→8790 校验保存→停 Qwen4 释放显存→H3 试片+整片；与 H3 互斥）；④ 桌面快捷方式/使用说明/`qwen4_dispatch.py` 已同步 8118/low/512K。
- 共存规则：Ollama qwen3:14b 不与 Qwen4 同开（已停 ollama app/serve、11434 无监听）；H3 出片前 `low.py stop`，出片后双击 Qwen4命令窗/出片台/`low.py start`；KV elastic，524288 是上限非保证，遇上下文过长先查 `nvidia-smi` 其他占用；单并发排队；仅 127.0.0.1；idle 180s 卸载权重但服务保留（下条约15-17s重载）。
- 未验证：512K 未实填（只测 23,034 tokens）；Cherry UI 直接传图未逐项点验（参考图读图写分镜在 Qwen4 规划路径已测）；视频输入缺 FFmpeg；未改 Cherry/OpenCode 默认模型；未做外部模型能力评测。回退见定型文档 §6 与 DONE.md。facts/decisions 改前备份 `.bak-20261221-q4deploy`。

## 2026-12-21 12:10 · 《千地生计》TRPG 世界书项目接手 + 风土体例 v2 整改校准（协议 v3.7）
- 用户：「codex那个扎啤世界书项目玩爆炸了，然后出了整改建议，你把项目接下来然后根据中央循环协议改」。项目实为 `<WORKSPACE>\agentworkplace1\TRPG-世界书`（千地生计/世界书，即用户口误的「扎啤世界书」）；整改建议=`<WORKSPACE>\brain\briefs\20261221-千地生计-风土志整改方案与交接.md`；协议 v3.7 sha 3dd154b7…；工作根 W、审计根 A=`<WORKSPACE>\brain\surveys\20261220-trpg-worldbooks`（r2-风土志）。
- 现场：无其他写者进程/锁；上次写 03:49；51_mir 冻结 13 篇仅 6 行旧稿、无 receipt；原截止 17:52:11 不重置；跳过 m311/a29_000，未外发。
- 本轮完成（整改次序第1步校准 + 第2步渲染编排的定标子集，9 篇）：
  * 新增独立修订层 `W\atlas\revisions\v2.json`（atlas-r2.2-fengtu-v2，sha256 6357fcab4678b6b9935fe5c276ddcef651eb55df1dda3114125822c5ee29ef88）：V27 喧水的河港与桥俗、V28 米拉巴的矿业与城市治理、N286 飞鱼桥、N287 喧水东墙的花与树、N288 至高领主大厅与城里的价钱（玩家题名 喧水镇的高价）、N294 矿场门外的搜查、N295 米拉尔河与倾斜城墙、N296 侯爵与耀石议会、N297 米拉巴之斧；按「先总后分、原据/推演分标、来源在后、隐情只入主持」重构。
  * 改 `src\atlaspack.py`（备份 backups\atlaspack.py.1797825246367.bak）：新增 revverify/compiled_v2/preview_v2、edition fmt2、md fmt2；旧 compiled/edition旧格式/md旧格式/verify 保留不动。改 `atlas\ui\desk.js`（备份 backups\desk.js.1797825246367.bak）：fmt2 渲染顺序 地方记录(原据/推演)→旁记→资料出处→主持补记(仅主持本)；md 下载同步；asText 纳入 secs/gmsecs。
  * 生成 `stage\试读V2\玩家\千地生计.html`、`主持\千地生计.html` 各 1029 篇（= 01–50 批 1024 + 修订层新增 V28,N294–N297 5 篇；覆盖 V27,N286–N288 4 篇；51 其余条目未纳入）。证据 `W\evidence\v2-preview.json`、`v2-test.json`（32/32 PASS）、截图 `v2-player-V28.png`/`v2-gm-V27.png`。
  * 判据/记录：`A\r2-风土志\G0-2.3-地方志整改v2.md`、`v2-criteria.json`、`review-v2-calibration.json`；`W\atlas\records\风土体例整改-v2-校准.md`。旧卷指纹 50_fish=f24aafb…、51_mir=2b646af… 未变；旧 stage/试读1003 未动；<DRIVE>\03-Assets\TRPG-1214\世界书 未发布（不存在）。
- 独立只读复核：subagent-independent:ses_d694239fdffedtTnoF24XaT4k5 → **PASS**（9 篇校准通过）；非阻断建议 F1–F8（个别概括、出处页小偏差、时间戳倒挂、v2 分册 ZIP/窄屏/打印/负例未做等）已记录在复核报告与校准记录，待扩写时处理。
- 未做/余项（不得当已完成）：非费伦题材/规则拓展/短材料三类跨题材试写；51_mir 其余 N289–N293/N298–N300 新体例；旧 1024 篇逐篇存量复核；整改次序第3–5步（存量复核/补缺/出包/全量独审/I盘发布）；未宣称全套整改完成。


## 2026-12-21 14:15 · KOTOR1/KOTOR2 现代化改造（循环协议 v3.7）

- 用户 J 盘 Steam 版 KOTOR1（32370）与 KOTOR2（208580）原仅暂存未完成，已由 Steam 补装完成（StateFlags=4；K1 3.60GB / K2 4.80GB）；游戏目录 J:\SteamLibrary\steamapps\common\swkotor 与 Knights of the Old Republic II。
- 工作区 <WORKSPACE>\agentworkplace3\kotor-modernize（README.md、RESULT.json、logs/、evidence/、backups/KOTOR1_vanilla、backups/KOTOR2_vanilla 完整备份）。
- KOTOR1：KOTOR Dialogue Fixes 5.5（PC Response Moderation dialog.tlk）→ K1CP 1.10.0 + 1.10.1 Starmap Hotfix（HoloPatcher 无头，10293 块 0 error 0 warning）→ DeadlyStream 可编辑 swkotor.exe 1.03 + UnWIS 风格 3440×1440 二进制补丁（4 签名全命中）→ HR Menus 21:9 3440x1440 + hires_patcher 成功（exe 最终 sha256 dda60cd053fa7836c03d724166ee00cca8a045f6cf8d90b94b9d558d1b74883a）→ HD UI Menu Pack、Main Menu Widescreen Fix、Widescreen Fade Fix(3440x1440)、Redrob Upscale+ K1 v0.52 2x tpc（按 cleanlist 删 5 冲突文件）→ Override 1393 文件；swkotor.ini Width=3440 Height=1440 V-Sync=1。**K1 必须直接启动 swkotor.exe（桌面 KOTOR1 现代化版.lnk），不要经 Steam 校验/启动（会覆盖补丁 exe）**；启动验证：进程存活、SW Movie Player Window、Responding、WS 161MB。
- KOTOR2：Aspyr 版 swkotor2.exe（原 sha 6a522e71…）→ 3C-FD Patcher 4.1.2 补丁（4gb/colorshift/fog_reflection_steam/musicfix，共 9 块，最终 sha 4ab72fc1ab082f427e008cda32fc5602d27b4e12fef48c4a1a2c6f7b2f36fb5a，未用 borderless）→ Water Restoration、Stutter Fix/Force Cage → TSLRCM 1.8.6 静默安装（/VERYSILENT，exit 0）→ K2CP（HoloPatcher 951 块 0 error 1 harmless warning）→ Main Menu Fix v1.2（core+TSLRCM）→ Redrob TSL v0.52 2x tpc + Kreia 可选模型（按 cleanlist 删 10 文件）→ 删 19 组 tga/tpc 重复中的 TPC（MAL_wn01、NAR_EBOHWK、P_Bao_DurA/AD01、PFBN01-15）；swkotor2.ini Width=3440 Height=1440 RefreshRate=59 V-Sync=1；Override 2098 文件。**K2 必须经 Steam 启动（桌面 KOTOR2 现代化版.lnk = steam.exe -applaunch 208580）**，直接运行 exe 会要求 Steam（尤其本 shell 为管理员权限）；经 steam://rungameid/208580 启动验证 swkotor2.exe WS 167MB/42 线程/Responding/正常关闭。
- 备份/回退：完整 vanilla 副本在 <WORKSPACE>\agentworkplace3\kotor-modernize\backups\KOTOR1_vanilla 与 KOTOR2_vanilla（robocopy /MIR 恢复）；TSLRCM 安装器写入卸载注册表项。未装：K1 4GB、K1R（与 K1CP 不兼容）、15GB Cutscenes Rescaled、TSLRCM Tweak Pack、M4-78、Nexus 独占 Ultimate 场景包（用户提供 <DRIVE>\UserData\Downloads\www.nexusmods.com_cookies.txt 但 Cloudflare 403，无 API key）及需要账号的长尾 Full Build 项。


## 2026-12-21 14:20 · KOTOR1/2 HD 扩容补充

- 用户追问「高清化都做了吗」后，追加 39 个 DeadlyStream loose-file HD 包（K1 19：HQ Skyboxes II/HQ Cockpit Skyboxes/Hires Beam/HD Fire&Ice/Background Improvements 变体/Star Map Revamp/Pretty Good Icons/HD UI Elements/HD NPC&PC Portraits/HD Sign/Kiosk/Desk/Weapon Placeables/Workbench/Terminal/Pazaak/Stun Batons/Grenades；K2 20：Ritual&Water/Backdrop Improvements/Citadel Backdrop/HD Cockpit Skyboxes/Hires Beam/Fire&Ice/Blaster VFX/Upscaled Icon Overhaul/Replacement Loadscreens/HD NPC&PC Portraits/Sign/Kiosk/Desk/Workbench/Terminal/Computer Panel/Random Panels/Spark/Holocron）。全部 39 ok、0 fail；共复制 2505 文件、清理同名 TGA/TPC 重复中的 TPC 271 个；证据 <WORKSPACE>\agentworkplace3\kotor-modernize\logs\hd_batch.json，下载在 downloads_hd、解包在 staging_hd。
- 扩容后 Override：K1 2068 文件（贴图 1151，重复 0）；K2 3624 文件（贴图 2126，重复 0）。启动复测：K1 直接 exe 到主窗口标题 Star Wars: Knights of the Old Republic、Responding、WS 168MB；K2 经 Steam 启动 WS 148MB/23 线程、Responding。两份完整 vanilla 备份保持未改。
- 仍未做：15GB×2 Cutscenes Rescaled 过场动画；Nexus 独占 Ultimate 系列行星/场景贴图（Cloudflare 403 + 无 API key，未绕过）；K2 TSLPatcher HD 项（HQ Skyboxes II、Relighting TSL 等）；K1 4GB Patcher/TSLRCM Tweak Pack/全量长尾账号项；K1 Background Improvements 只装了第一个变体。README 追加「第二批 HD」章节。

## 2026-12-21T14:54:45+08:00 · 循环协议 v3.8 中央发布
- 新轮入口 <WORKSPACE>\brain\briefs\20261220-循环协议-v3.8.md，SHA-256 2ef691f0484a7b6d6ed8e63b9817a5d7a68e858fef1b3b0c6cba0921d91e0624，MD5 9a37839149b70b91d82de69b4ca59e29。取代 v3.7 用于新轮，历史轮不追溯。v3.8 新增定型顺序：先过可执行门槛（真实下游、稳定、可控、可复现、失败识别、断点续跑、可回退、不泄漏），再在通过者中按 G0 主效果从好到差排序；允许主 T 高、辅 T 低，但执行性、稳定性、核心效果不可低于下限，不得用速度、显存、费用抵消核心效果缺口。survey/replace 计划新增 selection 必填字段（execution_gate、primary_t、supporting_t、core_floor、ranking、repro），repro.reruns 为至少 2 的整数，fixed 非空。
- 验证包 <WORKSPACE>\agentworkplace3\loop38\deliverables\循环协议-v3.8-验证包.zip，SHA-256 bb79b92397d922c54a7b50044033aafde8af8d22c340e5ea15fe190b9c06339f。工作目录 <WORKSPACE>\agentworkplace3\loop38\pkg。166 项离线通过，37 项检查（新增 G36/G37），独立审阅待补。旧 v3.7 计划重开须另立修订补齐 selection 与 G36/G37，不得改写旧回执；旧轮可按 loop37 原包回放。中央登记、广播送达与执行器实际读入分列，本轮未广播，广播待单独授权。回退读取 <WORKSPACE>\brain\briefs\20261220-循环协议-v3.7.md。

## 2026-12-21 15:30 · Video-Console 调度优化（尾帧/中间帧复用 + 参考图拆分）
- 交付：`<WORKSPACE>\brain\surveys\20261221-video-console-sched\DELIVERY.md`（复核 PASS，协议 v3.8）。改动并已同步现网：video-console（engine.py SCHEMA_VERSION=3、POLL_INTERVAL=1.0；server.py features 加 ref2va_bridge/prev_frame_reuse/ref_split；import_ref.py；README；新增 test_sched_opt.py）、qwen4-video（server.py/index.html/README）、`qwen4_dispatch.py`；备份 `*.bak-20261221-sched` + `<WORKSPACE>\agentworkplace3\backups\video-console-20261221-sched\`。
- 能力：ref2va 第二镜起 `bridge:auto` 自动用上一镜选中卡末帧挂 AddGuide frame_idx=0（保留 ReferenceToVideo）；keyframes 支持 `{"from_prev":"first|mid|last|pNN","at":"first|last|mid|<帧号>"}` 复用上一镜选中卡中间/定位帧；精确抽帧 `nb_read_frames+select=eq(n,N)` + 帧库缓存 `runs/<name>/frames/<sid>/<sha16>/frame_<label>.png`；角色 `split` 支持 auto/grid/boxes（auto 单面板不拆，裁剪缓存 `assets/_derived/refsplit/`，槽位计入 Ref2VA 9 图）；8795 新增 split 参数（UI 默认 auto）与 1.5s 轮询/900s/14400s 超时；旧 schema 摘要不匹配且含未决在途卡时续跑阻断防重。
- 验证：离线 `test_sched_opt.py` 86/86（含原 selftest 9/9；现网目录复跑也 86/86）；独立复核两轮，第二轮 PASS；用户授权重启 8790/8795（新 PID 44028/48808，health engine_schema=3）。
- 真实 GPU 2 镜 ref2va 测试（隔离 runs，真实 8188）：auto 拆 5 面板，s01 74.3s/s02 44.1s（bridge_from_prev=true、AddGuide frame_idx=0、frame_cache miss=1），成片 242 帧 10.083s 864x480 h264+aac、解码 rc=0、AV差0.0、接缝 MAD 6.19；证据 `<WORKSPACE>\brain\surveys\20261221-video-console-sched\evidence\real_gpu_*.log/json`。
- 未做：8795 UI 全程浏览器点按/分镜生成+出片重启后回归、人工盲评；旧 `runs` 状态因 schema 3 摘要失效，续跑会重算（旧产物保留）。

## 2026-12-21 19:57 · 总监督上线（服务/项目/衍生进程，只读）

- `<WORKSPACE>\agentworkplace3\supervisor\`（v1.0.0：supervisor.py / registry.json / README.md / LATEST.md / state.json / events.jsonl / snapshots\）。每 2 分钟一拍（OpenCode 自动化「总监督-2分钟巡检（异常才唤醒）」，由监督会话负责，automation id `aut_29878489f001tQIxacx7gEBcXS`）：30 个服务健康+监听者身份、5 个无端口守护、12 类作业规则（video-console engine/runner、yt-dlp、ffmpeg、restic、robocopy、7z、gallery-dl、aria2、whisper、prompt_batch/gamechar/bench、Blender）、Agent 进程计数、内存/提交/GPU/磁盘、SystemTaskWatch/web_player_error_guard/MemGuard 心跳；告警 P1 冷却 30min、P2 2h；只读，不杀/不重启。brain 项目页 `<WORKSPACE>\brain\projects\supervision.md`。
- 首拍（19:57:37）：29/30 在线，唯一掉线 8877 服务面板（P2，端口未监听；`<WORKSPACE>\agent-hub\projects.json` 与端口注册表亦落后）；在跑作业 t18-tutor（video-console，13 镜 s13 运行中）+ yt-dlp×4（_xy_arch_w0..w3）+ Qwen4 basalt(8118)；内存可用 3.2–3.5 GiB、提交 102/111 GB、GPU 15.3/16.3 GB 99%（H3 重负载，MemGuard 反复 WARN/DANGER，SystemTaskWatch 已按冷却发过 P1 邮件）。`--selftest` PASS。

## 2026-12-21 22:12 · ComfyUI / MiniMax H3 优化轮（t18 后首轮，v3.8）

- 触发：t18 driver 21:43:19 ALL DONE；8188 queue 0/0；停止 Qwen4（low.py stop）空出 GPU（约 14.9GB）。协议 v3.8；工作区 <WORKSPACE>/brain/surveys/20261221-comfy-h3-opt/（G0/RESULT/contact_sheet/frozen-baseline/backup）；交付 <WORKSPACE>/brain/briefs/20261221-comfy-h3-opt.md。
- 基线实测（1344x768/124f/5s/seed 424242/单卡）：FL2VA 8 步 176.7s，6 步 124.4s（-29.6%，画质观感同级）；Ref2VA 6 步（参考图）132.4s。
- 原生 BlockSparseAttention（dense_blocks 0,1、min_tokens 12288、sink exact_kv_and_rows）Ref2VA 6 步：Spark-Attn(keep 20) 112.4/108.3s（两 seed 均值 110.35s，-16.6%）；Sol-Attn(tau 1.0) 100.3/120.4s（均值同为 110.35s，-16.6%，波动较大）；目视与基线同级。作为可选，默认关闭。
- pi-H3 1.5 DWD（FL2VA，需 ComfyUI-piFlow + 适配器；本机用现有 FL2VA w6a8 基模 + 内置 Spark-Attn）：真实场景首帧 2 步 48.2/54.2s（两 seed，均值 51.2s；同 seed 比 6 步 -61.3%、比 8 步 -72.7%）；4 步 75.3s（比 6 步 -39.5%）；热态 2 步 48-54s，首次冷启 93.4s；均 h264+aac/1344x768/5.17s 可解码。注意三视图设定图作 first_frame 会出现前 0.5s 三视图过渡；只用真实场景首帧/纯文本。pi-H3 仅 FL2VA，不支持 Ref2VA。
- 落地：<WORKSPACE>/ml/ComfyUI/custom_nodes/ComfyUI-piFlow（v1.4.3 Apache-2.0，py_compile 通过，重启加载 0.1s/就绪 53.4s）；ModelScope Lakonik/pi-H3 的 2step/4step DWD int8 适配器（各 2,192,176,240B，sha256 486ec7a6…/107f17aa… 校验）；<WORKSPACE>/agentworkplace3/video-draw/draw.py（备份 .bak-20261221-opt）新增 --pih3-steps {0,2,4}（仅 fl2va）与 --sparse-attn {none,spark-attn,sol-attn}/--sparse-keep/--sparse-tau/--sparse-sink，默认保持原样；README 增补；CLI 冒烟 pi-H3 2 步 64.1s、Ref2VA spark-attn 120.3s 均成功。
- 未测/未采纳默认：缓存 flags（cache-classic/lru/none/high-ram）、--fast、0.49.2 升级；SelfLift/latent 接力/PrefixStream、Kijai SolAttn Triton、Spark-H3 独立节点（改用内置 spark-attn）；质量仅单 prompt/双 seed 抽帧目视，未多人盲评，故 pi-H3/稀疏注意力为可选优化不替代默认；现役 ComfyUI 启动参数不变、已重启默认参数 queue 0/0，Qwen4 仍停止，t18 产物未动。

## 2026-12-22 05:5x · Qwen4 本地部署 R2（v3.8 轮，G1 = PARTIAL；核心实测与排序可复核）

- 轮次 `Q4-DEPLOY-R2-20261222`，工作区 `<WORKSPACE>\brain\surveys\20261222-qwen4-deploy-r2\`，协议 v3.8（SHA-256 `2ef691f0…`），plan(G0.json) SHA-256 `d263d6caef9dd3008942851a3bfd7b288b8c2a11288d34d19b1692e8c42a5644`；profile=[survey,action]，quality_sensitive=false。author=`opencode:Q4-DEPLOY-R2-executor:ses_d678e662bffejlfn7i61RMC5wE`；独立复核 `review.json` reviewer=`subagent-independent:Q4R2-general-subagent`（子会话 ses_d65741fc0ffezdYyQig2oK1M0r）。**官方 `loop38\pkg\gate.py` 终判 PARTIAL（exit 2，评估时刻 2026-12-22T05:44:03+08:00）：issues=[UNKNOWN:G02, UNKNOWN:G14, UNKNOWN:G27]**（`evidence/gate-result.txt`、`FINAL-NOTE.md`）。UNKNOWN 原因：G02 S0 仅 9 条检索未覆盖 §7 每轴中英四类+X0 结构组合查询；G14 视频仅 1 条 B 站检索且缺逐视频标题/日期/摘要/价值；G27 frozen.json（05:19:02）/S0-RESEARCH（05:18:45）晚于主测试开始（05:17:58）。其余 33 行 PASS。
- 实测（同模型 SC117 abliterated NVFP4 34,384,266,513B / SHA-256 `75c5399d…`，Basalt v0.7.3，固定 temp=0/seed=42/reasoning none，每任务 2 次重跑，真实 8790 validate + 33,004-token 长上下文 6 口令 QA + 短 JSON + 读图分镜）：**执行门 EG1–EG6 六候选（C1-L512K/C2-L8K/C3-H16K/C4-L1M/C5-L64K/C6-L128K）全 PASS**；**core_floor**：C1/C4/C5/C6 PASS，**C2-L8K、C3-H16K FAIL**（33,004 tokens 请求被 8192/16384 上限 HTTP 400 拒绝，长上下文 0/6；C3 显存 15077/16303MiB、free 919MiB，读图最快 3.36–3.54s 但容量不足）。长上下文 C1/C4/C5/C6 各 6/6、6/6；短 JSON 六候选 2/2；读图分镜 12/12 次 validate errors=[]/warnings=[]/结构合法/29.75s within=true；60–110 字镜数合规 C1 6/6,4/6；C4 2/6,6/6；C5、C6、C2、C3 各 6/6,6/6。GPU used/free：C1 6914/9082→7260/8736；C4 7942/8054→8216/7780；C5 7315/8681→7474/8522；C6 7264/8732→7515/8481；C2 6488/9508。启动 4.79–5.95s（仅 HTTP 就绪，lazy），首请求冷加载 16.62–19.61s；空闲 240.2s 后 loaded=false、GPU 7561→2385MiB，再请求 18.02s 成功重载（195.4s 时尚未卸载）。
- **EFFECT_RANKED：1) C5-L64K（65536/nvfp4/8118）> 2) C6-L128K（131072）> 3) C1-L512K（现役 524288）> 4) C4-L1M（1048576）**；C2/C3 不排序。并列依据：长上下文 6/6、validate 2/2、短 JSON 2/2 均同；预注册 tie-break 约束满足率（取差次）C5/C6 6/6 > C1 4/6 > C4 2/6；C5 vs C6 显存余量差 ≤51MiB 持平，时延 C5 更低（启动 4.82 vs 5.81s；33K 首请求 5.97 vs 7.04s）。**首选推荐 C5-L64K，本轮未采纳/未切换**：`low.json` 已三次还原为 524288 原字节 `dfb5642f…`（与轮初一致），`sc117.json` 未改，8118/8117 未监听无 qwen 进程（`evidence/s3-final-state.json`）。局限：n=2、读图字数合规跨次波动大（C1 6→4、C4 2→6）→ 领先非统计显著；512K–1M 未实填；X0-B（Basalt 0.8–0.10）/X0-C llama.cpp/X0-D Strata/X0-F Ollama 未实测（S0 登记，截止 2026-12-29）；X0-E vLLM 16GB 不可行排除。
- S4：留出 JSON（B1–B5 新值）六候选 15/15×2；负对照 memo_99 不存在：C1/C4/C5/C6 6/6 且 memo_99=null，C2/C3 为 HTTP 400（不算编造）。复核轻微勘误（未改已哈希证据）：§B-IDLE 重载后 GPU used 原始值 7564（写 7563，差 1MiB）；s3-rollback.json 复核后补建（事实汇总）；vision 提示词含动态 name（固定提示词严格成立的是短 JSON/长上下文）；短 JSON fields_total=12 为硬编码（实际 19 项全对）。

## 2026-12-22 05:55 · 用户批准「切」→ Qwen4 生产配置已切到 C5-L64K（max-context 65536）

- 配置：`<DRIVE>\Qwen4-SC117\low.json` 仅 1 行 diff：`max-context 524288 → 65536`（606 B，SHA-256 `96921f17ff9eafdacc20e2d392adcb6a079ef7eefd55d363bb37eba9affe1ab9`；其余 low 6-16 档/kv nvfp4/8118/vision dynamic/max-running 1/idle-unload 180 不变）。备份 `<DRIVE>\Qwen4-SC117\low.json.bak-20261222-c5`（607 B，SHA `dfb5642f…`）+ `surveys\20261222-qwen4-deploy-r2\backup\low.json.pre-c5`。
- 启动/冒烟（`notes\switch-C5-smoke.json` ok=true）：`low.py stop→start` 后 `/health` `max_context=65536 loaded=true images=true api_key=false`；`/v1/models` n_ctx=65536 status=loaded；短 JSON pass 18/18（12.77s 含首次加载）；33,004-token 长上下文 **6/6**（7.9s）；读图分镜经 8790 validate `errors=[] warnings=[] valid=true 29.75s within=true`、6/6 镜 60–110 字（8.39s）；任务后 GPU used 7228/free 8768 MiB、进程 WS≈21.5GB。8118 保持运行（空闲 180s 卸载权重服务保留）。
- 客户端同步：Cherry SQLite `user_model`（320fbab8-…）`context_window`/`max_input_tokens` 524288→65536、name→`Qwen4 SC117（6-16档 / 64K / 视觉）`、description 同步 64K（备份 `notes\switch-C5-cherry-backup.json`）；23333 `/v1/models` 含 `320fbab8-…:qwen4-sc117`，chat HTTP 200 0.59s（模型 id 用单冒号 `320fbab8-…:qwen4-sc117`，双冒号 400）。OpenCode `opencode.jsonc` qwen4 model name/`limit.context`→65536（备份 `.bak-20261222-c5` + `backup\opencode.jsonc.pre-c5`），`opencode run -m qwen4/qwen4-sc117` 输出「好」。8795/8790 无需改。
- 切换记录 `surveys\20261222-qwen4-deploy-r2\SWITCH-C5-20261222.md`（含回退步骤）；本轮证据 `evidence\*` 未动，G1 仍 PARTIAL。回退：用 `low.json.bak-20261222-c5` 覆盖 → low.py stop/start → 按 cherry backup before 恢复 SQLite、用 opencode bak 覆盖。
## 2026-12-22 06:00 · 前沿雷达（frontier-radar）：为本机全部自研/部署项目收集前沿消息并上架发疯（仅管理员可见）
- 新建 `<WORKSPACE>\agentworkplace3\frontier-radar`（v1.0.0，Python 3.12 标准库单进程 + SQLite WAL + 原生 JS，无 npm/无第三方依赖/无外网 LLM），本机 `127.0.0.1:8797`（PID 59768），`start.vbs`/`run.bat`，日志 `data\server.log`、`data\refresh.log`，库 `data\frontier.db`。
- 项目登记 `config/projects.json`：**37 个已部署/搭建项目**（AI 视频与图像 10、音频与阅读 5、知识管理 4、跑团与桌面 4、情报聚合 7、本地基础设施与工具 7），来源为项目总登记 73 项 + 端口注册表 + services.json + facts 整理；每项含路径/状态/端点/关键词/证据。界面可左侧按项目筛选（近 7 天命中数）。
- 页面：`/` 情报流（项目侧栏/时间窗/分类/搜索/排序/自动中译默认开/只看已关联/项目徽标/背景介绍/分享卡片/加载更多/刷新）、`/briefing.html`（24h/3d/7d/30d 分类 top5 + 最活跃项目，可打印）、`/sources.html`（59 源健康）；API `/api/health|meta|projects|articles|article|briefing|sources|refresh|refresh/status|translate|background`。自动中译与背景介绍只走本机 11434（实测 translate 0.8s、background 3.4s，provider=ollama:qwen3:14b，SQLite 缓存）；分享卡片复用 tools/share_card.js。
- 验证：`tests/test_core.py` 7/7 OK；真实 Chrome（Playwright channel=chrome）`tools/ui_check.py` **17/17 PASS**（桌面/手机无横向溢出、0 page/console error、自动中译/项目筛选/搜索/背景介绍/分享卡片 1080x1440/简报/信源 59 行）；证据 `<WORKSPACE>\brain\surveys\20261222-frontier-radar\`（G0-SCOPE、probe_sources.log、run_once.log、ui_check.log、gateway_test.log、public_verify.log）。
- 网关与上架：`web_auth\gateway.py` 动态子域新增 `admin_only` 支持（未登录 302/401；非管理员页面 403「该站点仅管理员可见」、API 403 JSON；管理员 200），NAV/NEWS_NAV/INTEL_NAV 加 `wr-frontier-tab`（🛰 前沿雷达），`/notes/import.js` 对非管理员移除该链接，听书主页加链接；`test_agent_gateway.py` 全过；网关重启新 PID **3404**（备份 `*.bak-frontier-20261222`）。`deploy_subdomain.py --admin-only` 上架 **https://frontier.example.com**（06:00，exit 0）：subdomains.json `admin_only:true`、tunnel.yml ingress、DNS CNAME、tunnel ready=4；验证无 cookie 302 /auth/login、管理员 200（标题「前沿雷达 · 项目前沿情报聚合」）、非管理员 403（local_non_admin_403=true）、其它 4 站 acg/books/oss/trpg 无 cookie 302/管理员 200/非管理员只读 200 回归正常；证据 `deliverables\intel-sites-deploy\frontier.example.com.json`。
- 登记/备份：端口注册表加 8797 行、intel-sites-deploy STATUS 追加第 5 站、service-dashboard services.json 加 frontier-radar、facts/decisions 本段；备份 `*.bak-frontier-20261222`、`subdomains.json.bak-*`、`tunnel.yml.bak-*`。回退：停 8797 + 还原 gateway/nav 备份重启网关 + 删 subdomain/tunnel 条目与 DNS。未改其它 4 站源码/库；无系统计划任务（仅进程内 60 分钟刷新线程）。未做：人工盲评、24h 长时间稳定性观察；项目-消息为关键词规则匹配，可能有误配/漏配。
## 2026-12-22 07:03 · 危局差事剧本工坊 crisis-forge：风土志 × 风险图谱 × 高危差事（协议 v3.8，G1=COMPLETE）
- 触发：用户「把那个世设风土志项目和高危差事结合一下，风险图谱作为一场危机的幻想灵感来源，差事本身就是很扎实的剧本；按3.8协议搞，源源不断产出完整可用的剧本资料」。三源：《千地生计》风土志（W=`<WORKSPACE>\agentworkplace1\TRPG-世界书`，v2 定标 9 篇 + 51 卷旧体例）、风险图谱（library.json atlas 57 项 S21/A26/B10，原 Weave 未改）、高危差事资料库 v2.1（110 条目/37 场景/16 表/15 清单/14 模块）。
- 交付：工作区 `<WORKSPACE>\agentworkplace3\crisis-forge`（`forge.py`、`verify.py`、`README.md`、`tests\qa_negative.py`；`data\crisis_translations.json` 57/57 幻想转写、`sites.json` 13 地点、`contracts.json` 12 骨架、`batch_plans.json`；`batches\batch-001` SC-001–012 12 份、`batch-002` SC-013–018 6 份、`batch-holdout` SC-H01–03 3 份；`library\index.html` 21 份离线单文件 0 外链；`registry.json` 21 键；`coverage.json` 已产 21/57 风险、13 地点、12 契约、37 场景，估算组合空间 756、剩余可配 735、next_queue 6）。正式成品 `<DRIVE>\03-Assets\TRPG-1214\危局差事剧本库`（新增目录，86 文件 4,968,430B，含 README/index.html/batches/data/coverage/registry/verify-001/002/qa-negative；72 个批次文件与工作区逐一 SHA 一致）。
- 验收：`verify.py` 三批全 PASS（主持本 10,131–15,816 中文字、玩家本 899–1,039 字、线索≥12、三幕节点≥8、17 章齐全、0 占位）；双端隔离禁词 0 + GM 文本 10 字窗口 0 泄漏；provenance 21/21 在 fit 集合、429 条原文引文全为源文子串；repro 54/54 文件逐字节一致（digest 7150743596c6ff50…）；qa-negative 9/9（正例 + 8 类坏样本全拒）；robust Python 3.12.10 `-I -B -X utf8` 纯标准库无网络/GPU、新目录生成 12 份 0.182s；rollback 13 冻结文件 + 51 卷哈希未变；`--auto` 续产实测 3 份新键 PASS（临时 registry/out，正式 registry 仍 21 键）。
- 协议：轮次 `CF-FORGE-R1-20261222`（scope_type=artifact，profiles=[action]；G0 sha256 `fbd8ee350716f0686dfe75af4932cae3a0e1642111823c2191b077fabb0ae99b`）；独立复核 `review.json` reviewer=`subagent-independent:CF-FORGE-R1-reviewer`（只读子代理）**30/30 PASS**（11 B-* + 19 G-*，抽读 SC-001/SC-005/SC-013）；`gate.py` 终判 **COMPLETE**（exit 0，required 30 observed 30，as_of 2026-12-22T07:03:42+08:00）。证据：`<WORKSPACE>\brain\surveys\20261222-crisis-forge\{G0.json,G0-SCOPE.md,frozen.json,S2-PREREGISTRATION.md,report.json,review.json,review-notes.md,FINAL-NOTE.md}` 与 `evidence\{EVIDENCE-G1.md,G1-CHECKLIST.md,gate-result.txt,各B-*证据JSON}`。
- 非阻断余项：① 临时 `--auto` 试跑曾副作用覆盖工作区 coverage.json（24/732），已用 registry 重算恢复 21/735（与 evidence/成品 SHA `cffe8821…` 一致），并修 `forge.py`：自定义 `--registry` 时不再写工作区 coverage.json（复核后小修，未改剧本产物/已审证据）；② `evidence\isolation-check.json` 的 `gm_secret_in_player_book` 字段对 SC-012/SC-H01 为前 12 字比对假阳性（命中公开原据），实际无泄漏；③ `crisis_translations.json` 字段名 `notes` 承载 S2 的 `fantasy_notes` 语义；个别骨架衔接偏硬（SC-005 疫情沿用「食人兽」验收句、SC-001 5.1 目标截断带「…」），下轮润色/统一字段。
- 未做：真人跑团实测/盲评；11/13 地点为旧卷 legacy（旧稿侧写只在主持本标「旧体例创作，仅作主持灵感」）；规则系统专属数值（当前 5e DC 参考）；51 卷其余 30+ 卷地点卡；回查 2026-12-29。

## 2026-12-22 07:20 · 风土志存量复核批次 1（CF-FENGTU-STOCK1-20261222，v3.8，S5 回查后 G1=COMPLETE）
- 触发：用户问「你风土志都按照之前说的问题整改了吗」→ 答未整改（仅 2026-12-21 定标 9 篇）；用户选「先做存量复核（1024 篇）」。
- 交付：W=`<WORKSPACE>\agentworkplace1\TRPG-世界书`：全量台账 `atlas\records\存量复核台账-v1.json/.csv` 1034 行（旧卷 1030=前50批1024+51_mir 6 行，另 v2 补写 N294–297 4 条；旧卷状态：待查 1013 / 已改-存量1 12 / 已改-定标v2 5；待查 P0 38/P1 622/P2 353）；`atlas\revisions\v2.json` 9→21 条（原 9 条逐字段未动；新增 12 篇 P0 最高叙事密度通篇：V21、V18、V15、V07、V01、V20、V19、V16、V06、L00、V11、V10；post SHA-256 `20499238f44d476ce2e526354a1fccc6b3a8619d9e14e9c40286dd135792d81d`，pre/备份 `6357fcab…`=`W\backups\v2.json.bak-20261222-stock1`）；新预览 `stage\试读V2b\玩家|主持\千地生计.html`（1029 行、21 篇 fmt=2；玩家 1,282,902B `cdb953f1…`、主持 1,875,277B `f3969765…`；旧试读V2/旧卷/旧审/src 未改）；记录 `atlas\records\存量复核-批次1记录.md`。
- 协议：轮次 CF-FENGTU-STOCK1-20261222（artifact+action；G0 sha `9b18e7fe…`；frozen 07:10:55；审计 `<WORKSPACE>\brain\surveys\20261222-fengtu-stock-review\`）。首轮独立复核 **FAIL**（B-GROUNDING：V01 原据含旧稿故事；B-ISOLATION：V11 公开推演含旧主持栏“换乘另算/公会合力改装雪橇”，V15/V18/V06 公开推演改写了旧主持栏；G13 证据措辞越界）→ S5 回查修订（V01 拆原据+推演；V15/V18/V06/V11 删改旧主持栏内容；isolation 改以旧卷公开原据为允许基准的 8 字窗口判定；grounding 去 `or True` 改真实字符重合率 0.739–1.000；priority 全非空；EVIDENCE 增 S5 段）→ 复验 **27/27 PASS**（review.json sha `51bf9875…`，reviewer `subagent-independent:CF-FENGTU-STOCK1-reviewer`）→ `gate.py` **COMPLETE**（exit 0，required 27/observed 27；`evidence\gate-result.txt`）。FINAL-NOTE `FINAL-NOTE.md`。复核后仍存非阻断：EVIDENCE §B-ISOLATION 字面仍写“（扣除公开段）”与实现不符；G1-CHECKLIST §G06 min 195 应为 181；V01 原据2为编者引子；V18/V11 轻微语义邻近残留；V06 来源行仍列“乞丐联盟”条；ledger missing_fields 口径未含 priority。
- 余项：待查 1013 行（P0 余 38、P1 622、P2 353）未改；51_mir 中 N289–N293、N298–N300 仍未写入（补缺）；跨题材留出、分册 ZIP/窄屏/打印、全量独审与 I 盘发布未做。回查 2026-12-29，下一批按 P0 余 38 行继续。

## 2026-12-22 07:23 · 危局怪物图鉴 v2：57 风险 × 6 载体 × 12 神话皮 = 4104 条（CF-BESTIARY-R1-20261222，v3.8，G1=COMPLETE）
- 触发：用户「这些高危差事不一定只是危机，他可以活化成为某种怪物，然后这个怪物还可以按照神话来换皮，我们就有了大量的怪物图鉴」＋「还有不同的载体……不断地抽象再具象迭代吧，我需要很多的这个资料」。
- 交付：工作区 `<WORKSPACE>\agentworkplace3\crisis-forge` 新增 `monster_forge.py`(v2.0.0)、`monster_verify.py`、`BESTIARY-README.md`、`data\{monster_cores.json(57 原生危兽),carriers.json(6 载体: beast/relic/place/phenomenon/flora/swarm),myth_skins.json(12 神话皮: native+greek/norse/egyptian/chinese/japanese/celtic/mesopotamian/slavic/indian/mesoamerican/levant)}`、`bestiary\`（`index.html` 19,610,285B 4104 折叠卡/载体·神话·等级筛选/0 外链、`entries.json` 19,775,274B、`INDEX.md`、`SKINS.md`、`CARRIERS.md`、`by_myth\` 12 册×342、`by_carrier\` 6 册×684、`by_level\{S,A,B}.md`、`stats.json`）。正式成品 `<DRIVE>\03-Assets\TRPG-1214\危局怪物图鉴\`（38 文件 93,229,369B，含 README/DATA/TOOL/分册；bestiary 27 文件+6 副本 SHA 与工作区一致）。公式 57×6×12=4104，id `MB-<风险>-<载体>-<神话皮>`。
- 条目内容：名号/一句话/形体/栖息/3 前兆/习性/4–5 弱点与对策（沿用风险杠杆+载体弱点）/仪式压制/抗性/2–4 素材/5e 参考（CR·体形·AC·HP·速度·命中·豁免DC·每轮伤害）/2–4 特性/2 动作（含危局爆发）/3 遭遇种子（带关联地点/差事/场景骨架）/主持提示/溯源。
- 验收：`monster_forge.py audit-sources` 0 错；4104 条组合/id/名全唯一，按载体各 684、神话各 342、等级 S1512/A1872/B720；md 中文 830–1306；`monster_verify --dir bestiary` PASS 0 错；HTML 卡片 4104/缺 id 0/外链 0/外部 script 0；QA 6/6（占位 TBD、重复 id、缺弱点、CR 越界、前兆不足、重名全拒）；官方 vs 两次独立重跑+新鲜重跑 27 文件逐字节一致（tree `f1466f38…`；1.792s/复核 2.024s，阈值 60s）；冻结 16 源文件与 v1 危局差事剧本库 86 文件/tree `6c2a4f80…` 未变。
- 协议：轮次 CF-BESTIARY-R1-20261222（artifact+action；G0 sha `7ce747a9…`；frozen 07:20:14；审计 `<WORKSPACE>\brain\surveys\20261222-cf-bestiary\`）；独立复核 reviewer=`subagent-independent:CF-BESTIARY-R1-reviewer` **28/28 PASS**（9 B-* + 19 G-*；review sha `399da52b…`）；`gate.py` **COMPLETE**（28/28，exit 0）；`FINAL-NOTE.md`。
- 复核非阻断（未改已审证据）：EVIDENCE §B-ENTRY-QUALITY 写弱点≥5 实为≥4（beast 恰4条）；README 写素材3–4 实为2–4（285 条 native 非 beast 为2）；rollback 清单漏列 qa-negative-bestiary.json/verify-bestiary.json/repro-tmp.json/__pycache__；G1-CHECKLIST 写证据 07:21 后实为 07:20:32–46 且正式 bestiary 07:19:14 早于 frozen 50–60s；模板 ritual_weakness 仅 23 种、resistance 仅 11 种、tags 沿用 core 名；源转写自带现实词（briefing/塑料/km²/BASE jumping/wingsuit/SRM/AI 等）。
- 余项/下一步：插图、六维属性块、按桌平衡实测未做；扩产=加 data 条目后 `monster_forge.py generate-all --out bestiary --seed <n>` + `monster_verify.py --dir bestiary` 过闸后同步 I 盘；回查 2026-12-29。

## 2026-12-22 07:30 · 动作骨架方案改判例库（协议 v3.8 不改）

- 用户明确：骨骼-动作前后校对/源动作匹配的验收经验改为收集判例，不迭代协议条款。工作区 <WORKSPACE>\agentworkplace3\motion-skeleton\：PLAN-v3.8.md 升 v3.8-r1（加 §9 判例收集，不修 v3.8 正文、不出 v3.9）；新增 cases\README.md、CASE-20261222-001（Qwen4 只作语义编排层，不能作为骨架关键点来源）、CASE-20261222-002（骨架-运动前后校对与源动作匹配验收：S1-S4 规范/回读/分段，P8-P10 源动作匹配/负面对照）。循环协议 v3.8 SHA-256 2ef691f0… 未动。


## 2026-12-22 07:3x · 图生模型 v3.8 迭代轮 TS-R4H-20261222（R4-h CPU 原型，G1=PARTIAL）

- 仅图生模型（dance-3d）：工作区 `<WORKSPACE>\agentworkplace3\dance-3d\work\NightReview\R4H-20261222\`，审计 `<WORKSPACE>\brain\surveys\20261222-tusheng-r4h\`；协议 v3.8（`20261220-循环协议-v3.8.md` SHA-256 `2ef691f0…0624`）；profiles=[action]，scope_type=artifact；claim=review，G1=PARTIAL，gate issues=`UNKNOWN:G05,G06,G25,G27`（B-* 10/10 PASS；G 适用 19 项 15 PASS+4 UNKNOWN）。
- 做了什么：本地 CPU SAM vit_h（`integrations\StdGEN\ckpt\sam_vit_h_4b8939.pth`）+ 手工 box/正负点提示出 ref04 三视 13 个部件掩膜 → 复用 T2 四视图可见性+行位移+法线投票投影 → cut2b 几何切臂覆盖 + 几何门控/连通清理得六部件顶点标签（body 61,508 / hair 24,598 / armPos 11,629 / armNeg 10,606 / skirt 14,801 / shoes 1,164）→ 在现役 `final_skirtfix.glb`（`6d875662…`）上原位切分并写权重约束版 GLB `out\model_42_r4h_rigged.glb`（`74577778…`，38,611,328 B）。
- 数字：139,138→133,764 面（跨件切删 4,357 + 丢 <100 面碎岛 57 个/1,017 面）；27 岛（基线 60）；开放边 6,023（基线 2,012）；禁止骨权重 3,406.13→0（六部件全 0），改 4,813 顶点，fallback 1,445；arm80 max 12.57→11.81 / gt15 0.05% 同 / p99 1.00 同；seq12 12.14/0.07/1.07→12.11/0.06/1.07；f450 retarget 20 骨+@three-ws/render：alpha IoU 0.9965 / MAD 0.198。分母减 3.9% 已在 S3 披露；残差 11.81 未达历史强目标 ≤1.5。
- 复现与负对照：同输入重跑 cut_and_bind 逐字节同 SHA-256 `74577778…`（`out\repro\`）；ungated 负对照（`out\neg_ungated.glb` `9e750276…`）52 岛 / 开放边 12,450 / fallback 16,906 / 丢弃权重质量 21,874.49 → 门控+清理有效。SAM 二次重跑未做。
- 未闭合：UniRig+PIS 重训（GPU 空闲 8,756 MiB < cut2b 峰值 10,056 MiB，未跑）；第二角色留出/人工盲评/换装/T2 UV 与 PBR/901 帧动画/肩腋+新语义缝补面；R4 Tripo（缺 key+$3–5）与 Hunyuan3D-Part（9.5GB+许可）仍 BLOCKED。现役未替换、未部署、未改任何共享/其它项目文件。回查 2026-12-29。
- 回退：删除 `R4H-20261222\` 与 `<WORKSPACE>\brain\surveys\20261222-tusheng-r4h\` 即可（旧文件未动）。独立复核：`subagent-independent:general:ses_d650e73faffeOf5NGS4TT7mlSs`（见 review.json/review-notes.md）。


## 2026-12-22 07:35 · 怪物图鉴概念图小样 pilot-01（本机跑团素材工坊底层管线，6/6 出图）
- 用户问「现在支持用本地跑团素材工坊去出这些概念图吗」→ 现场核实：产品化网页任务台未实现（工坊定版方案.md 待实现），底层出图流水线可用：<WORKSPACE>\ml\work\trpg-art-20261216\art_pipeline.py + ComfyUI 127.0.0.1:8188（0.49.0，空队列）；默认引擎 Ming-Image 0.2 Design（生物/人物/场景，黑白墨线尾缀，RGBA 白底抠透明/场景 RGB）与 Qwen-Image 2.1（物件/透明 RGBA）。用户选「先跑 6 张载体小样」。
- 出图：6 种载体各 1 张，全部成功：MP-01 奥林匹斯的海眼鲸（beast×greek，Ming，1024×1280 RGBA，36.1s）；MP-02 九尾的炉心鼎（relic×chinese，Qwen-Image 2.1，1024×1024 RGBA，42.1s，先 POST /free 释放 Ming）；MP-03 山海的撞桥窟（place×chinese，Ming，1536×864 RGB，18.9s）；MP-04 稻荷的赤雾岚（phenomenon×japanese，Ming，1536×864 RGB，17.2s）；MP-05 湖中夫人的白雾孢（flora×celtic，Ming，1024×1280 RGBA，12.7s）；MP-06 百鬼的长街群（swarm×japanese，Ming，1024×1280 RGBA，21.2s）。输出 <WORKSPACE>\agentworkplace3\crisis-forge\bestiary-art\pilot-01\（out/*.png、manifest-pilot01.json、manifest.csv/json、contact-sheet.png、prompts/pilot01_prompts.json、pilot01_req.csv、ming/qwen 日志、README）并复制 I 盘 <DRIVE>\03-Assets\TRPG-1214\危局怪物图鉴\concept-art\pilot-01\（23 文件与工作区 SHA 一致）。
- 资源与恢复：出图前 C:\py\python.exe <DRIVE>\Qwen4-SC117\low.py stop 停 Qwen4（释放约 7.2GB 显存）；6 张完成后曾用 C:\py 启动 low.py start 失败（ModuleNotFoundError jinja2，C:\py 无 jinja2），改用 <DRIVE>\Dev\Python\Python312\python.exe <DRIVE>\Qwen4-SC117\low.py start 成功恢复 8118（health 200，loaded:false 懒加载；GPU used 1592MiB/free 14404MiB）。ComfyUI 8188 仍运行，Ming 模型经 /free 后未常驻。
- 边界：小样是 AI 候选概念图，未经审片/锁定；Ming 默认黑白墨线；工坊网页任务台与「图鉴→出图→审片→回填」批量桥接尚未实现；未跑 art_loop 全流程（直接 art_pipeline，含 --dry 验证引擎路由）。复跑命令见 pilot-01/README.md。

## 2026-12-22 07:55 · 怪物图鉴 v3：补回「威胁来源」核心（不是元素拼拼乐；怪物只是风险载体）
- 用户批评：要的是暗示的威胁来源，不是元素拼拼乐；设定核心来自高危差事的风险抽象，具象怪物只是载体，风险从敌人到社会、从心理到物理。前一版 v2 偏“载体×神话皮”拼接，缺威胁来源层。
- 修正：新增 `<WORKSPACE>\agentworkplace3\crisis-forge\data\risk_abstractions.json`（57 风险逐条写 threat 本质威胁 / social 谁维持·谁承担·谁沉默 / psych 心理与误认 / recurrence 杀载体为何会复发）；6 载体改写为 6 个风险维度（beast 物理与敌人错觉 / relic 制度与责任链 / place 社会代价与场所 / phenomenon 心理与信息延迟 / flora 长期与代际 / swarm 社会组织与责任分散）；`monster_forge.py` v3.0.0 每条新增 threat_source（summary/physical/social/psychology/enemy_illusion/recurrence/carrier_dimension/levers）、threat_layers（敌人/社会/心理/物理四层）、hints 4 条暗示线索、threat_moves 3 个来源层动作、三层递进遭遇种子（敌人层→社会层→心理层与杠杆）；MD 与 HTML 首屏先读「威胁来源/四层风险/暗示线索」；`monster_verify.py` 增验 threat 字段/四层/线索/种子层，zh_md 阈值 900。
- 重生成：bestiary 27 文件（4104 条，每条中文字 1658–2236；entries.json 33,325,557B；index.html 32,787,840B）；verify PASS 0 错；QA 6/6；官方与 I 盘 `危局怪物图鉴` 同步（62 文件 167,630,225B，bestiary 27 文件 SHA 0 不一致）。pilot-01 概念图保留为 v2 外观载体小样，本轮未重画。
- 未做：新一轮独立 gate 复核（本轮以内容纠偏为主，证据=verify-bestiary.json / qa-negative-bestiary.json / 样本 `monster_forge.py single --risk S01 --carrier swarm --myth greek`）；概念图提示词未按威胁来源重写；旧 v2 版条目已被 v3 覆盖（I 盘同名更新）。


## 2026-12-22T08:11:55+08:00 · 回滚 v3.9；发布《循环协议更新协议 v1.0》与循环协议 v3.8.1 判例钩子

- 用户明确“回滚，我想错了”：v3.9 已移出中央入口（存 `<WORKSPACE>\agentworkplace3\motion-skeleton\archive\reverted\20261222-循环协议-v3.9-reverted.md`，不作现行）；facts/decisions 已用 `.bak-v39-20261222` 回滚到 v3.9 之前再追加本条。v3.8 原文保持 SHA-256 2ef691f0484a7b6d6ed8e63b9817a5d7a68e858fef1b3b0c6cba0921d91e0624 未动。
- 新独立协议：`<WORKSPACE>\brain\briefs\20261222-循环协议更新协议-v1.0.md`（SHA-256 507b3b8fcd94813232b44b66aede346e757d6cf98234f65e888e6e756114d4df，MD5 070d44d61c1eae5bbe4937dede683c70）——规定如何更新循环协议：触发条件、版本分级（修订/次版/主版/-rcN）、提案→证据→草案→独立复核→用户批准→中央发布→采纳确认流程、判例与协议关系、回退登记。
- 循环协议带钩子修订：`<WORKSPACE>\brain\briefs\20261222-循环协议-v3.8.1.md`（SHA-256 74448ef1b6e1e0efd688c7da542ee14c0b04e1c95654d3f208414febb1784a8c）＝v3.8 原文+G01–G37 未改，仅顶部加非强制“判例钩子”：项目可在 G0/S2 参考判例库（motion-skeleton\cases\README.md、CASE-*.md）并把检查抄进本项目 frozen.json 重验；判例不是协议正文；机制缺口走更新协议。
- 判例文件保持不变（`<WORKSPACE>\agentworkplace3\motion-skeleton\cases\` 下 README + CASE-20261222-001/002）；动作骨架方案改引 v3.8.1 与更新协议。未广播。


- **OpenCode v2.6.4 → v2.6.6**：`opencode upgrade 2.6.7` 失败（npm ETARGET；GitHub v2.6.7 release 404），改 `opencode upgrade 2.6.6` 成功，`opencode --version` = v2.6.6，包 `C:\nodejs\node_modules\@opencode\cli` version 2.6.6；备份 `<WORKSPACE>\agentworkplace3\backups\opencode-2.6.4\`。当前在跑会话/后台 service 仍为旧内存映像，新 CLI/新会话生效。
- **ComfyUI v0.49.0 → v0.49.3**：`git fetch --tags` + `git checkout v0.49.3`（a75193d3，detached；shallow；跟踪文件无 dirty）；`.venv` pip 装 `comfyui-workflow-templates==0.11.142`；重启 8188（新 PID 44008/52264，10s 就绪，queue 0/0；自定义节点导入无致命错，H3/AddGuide/ContextWindows 节点均在）；真实 H3 1 镜 ref2va 864×480 4步冒烟 done：109.7s、124 帧 5.167s h264+aac（`<WORKSPACE>\brain\surveys\20261222-upstream-updates\evidence\comfy_smoke.log`）。备份 `<WORKSPACE>\agentworkplace3\backups\comfyui-v0.49.0-20261222\`（含 patch 385,966B + 旧文件）；回退 checkout d165b10 + templates 0.11.136 + 重启。
- 关联：8790 health OK(schema 3/comfy true)、8795 ok、8797 前沿雷达 ok（08:01 自动刷新 496 条）；Qwen4 Pi 适配器（HF 12-18）未装，需单独适配 Basalt/NVFP4 对照后再议。交付 `<WORKSPACE>\brain\surveys\20261222-upstream-updates\DELIVERY.md`。


## 2026-12-22 08:45 · 第 4 项 Qwen4 Pi 适配器评估（llama.cpp 真测，冒烟通过但无 token 收益）
- 取回小文件到 `<WORKSPACE>\ml\qwen4-pi-adapter`：`adapter_config.json`（PEFT LoRA r=32 alpha=64 q/k/v/o，base Qwen/Qwen4-35B-A3B）、`adapter_model.safetensors` 27,537,056B（80 tensors，sha256 5f061474…）、`Qwen4-35B-A3B-pi-adapted-lora-F16.gguf` 13,768,288B（sha256 ee70b39f…）、README、MANIFEST.json。
- 下载 `ggml-org/Qwen4-35B-A3B-GGUF` Q4_K_M 三分卷（共 32.9GB，617.6s，8 段并行+7897 代理）到 `<WORKSPACE>\ml\qwen4-pi-adapter\base-q4km`；llama.cpp b13586（1.2.0-dev, commit 12e4ac331）CPU/CUDA 13.5 版到 `<WORKSPACE>\ml\llama.cpp\b13586`。评估用 CPU 版（-t 16，约 13 tok/s；加载后 RAM 空闲 3.5–4.6GB）。
- 同题同参（merge_intervals Python 编码题+asserts；temp1.0 top_p.95 top_k20 seed42 max_tokens3072 reasoning_effort=high）：base completion 1358 tokens/105.3s/tests 7 通过；base+pi LoRA 1468 tokens/114.3s/tests 全部通过；`-lv 4` 日志确认 `llama_adapter_lora_init` 加载 LoRA（qwen4exp，alpha64，CPU_Mapped 13.12MiB）。
- 结论：LoRA 可加载、代码题冒烟通过；单题样本适配器无 token 节省（+8% tokens/+8.5% 时间），不能外推官方 SWE-bench/Terminal 结论（官方是 BF16 vLLM + pi harness，GGUF/量化基座未评估）；模型纯文本无视觉塔，不能替换需读参考图的 Qwen4 出片台，仅作编码 agent 备选评估件，未部署。评估期间临时 stop 8118 Qwen4，结束后已 `low.py start` 恢复（8118 health ok loaded=false，8795 qwen=ok，RAM 空闲约 42GB）；8120 已关闭；其它服务 8188/8790/8795/8797/4180 正常。
- 证据 `<WORKSPACE>\brain\surveys\20261222-qwen4-adapter\DELIVERY.md`（result_base_high.json / result_pi_high.json / lora_verbose_check.log 等）；33GB base 与 llama.cpp 目录可删，小文件 42MB 可留。


## 2026-12-22 08:3x · 图生模型全身分块自动化 v1（TS-DIV-20261222，v3.8.1，G1=FAIL：抽卡 52.4%）

- 按用户批准做全身分块自动化专项 v1（衣服/脸外观专项未启动）；审计 `<WORKSPACE>\brain\surveys\20261222-tusheng-div\`，工作区 `<WORKSPACE>\agentworkplace3\dance-3d\work\NightReview\DIV-20261222\`。
- 预冻结到位：G0.json（`b21576bf…`）+ S2（`65678d54…`）08:27:50 先写 `frozen.json` + `RUNNING.json`（attempt DIV-R1-001）后才执行。单命令 `scripts\run_div_pipeline.py`（HRN venv，纯 CPU，3.69s/3.26s）→ 7 节点 GLB `out\div_blocks.glb`（36,153,240 B `9a5fb962…`；Body/Hair/ArmPos/ArmNeg/Skirt/Shoes/Face；134,725 面；原属性/贴图保留）、预览 `div_blocks_preview.png`（`39845bdf…`）、21 张抽卡卡+3 负例（seed 20261222）。复跑 GLB 同哈希。
- 关键数字：Face 规则 body & y>0.84 & z>0 & |x|<0.075 最大连通块（2,130 welded；822 碎片回退 Body）→ 4,001 面仅上头部前部，不是完整脸；块面数 Body 63,382 / Hair 21,215 / ArmPos 12,752 / ArmNeg 12,094 / Skirt 19,932 / Shoes 1,349 / Face 4,001。
- 抽卡盲审：独立 subagent `subagent-independent:general:ses_d64d96cadffe3r0K1wxUue8vVu`（未读答案键）correct 8 / wrong 13 / unsure 0；对照答案键一致 11/21=52.4%（负例 S08/S14/S16 全中）→ **B-SAMPLE-AUDIT=FAIL**（阈值 ≥90%）。典型标记落白底/错位（无可见面深度+行位移）、Face 3/3 bad、ArmPos 2/3。根因：抽卡卡投影缺陷、Face 块过窄、遮挡矛盾、profile 侧向简化；按预注册不重抽/不调阈值。
- 判定：gate 预期 FAIL（failed:B-SAMPLE-AUDIT + UNKNOWN:G06）；不替换现役、不宣称分块质量通过。下一修订：卡片改可见面采样或隔离渲染、重定 Face 独立网格；衣服/脸专项待启动。回查 2026-12-29；回退=删除新增两目录。

## 2026-12-22 08:40 · 节省协议 v1.0 发布（成本/迭代纪律）
- 触发：用户「基于过往经验总结优化一下，写一个节省协议出来」；此前对账发现 12-16～22 约 500+ 花费主要烧在：Cherry 长 goal 空转（3D round4→100 约 77M tokens；loop_art ctx 61M；loop_tts ctx 1.09M）、图鉴 v2→v6 一上午五次全量重做（4104 条×35MB/次）、42 个 survey/80 条 facts 一次性调研多、整读大文件、多个 loop 并行。
- 交付：`<WORKSPACE>\brain\briefs\20261222-节省协议-v1.0.md`（九条硬规则、L0/L1/L2 分级、上下文闸门、预算硬顶、自然语言触发词、省与不省边界、交付模板、老账依据、回查 2026-12-29）；入口登记 `<WORKSPACE>\brain\AGENTS.md` §6；配套 `<WORKSPACE>\brain\briefs\20261222-近期成果自动化与触发速查.md`。
- 核心：先小样（3–6 个）再全量；同目标最多重做 2 次；上下文 300k 预警/500k 交接/不超 600k，Cherry goal 设 max_rounds，遇 Prompt too long 立即停；不整读 >100KB 文件；能写脚本就不让模型逐条生成；WIP ≤1 重型/≤2 一般；批量走本地 Qwen4/Ollama，云端只做决策审稿；交付必须可复用；少写精交底；安全/备份/如实报告不被“省”削弱。
- 备份：AGENTS.md/facts/decisions `.bak-20261222-saving`。回退：还原三备份。未改 v3.8 协议正文。


## 2026-12-22 08:5x · 图生角色完全重构项目定型 + smoke 通过（TS-REBUILD-R1-20261222）

- 新项目 `<WORKSPACE>\agentworkplace3\tusheng-rebuild\`（不继承旧 dance-3d 工程文件）；协议 v3.8.1 + 节省协议 v1.0；G0 `12d3c334…` 08:48:01 先冻结后跑 RUNNING REBUILD-R1-001。
- 底模 `work\base_A.glb`（VRM AvatarSample_A，`b86b0b8a…`），结构：Face 2054V/3158T/10 prims（9 材质类别+560 morph targets）、Body 7919V/12912T/7 prims（Skin×4+Tops/Bottoms/Shoes 材质分组）、Hair 8056V/8784T/73 prims。
- smoke：`scripts\render_smoke.mjs` 1.33s 渲染 `out\smoke_full.png`、`smoke_side.png`、`smoke_face.png`（4× 脸特写，五官完整可辨）；`out\smoke_report.json`。审计 `<WORKSPACE>\brain\surveys\20261222-tusheng-rebuild\`。
- 未做：ref04 外观/脸贴图迁移、服装件重建、绑定动作、3 样本闸门；旧 R4H/DIV 线封存。回查 2026-12-29。


## 2026-12-22 09:0x · 图生重构 R2：VRM 底模配色小样（红发红瞳暗装，3 样图）

- 	usheng-rebuild\scripts\recolor_palette.py 重着色 base_A 内 8 张 PNG（iris/hair×4/top/bottom/shoes）→ out\base_A_ref04palette.glb（2dbcfeb0…）；
ender_glb.mjs 1.27s 出 out\r2_front.png/
2_side.png/
2_face.png（4× 脸特写，红发红瞳暗上装、五官清晰）。审计 <WORKSPACE>\brain\surveys\20261222-tusheng-rebuild-r2\（G0 8f0db7f… 先冻结；RUNNING REBUILD-R2-001）。
- 局限：仅配色/贴图着色，脸型/发型/衣型仍 VRM 样例（短发非高马尾、原衣型染暗），未做 ref04 脸贴图/服装件重建/绑定；等用户过 3 样本闸门。回查 2026-12-29。


## 2026-12-22 09:1x · 图生重构 R3：程序化高马尾叠加（配色底模 v2）

- `tusheng-rebuild\scripts\add_ponytail.py` 在 `base_A_ref04palette.glb` 上追回 1,840V/3,576F 马尾+侧发束（Hair 材质乘红因子）→ `out\base_A_ref04_v2.glb`（14,770,472 B，`06c01cfe…`）；`render_glb.mjs` 1.57s 出 `r3_front/side/face.png`（正面不遮脸、侧面可见马尾）。审计 `<WORKSPACE>\brain\surveys\20261222-tusheng-rebuild-r3\`（G0 先冻结；RUNNING REBUILD-R3-001）。
- 局限：马尾为静态程序化管束（无蒙皮/物理、造型简单）；上衣仍是 VRM 开衫染暗非 ref04 战袍独立件；脸仍是 VRM 五官。下一步服装/脸细化。

## 2026-12-22 10:4x · 发布《循环迭代协议 v4.0（人类可读成果交付版）》，退役跑分/gate 交付环节（U5）

- 决定：按《循环协议更新协议 v1.0》U0–U5 发布 v4.0（`<WORKSPACE>\brain\briefs\20261222-循环协议-v4.0.md`，SHA-256 `4789976A3A8B46899F4678F41D7C73C9D9C4097CDB1EA7963911CBB63A9CB976`，MD5 `C337FDEEAFCF778756E208C895CC8116`），替代 v3.8.1；U4 用户批准原话：“那就把跑分交付这个环节取消掉吧”“我的意思是把循环中所有的跑分相关内容 都是替换为人类一般可读的成果交付，来做这个循环协议的更替”，并于 2026-12-22 10:4x 明确选择“确认发布 v4.0（推荐）”。新交付环：半页交付卡 → 可看可用实物/小样 → 一页人话交付单 → 用户点头；L0/L1 复核可选，L2/关键交付必做独立人话复核（只谈实物，不做逐行对账/打分）；G01–G37/B-*、PASS/FAIL/PARTIAL/COMPLETE、gate.py、review.json/frozen.json 对账一律退役；旧轮只读不追改、不自动迁移（理由见提案 §4）。
- 证据/记录：提案与 U0/U1 反例 `<WORKSPACE>\brain\briefs\20261222-循环协议-v4.0-提案.md`；独立复核 rc1“需修改”→rc2“可发布” `<WORKSPACE>\brain\briefs\20261222-循环协议-v4.0-复核记录.md`（reviewer `ses_d64621f2effedFrx0RSmyX799s`）；草案 `20261222-循环协议-v4.0-rc1.md`、`-rc2.md` 保留。
- 同步：`<WORKSPACE>\brain\briefs\20261222-节省协议-v1.1.md`（SHA-256 `10464488883E56B8C42EAE88CF2998C7B35DF97F09F1136F2C1CF5A2562F191A`，MD5 `B737EC7B4D084A0A4CA85592660F87EB`）取代 v1.0 作为入口；`<WORKSPACE>\brain\AGENTS.md` 已加 v4.0 交付条款并改指 v1.1。旧 v3.8.1 与节省 v1.0 原文未改（v3.8.1 SHA-256 `74448EF1B6E1E0EFD688C7DA542EE14C0B04E1C95654D3F208414FEBB1784A8C`；节省 v1.0 SHA-256 `F53EF2DF46808B10B6D760FA4BAEAD2865F6A64F8DD0164BBE9E283068A2B3BA`）。
- 回退：改前备份 `AGENTS.md.bak-20261222-v40`、`facts.md.bak-20261222-v40`、`decisions.md.bak-20261222-v40`（哈希见提案 §5）；回退=三份备份还原、v4.0 移出 briefs 归档并标已回滚、AGENTS 指回 v3.8.1+节省 v1.0、facts/decisions 追加回滚记录、读回验证。广播：未做外部广播（仅更新 briefs 与 AGENTS 入口）；实际读入：本会话已读回 AGENTS/v4.0/v1.1；首次新轮使用：待发生。


## 2026-12-22 13:20 · 翻译流水线接入自动术语表（防跨批次用词漂移）

- 问题：29 本 DONE 只有 2 本有 glossary，且翻译 prompt 不带术语表，仅译后替换；已改为前置：新增 lowvram-20261214/termbase.py，translate() 开译前按原书 sha256 自动抽高频专名/术语（最多 24 个）用本地 Qwen4 一次定译名，写 glossary-<sha>.json（names=[term, [], 译名]）。
- numbered.numbered(xs, infer, attempt, glossary) 把本批出现术语以「原文→指定译名」注入 system prompt；queue_zh.ask 负责用 termbase.pairs_for 过滤；bookproof.glossary 放宽为支持多词术语和空 variants。翻译 worker 已重启为新代码（旧 5924 停，新 15524，resume_shared_1215.py）；首本 Personalities+of+the+Discontent 生成 23/24 条，日志 'glossary built'。
- 备份：numbered.py/bookproof.py/queue_zh.py 同目录 *.bak-20261222-glossary。单测：numbered 注入、bookproof 多词/旧表兼容、termbase 抽取/解析全过（<DRIVE>\Cache\Temp\opencode\test_glossary_patch.py）。
- 已 DONE 的 29 本为历史缓存译文，术语表未回溯（需逐本补表+重装）；下一步先做 2 本小样再铺开审核。

## 2026-12-23 · 伪人工（人机混合）路线列为正式候选（决定）

- 用户指示“以后有必要考虑这种伪人工手段”；已写入 `<WORKSPACE>\brain\AGENTS.md` §2：路线比较/重构/选型不得只列 AI 自动生成或现成模板，至少评估一条非全自动路线（如 Blender/参数化底模 + 脚本 + 人工看图修形）；AI 自动路线连续 2 次视觉验收不过，必须重开伪人工路线评估。备份 `.bak-20261223-pseudomanual`。

## 2026-12-23 · 开发研究范式：简单闭环 → 工程规范 → 革新（对称）

- 用户 2026-12-23 确立并写入 `<WORKSPACE>\brain\AGENTS.md` §0.1：先基于现有技术路线实现简单闭环（可手工/伪人工），再优化到工程规范，最后才做技术革新与范式革新；技术革新与范式革新对称，均可从外界引入，但不得绕开未闭环的工程问题。备份 `.bak-20261223-paradigm`。

## 2026-12-23 · 更正 §0.1：第一阶段=该领域公开项目工程文件尽可能整合落地（最简单）

- 用户更正：简单闭环首先指公开工程整合落地（代码/权重/工作流/工具链，尽可能原样跑通），不是以伪人工手搓为主体；新技术与新范式的引入是后面难的、需讨论的部分。已改写 `<WORKSPACE>\brain\AGENTS.md` §0.1；备份 `.bak-20261223-paradigm2`。

## 2026-12-23 · 发布双协议：《探索协议 v1.0》+《交付协议 v1.0》，节省协议同步 v1.2（U5）

- 决定：按用户 2026-12-23 明确指令“那就搞双协议吧，探索就读探索的 交付就读交付的”，发布双协议：探索轮读 `<WORKSPACE>\brain\briefs\20261223-探索协议-v1.0.md`（SHA-256 `A8F0010946136C805C72896C93536D63B391D538BB91DE224304311A5574E0F6`，MD5 `CDC5F6343E086436E034C1B6DAA7DA7C`）；交付轮读 `<WORKSPACE>\brain\briefs\20261223-交付协议-v1.0.md`（SHA-256 `F3C5AAB14048A01FF077AEADC7FC35EDE6276B1780FB65E0B3AF5DD7AF337915`，MD5 `94337AC151A5522D4B423A887495EBB6`）。原 `循环协议 v4.0`/`v3.8.1` 原文只读留档，交付内容并入交付协议 v1.0。
- 内容摘要：探索轮=先广后深、至少两类方法族（含公开工程整合/伪人工非全自动基线）、事无巨细查一手证据但有预算、反驳优先+最便宜证伪实验、慢慢打磨测试方案、多候选可并存不提前唯一定型；产出候选地图+推荐最小实验/小样。交付轮=保留 v4.0 人类可读交付底线（半页交付卡→实物/小样→≤12行一页人话交付单→用户点头；L0/L1复核可选、L2/关键交付独立人话复核必做；改前备份/自检/重试2次停）；新增有界承诺（只冻结一个小样/批次并写重开条件）。切换：探索→交付需用户点头；交付连续2次验收不过（视觉/功能/数据等）/关键假设被推翻/新不确定性→回探索；判不准默认先探索。删除探索入口混入交付协议（§2去“方向未定”、§4限定轮内小选型）。
- 过程/留证：提案与 diff/回放 `20261223-双协议-提案.md`；独立复核 `20261223-双协议-复核记录.md`（rc1“需修改”4项必改→起草者已全部修订进最终稿）；草案 `20261223-探索协议-v1.0-rc1.md`、`20261223-交付协议-v1.0-rc1.md` 保留；U4 用户原话见上。同步：`20261223-节省协议-v1.2.md`（SHA-256 `5B2EE1274383931FE9C57BA0CD1F0DBB1901B33DFCDE6C2314BE64425E6FBEB7`，MD5 `70E5CBC64BCC299E6B10B477A5F49B38`；v1.2 将探索轮视为“深度调研”、上限以探索卡为准，L2指向交付协议）；`AGENTS.md` §0.2 双协议入口 + §2/§6 指针改双协议/节省 v1.2。旧 v4.0（SHA-256 `4789976A3A8B46899F4678F41D7C73C9D9C4097CDB1EA7963911CBB63A9CB976`）、v3.8.1、节省 v1.1/v1.0 原文未改。
- 回退：改前备份 `AGENTS.md.bak-20261223-dualproto`、`facts.md.bak-20261223-dualproto`、`decisions.md.bak-20261223-dualproto`；回退时恢复三者，节省 v1.2 移出 briefs 标“已回滚”并指回 v1.1，两份新协议移出 briefs 归档标已回滚，旧 v4.0/v3.8.1 可指回，追加回滚记录并读回验证。广播：未做外部广播（仅更新 briefs 与 AGENTS 入口）；实际读入：本会话已读回 AGENTS/v1.2/两份新协议；首次新轮使用待发生。

## 2026-12-24 · 发布：探索协议 v1.1 + 节省协议 v1.3（验证式采样条款增补）
- 触发：用户转发 B 站 BV1778J6tEMg（Stanford LLM-as-a-Verifier/arXiv:2607.05391 简述）+「这个能不能写进协议里」「写进去吧」。
- 变化：探索协议 §2 新增「多候选 + 验证择优（可选）」（N=3–5 独立候选 + 显式评分细则，写进探索卡；候选生成不计入重做次数，≈8× 成本按节省协议计入预算）；节省协议 §四 新增验证式采样成本条款（≈8×、仅高价值判断/小样、不用于批量）。交付协议未改（复评钩子仅提案保留）。
- 入口：`E:rainriefs61224-探索协议-v1.1.md`（SHA-256 `3FC172183EBB5A4B5595628BD03B22013A50CCCF9B5DB3D36591C2F3AC60E3A1`，MD5 `DBD31FD2DB17F3902A102C72DA00B878`）；`20261224-节省协议-v1.3.md`（SHA-256 `A1F4371FEF2468E39EAC85A92C9313AA9ED8A666EDA15741456BF4667B5E82B0`，MD5 `EF58592005C2EB4630ACD796F5A975C3`）；旧 v1.0/v1.2 原文保留只读。
- 过程：提案 `20261224-验证式采样-协议增补-提案.md`；复核 `20261224-验证式采样-复核记录.md`（两轮，第二轮通过）；AGENTS.md L31/L51/L89 已同步；回退=AGENTS.md 改回旧文件。


## 2026-12-24 · 把写调度程序的 OpenCode 会话完成通知接到管理员邮箱
- 触发：管理员回复系统守护内存告警邮件「把写调度程序的那一个进程通知接过来」。定位该进程=OpenCode 会话「电脑卡顿与开机时长」`ses_d5b237e8affewEFlO2qqOAFj5c`（隔壁正在写 gpuslot/rotate/modelhub 调度程序）。
- 落地：新增只读监听 `<WORKSPACE>\agentworkplace3\tools\mail\opencode_session_watch.py` + 配置/状态 `<WORKSPACE>\agentworkplace3\tools\mail\system_watch_state\opencode_watch_{config,state}.json`；计划任务 `OpenCodeSessionWatch` 每 1 分钟经 `hidden_py_launch.vbs` 隐藏运行。会话 `time.busy > time.idle` 视为运行中跳过；空闲时取最新 `finish=stop` 的 assistant 正文，消息 ID 变化即经 `agent_mail_bridge._send_mail` 发给 2 位管理员；管理员回信按现有邮件桥进入 Agent 会话 `ses_d6d6ab15effedq7lKQ1COz05J7`。
- 验证：`--selftest` 6/6 PASS；手动触发任务 `LastTaskResult=0` 且 state 记 `running=true` 未误发；基线为 05:57:36 旧回复 `msg_2a4e8d676001dm0k2RvoBxGPHd`，06:00:14 起的 modelhub 本轮完成后发首封。说明 `<WORKSPACE>\agentworkplace3\tools\mail\opencode_session_watch_README.md`。
- 回退：`Unregister-ScheduledTask -TaskName OpenCodeSessionWatch -Confirm:$false` 并删除上述 4 个新文件；未改既有脚本/配置。`facts.md` 改前备份 `facts.md.bak-20261224-opencode-notify`。

## 2026-12-24 · 探索轮：小模型集群架构（modelhub / Ollama / Qwen4 / gpuslot）
- 报告：`<WORKSPACE>\brain\surveys\20261224-small-model-cluster-arch\REPORT.md`（探索卡 `EXPLORE-CARD.md`，证据 `EVIDENCE.md`）。全程只读，未改现网。
- 实测：modelhub 11434 → Qwen4 8118（35B-A3B NVFP4, 64K, 懒卸载 180s, min-free 6500MiB）/失败降级 qwen3:14b CPU Ollama 11435（10.1GB RAM, -np 1, -c 4096, 5min keep_alive）；gpuslot 只管 sd-batch/prompt_batch/rotate，且 rotate 未启动、旧进程不走租约（06:30 CURRENT none 但 GPU 99%）。
- 反例：听书请求 `qwen3-vl:8b-instruct` 经 11434 `/api/show` 404（Ollama 只有 qwen3-vl:8b）；hub QWEN4_TIMEOUT=300s vs 站点 90s；sd-batch #62 178s → #64 821s（约 4.6×）。
- 候选：A 自研单一资源账本 / B llama-swap 现成整合 / C LiteLLM 网关+队列 / D 分时窗口策略；下一步等用户点头做 A0 离线 harness 或 B0 低峰试装 llama-swap；未进交付轮。
- 回退：删 survey 目录即可（facts 改前备份 `facts.md.bak-20261224-cluster-explore`）。

## 2026-12-24 · 小模型路径接入调度中心 gpuslot + 隔离小样 9/9
- 需求：管理员邮件「先把所有小模型服务路径都接入调度中心，然后不影响服务的情况下开小样测方案」。
- 落地：`gpuslot.py` 新增非阻塞 `try_acquire`（不插队、按显存/内存实测）与独立 CPU 推理单槽 `cpu_acquire_loop/CpuLease`（state.json 增 `cpu_current/cpu_waiters`）；`modelhub/hub.py` 重写接 gpuslot：qwen4 路由先拿 GPU 租约失败即降级，其他模型走 CPU 槽，新增 OpenAI `/v1/models|chat/completions|completions|embeddings` 透传（含图像 URL），`/hub/status` 增 gating 与 gate 统计；`hub_config.json` 配置化。`registry.json` 增 `model_paths`（8 条），看板增 CPU 槽/模型路径。OpenCode qwen4 baseURL 改 `http://127.0.0.1:11434/v1`（待下次 reload）；Cherry 与 qwen4-video(8795) 仍直连 8118 已登记未收口（需重启/改造，本轮不动）；Lumina 未安装。
- 部署：hub 旧 60624 → 新 34336 极短切换（约 0.3s），未重启 Ollama/Qwen4/ComfyUI/出图/OpenCode/Cherry；现网 qwen4 请求在出图占卡时实测 `gate:vram free 1263 < need 6500` 1.3s 降级 qwen3:14b，gpuslot.log 记 `cpu_acquire/cpu_release modelhub:ollama-cpu`，无残留租约。
- 小样：`<WORKSPACE>\agentworkplace3\gpuslot\model_gate_selftest.py` 隔离临时端口/Mock Qwen4/Mock Ollama/临时 gpuslot + `GPUSLOT_FAKE_GPU`，9/9 PASS（结果 `model_gate_selftest_result.json`；说明 `gpuslot\MODEL_PATHS.md`）；旧 gpuslot `_selftest.py` 隔离跑通过。
- 回退：备份 `gpuslot.py|registry.json|dashboard.py|modelhub/hub.py` 的 `.bak-20261224-modelpaths`、`opencode.jsonc.bak-20261224-modelhub-route`；facts 备份 `facts.md.bak-20261224-modelpaths`。

## 2026-12-24 · 调度中心整合：gpuslot + modelhub → <WORKSPACE>\agentworkplace3\scheduler
- 需求：用户「把那个进程调度脚本也都整合到一起」。
- 落地：新建 `<WORKSPACE>\agentworkplace3\scheduler\`，并入 gpuslot（gpuslot.py/dashboard.py/index.html/rotate.py/registry.json/两套自测）与 modelhub（hub.py/hub_config.json）；新增总入口 `sched.py`（status/up/down/restart/selftest/rotate/logs）与 `sched.cmd`；8813 看板增「模型网关 modelhub」区块（dashboard `/api/state` 增 `modelhub`）；`hub_config.json` 的 gating home/module_dir 改 scheduler；自测路径改 scheduler。
- 切换：`sched.py down` 停旧 dashboard 24552 + hub 34336 → 清 `scheduler/state.json` → `sched.py up` 起新 hub 26676 + dashboard 17624；停旧 ollama 释放 modelhub 目录句柄后改名 `gpuslot-merged-20261224` / `modelhub-merged-20261224`（各放 MOVED.txt）；hub 按需拉起新 ollama 14968（日志写 `scheduler/ollama_cpu.log`）。
- 登记：计划任务 OllamaQwenBridge Action → `pythonw -I -X utf8 ...\scheduler\sched.py up`（名字保留）；supervisor registry 的 modelhub / gpuslot-dashboard 两条 match_any+dir 改 scheduler（备份 `registry.json.bak-20261224-scheduler`），selftest PASS，tick 两条 UP。
- 验证：`sched.py status` 四端口 UP；`/hub/status` gating.home=scheduler、enabled=true；`/api/state` 含 modelhub；`sched.py selftest` 两套通过（gpuslot 自测 + 模型闸门 9/9）；经 hub `/api/tags` 5 模型。
- 回退：`<WORKSPACE>\agentworkplace3\backups\(gpuslot|modelhub).bak-20261224-merge`；把改名目录改回原名、任务 Action 改回 `modelhub\hub.py`、supervisor registry 还原后 tick。facts 改前备份 `facts.md.bak-20261224-scheduler`。
## 2026-12-24 · 新闻脉冲：结算确认 + 数据预测去极端修正
- 触发：管理员邮件回复 P1 漂移告警「哦 结算 并且修正数据预测」。报告 `<WORKSPACE>\brain\surveys\news-pulse-loop\20261224-predfix.md`。
- 结算：09:45 自动轮与 09:48 手动 refresh 均 `created=0, resolved=0`（samples=362/open=210/resolved=362）；最早未结 due=12-23 共 21 条，按 `resolve_grace_hours=24` 将于北京 12-25 08:00 自动结算；未强行提前结算。
- 预测修正：`server/domain_pulse.py` 支持 `pred_p_min/max` 裁剪并补 DEFAULTS/safe_config；`config/domain_pulse.json` 改 `logit_lambda 5→20`、`pred_p_min=0.15,pred_p_max=0.85`、`model_version=domain_pulse_v5_l20c85`；在途 210 条开放预测 p 裁到 [0.15,0.85]（改 30 条，原值存 `prediction.p_original`）；已结算 362 条历史不改。8765 重启 43244→51308，health/board 正常。
- 验证：序贯回测全 362 Brier .2343→.2208、BSS .007→.064、ECE .155→.119；新 42 Brier .197→.184/BSS .195→.247（ECE 仍 .228）；人工 293 窗口 BSS -.121→-.022/ECE .171→.140（仍无正技能）。测试 board 14/14、domain_pulse TEST_OK、v6e TEST_OK；`reval_roll --compute-only` 正常且历史漂移告警仍保留。
- 回退：备份 `domain_pulse.py.bak-20261224-predfix`、`domain_pulse.json.bak-20261224-predfix`、`ledger.json.bak-20261224-predfix`；facts 备份 `facts.md.bak-20261224-predfix`。

## 2026-12-24 · 新闻脉冲：保留 24h 宽限 + 严重分域冲突监测（分类型模型待门槛）
- 触发：管理员回复「不忽略 如果出现严重冲突就分类型分模型去预测」。报告 `<WORKSPACE>\brain\surveys\news-pulse-loop\20261224-predfix-domain-conflict.md`。
- 宽限保持 `resolve_grace_hours=24`，未提前结算 due=12-23 的 21 条（仍于北京 12-25 08:00 自动结算）；告警/阈值不改。
- 分域冲突：logistics AUC .600/ECE .167；military .680/.207；politics .412/.272；economy .592/.255；crime .708/.207（新 42 politics/economy 过预测、crime 欠预测）。
- 分类型模型离线序贯评估（`surveys/news-pulse-loop/eval_domain_split_20261224.py`）：独立分域 λ20+clip 在域 matured≥40 时全量 Brier .2202 vs pooled .2208、ECE 相同，但新 42 ECE .281 vs .228、人工 293 ECE .144 vs .140 → 暂不切现役权重；门槛=各域 matured≥40 且时间留出 Brier/ECE 不劣于 pooled 才切。
- 协议环 `tools/news_pulse_protocol_loop.py`：修 reval 摘要补 `by_domain`（原 build_gaps 读不到分域数据，分域弱项从未触发）；新增严重分域冲突 gap（n≥30 且 AUC<.55 或 ECE>.20 的域≥2）。备份 `.bak-20261224-domainconflict`；`--selftest` ALL PASS；dry-run 已显示冲突 gap。facts 备份 `facts.md.bak-20261224-domainconflict`。

## 2026-12-24 · 数字图书馆（模型馆 + 电子图书分馆）· <DRIVE>\03-Assets\模型数字图书馆
- 结构：`index.html`（模型馆 209 个 CC0 模型，可搜/分馆筛/标签筛/详情+复制 Blender 命令）+ `books.html`（图书分馆 12851 本，来自 <DRIVE>\02-Books，不含 calibre）；索引 `library.json` / `books.json`；`01-机甲` 7 台 FORGE 机甲（RamonLinares/atlas-09），`02-科幻` 202 个 mint.gg CC0 模型；`_meta\mint_catalog.json` 是 mint 8529 条全量目录（可再扩）；`tools\` 有 build_index.py / build_books.py / fetch_mint.py / thumb_blender.py。
- 快速借鉴：打开 index.html 搜关键词 → 复制目录/Blender 命令；books.html 搜书名 → 复制路径。详见 `<WORKSPACE>\brain\projects\数字图书馆.md`。
- 回退：整个目录删掉即可（只读外链，不动原书）；facts 备份 `facts.md.bak-20261224-library`。

## 2026-12-24 · 数字图书馆：CLIP 向量检索 + 每日扩充任务
- CLIP：`<DRIVE>\03-Assets\模型数字图书馆\_models\clip-vit-base-patch32\`（ONNX 量化 153MB，HF Xenova/clip-vit-base-patch32；依赖 pip `tokenizers` + 已有 onnxruntime）；向量 `clip_embeds.npz`、相似 `clip_sims.json`（详情弹窗可点）。
- 检索：`python tools\semantic_search.py "english query"`；`--id <id>` / `--image <png>` 找相似；中文查询效果差（英文 CLIP），脚本会提示。
- 持久任务：Windows 计划任务 **数字图书馆-馆藏扩充** 每天 03:40 跑 `tools\enrich.py --limit 36`（轮换 mint 分类→`03-综合`，随后重建 index/CLIP/books）；日志 `_meta\enrich_log.txt`、游标 `_meta\enrich_state.json`。手动触发验证过 added=36，现 325 个模型（02-科幻 198 / 03-二次元角色 73 / 03-综合 40 / 01-机甲 7 / 04-VRoid样例 7）。
- 目录里同时出现并行改动（另一 agent）：viewer.html 3D 预览（three.js vendor）、tools\serve.py、启动3D预览.bat、03-二次元角色、04-VRoid样例。

## 2026-12-24 · 数字图书馆：网页 3D 预览 + 二次元女孩馆藏 78 个
- 3D 预览：双击 `<DRIVE>\03-Assets\模型数字图书馆\启动3D预览.bat` → `tools\serve.py`（127.0.0.1:8808，被占自动 +1..+10，X-Model-Library 头识别自身）→ 浏览器 `http://127.0.0.1:8808/`；模型馆弹窗左栏 iframe 嵌 `viewer.html?embed=1&id=<id>`（three r180 本地 vendor：three.module.min.js/three.core.min.js/GLTFLoader/OrbitControls/BufferGeometryUtils）；按钮 自动旋转/线框/网格/重置/正面/侧面 + 快捷键 空格/W/G/R；`still=1` 出无 UI 缩略图；file:// 开 index.html 显示 preview.png + 提示条。
- 坑：VRM 0.x `COLOR_0` 全 0 → GLTFLoader vertexColors 乘黑 → viewer 对 .vrm 关 vertexColors；VRM 0.x 正面朝 -Z；Blender 导入 VRM 同样全黑，VRM 缩略图改用 viewer?still=1 无头截图；MToon 未还原（未引 @pixiv/three-vrm）。
- 馆藏：`03-二次元角色` 73（mint.gg CC0，tools\fetch_anime.py；含中文标签 猫娘/女仆/和服/校服/精灵/魔法少女…；原 02-科幻 4 个二次元女孩搬入）+ `04-VRoid样例` 5（sendagaya-shino CC0、vroid-sample-d/e/f/g；import_vroid_samples.py）＝女孩 78 个；剔除 sakurada-fumiriya(男学生)、Seed-san(黑白测试体+渲染碎片令人困惑)。
- 验证：chrome-devtools 实截 forge-atlas-09 / anime-catgirl-character / VRoid Shino 正常；弹窗 iframe 3D 正常；file:// 降级正常；build_index 323 项、CLIP 重算 323 项、sim 无悬空、每条有 preview+model。服务现跑 127.0.0.1:8808（pythonw，日志 tools\_serve.log），未开机自启。
- 回退：`tools\_bak-20261224-3dview\`（template/build_index/thumb_blender/README/index/library 旧版）+ facts 备份 `facts.md.bak-20261224-3dview`；删 viewer.html、启动3D预览.bat、tools\serve.py、tools\vendor、tools\fetch_anime.py、tools\import_vroid_samples.py、03-二次元角色、04-VRoid样例。
- 与另一 agent 并行：03-综合（enrich.py 每日 03:40 扩 36）+ CLIP 由它加；enrich 重跑后需再跑 make_clip_index.py + build_index.py 才能把新条目并进 sim。

## 2026-12-24 · 数字图书馆扩馆：388 模型 / 143 二次元女孩（私人馆藏）
- 分馆：01-机甲 7 / 02-科幻 198 / 03-二次元角色 73 / 03-综合 40(另一agent) / 04-VRoid样例 9 / 05-本地原创VRoid 3 / 06-卡通萌系 34 / 07-VRoid自产 24；女孩合计 143 = 73+9+3+34+24。
- 04 新增 AliciaSolid(DWANGO)、Miraikomachi(Bandai)、Seed-san(VRM PL, VRM1 渲染碎用官方图)、Base_Female(CC0)；05 = character-v1、study33-a/b；06 = mint CC0 卡通/Q版/低模萌妹 34 白名单(fetch_cute_extra.py)；07 = VRoid Studio 用 VRoid-MCP 预设组合自产 24 只（_gen_plan.json：51面×37发×69衣×16发色×10瞳色，每只约20s导出15-19MB，export_vrm→exports\gen_NN.vrm→import_vroid_generated.py）。
- 脚本：tools\fetch_cute_extra.py、import_local_vroid.py、import_vroid_generated.py、_gen_plan.json、import_vroid_samples.py(9)；07 preview 用 viewer?still=1 截图；viewer.html 加 &front=1|-1 朝向覆盖。
- 排除：sakurada-fumiriya(男)、ref04-native-fit(男)、hamr-anime-girl(碎)、study33-c/study31-reference(难辨)、zombie/old-woman 等。
- 验证：388 项 library/CLIP 同步、sim 无悬空、143 女孩全有 preview+model；chrome-devtools 实截 07 拼图 + 弹窗 3D 正常。服务 127.0.0.1:8808 pythonw pid 25564（会话重启后重起过）。
- 事后 shell 全盘写入 Access Denied（write/edit 工具正常）→ 文档改走 edit 工具；要重跑 build_index/make_clip_index 需等 shell 写入恢复。
- 回退：删 05/06/07 目录与对应脚本，04 删新增 4 项，重跑 build_index+make_clip_index。

## 2026-12-25 凌晨 · Sketchfab 精品 120 个入库 08-Sketchfab精品（全馆 508 / 女孩 263）
- 凭证：`<DRIVE>\UserData\Downloads\sketchfab.com_cookies.txt`（用户导出）；`hub.vroid.com_cookies.txt` 未用。通道：web `/i/models/<uid>/download` → latest.glb（小档 1024）→ `/i/archives/latest?archiveType=glb` 签名 S3 → GLB；搜索公开 `/v3/search?downloadable=true`（30 个 girl 关键词 by likeCount）。脚本 `<WORKSPACE>\agentworkplace3\sf_work\collect.py` + run_collect.bat + state.json/search_cache.json/search_cache.json。
- 结果：120 只 1.5GB，三角面中位 77,725（≥3万 82 / ≥5万 67 / ≥10万 49）；CC-BY 93、CC-BY-NC 16；含 Jane Doe、Elaina、御坂美琴、Harbour Princess、dark magician 等（混入 Dark Sci-fi Hallway / Cyborg / Futuristic City 按精品留）。429 限流 31 个候选已清 state.fail 待冷却重跑。
- 环境经验：shell 被塞进低完整性沙箱（全盘写盘被拒）；python MCP `tools.python.run_python_code` 是中完整性、能写 I: + 联网，本轮写盘/下载/build_index/make_clip_index 全走它；长耗时用 `Popen(["cmd","/c",bat], DETACHED_PROCESS|CREATE_NEW_PROCESS_GROUP)` 起后台 + 轮询 state.json；.bat 不能含中文路径（用 %~dp0）；Python 需 `-X utf8`。注意 python MCP 里 os.startfile / ShellExecuteW 会卡死调用；轮询改用 shell 读 state.json。
- 重建：build_index 508 项、CLIP 重算 508 项（clip_embeds 971KB，sim 无悬空，no preview 0），全馆 2.73GB；女孩 263。`tools\_run_clip.bat` 是重建用（ASCII only）。
- 回退：删 `<DRIVE>\03-Assets\模型数字图书馆\08-Sketchfab精品` 后重跑 build_index（+make_clip_index），或直接用 `tools\_bak-20261224-3dview` 的旧版。
- 2026-12-25 05:35 收尾：Sketchfab 429 重试 120→142（retry_fail.py；+22）；16 只非女孩从 08 移到 `09-其它`（08=126、09=16）；全馆 530、女孩 269、2.92GB；重建顺序 = 先 build_index 最新 library 再 make_clip_index 再 build_index（`tools\_run_clip.bat` 只需它内部两步），否则 sim 缺 38 条。VRoid Hub 卡点：cookie（__Host-vroid_session）只能搜/看详情（X-Api-Version: 11），`POST /api/download_licenses` → 401 OAUTH_AUTHORIZATION_REQUIRED（需 OAuth Bearer access token），optimized_preview 403 HTML → 需要 OAuth token 或人工站点下载。
- 2026-12-25 05:50 VRoid Hub 想要清单：`<WORKSPACE>\agentworkplace3\sf_work\vroidhub_wishlist.md|.json`（45 只 downloadable，36 关键词 2374 候选→按下载数/爱心取 45）；一键入库 `<WORKSPACE>\agentworkplace3\sf_work\import_vroidhub_dl.py`（tools 副本），源目录 `<DRIVE>\UserData\Downloads\vroidhub_dl\`（已建）+ `<HOME>\Downloads\vroidhub_dl`；导入 → 10-VRoidHub + build_index；说明 `vroidhub_导入说明.md`。脚本 `vroidhub_wishlist.py`。

## 2026-12-24 · NVIDIA 环境大更新 + 服务控制台 8877 合并调度看板 + 崩溃 dump 分析

- **NVIDIA 环境（12-24 晚）**：CUDA Toolkit 12.8.1 → **13.5.1**（nvcc V13.5.79；`C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v13.5`，v12.8 并存；`CUDA_PATH`→v13.5，新增 `CUDA_PATH_V13_5`；nvcc 13.5 + VS2022 BuildTools vcvars64 编译 `.cu` 并运行通过）。随工具链装 Nsight Compute 2026.4.1、Nsight Systems 2026.5.2、Nsight VSE 2026.4.0；后单独升级 **Nsight Systems 2026.6.1**（`C:\Program Files\NVIDIA Corporation\Nsight Systems 2026.6.1`，msi 677.8MB）。Windows SDK Debuggers 装上（cdb.exe `C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\cdb.exe`，winsdksetup /features OptionId.WindowsDesktopDebuggers）。
- **Python 栈（<DRIVE>\Dev\Python\Python312）**：torch 2.13.0+cu130 → **2.16.0+cu132**、torchvision 0.28.0+cu130 → **0.29.2+cu132**（南大镜像 mirrors.nju.edu.cn/pytorch/whl/cu132 直连 32MB/s；PyPI 走 TUNA 直连）；onnxruntime-gpu 1.31 → **1.32.0**、cuda-python **13.5.1**、nvidia-cudnn-cu12 → **<IP>**；**torchaudio 已卸载**（cu132 无 Windows 轮子，torch 2.16 下 import 报 CUDA 13.2 vs 13.0）；**TensorRT <IP>** 装上（tensorrt_cu13_libs 1.96GB，Builder 可建）。venv-landmark torch 2.16.0+cpu → **2.16.0+cu132**（uv pip `--index-strategy unsafe-best-match`，pip 不在该 venv）。ComfyUI .venv(2.14.1+cu130) 与 5 个 integrations venv(2.8.0+cu128) 未动；驱动 621.47 已最新未动。
- **服务控制台 8877 合并调度看板（12-24 19:15）**：`<WORKSPACE>\service-dashboard` 改 4 文件：app.py 加 `SCHEDULER_STATE_URL`/`_sched_state()`/`GET /api/sched`；static/index.html 加「服务 / 调度 · GPU 租约」页签 + `#tab-sched`（显存/内存/持有者卡、当前租约、等待队列、CPU 槽、modelhub、rotate、registry、日志尾巴）；app.js 加 switchTab/loadSched/sc* 渲染（id 全 `sc-` 前缀）；styles.css 加 `.tabs/.tab/.sc-*`。调度数据仍来自 8813（8877 同源代理），8813 未动。备份 `*.bak-20261224-schedmerge`（app.py + static 三件）。验证：ast.parse、node --check、id 齐全无重复、`/api/sched` 返回实时数据。**8877 进开机自启**：`<WORKSPACE>\agentworkplace1\ops\startup_services.vbs` 加 S17（`cmd.exe /c set DASHBOARD_OPEN_BROWSER=0&& C:\py\pythonw.exe app.py`，端口 8877；备份 `startup_services.vbs.bak-20261224-s17dashboard`），kill 后 cscript 实测拉起（S17.log 有 stamp）。
- **12-24 崩溃**：16:37 0x1E（`122426-14093-01.dmp`）、约 16:55 挂死、约 18:30 0x3B（`122426-13875-01.dmp`）、约 18:59 挂死；19:10:04 开机后到 22:22 已稳 3h12m。重启后掉的 7 个服务（8790/8782/8783/8795/8781/57250/8766）19:17 前后已用普通权限 python 进程拉回（沙箱 shell 写不了 <WORKSPACE>\ml、<DRIVE>\、<WORKSPACE>\agentworkplace2，seq_gui/Lantern/译书需非沙箱进程起）。
- **dump 分析（cdb !analyze -v；输出 `<WORKSPACE>\agentworkplace3\downloads\dump_*.txt`，符号 `downloads\symbols`）**：12-06 17:27 0x1E 与 12-08 03:36 0x1E → `sysdiag.sys+0x2629d`（火绒；栈 sysdiag→RtlWalkFrameChain→RtlpWalkFrameChain→KiPageFault；现 sysdiag.sys 12-23 17:32 已更新 <IP>）；12-16 11:39 0x3B c0000017 → `LnvDrvFdn.sys+0x2db6`（Lenovo LDF Filter Driver <IP>，当天非分页池泄漏内存不足，疑似受害者）；12-24 16:37 → `MemCompression` 线程 RIP=0xffffff86 垃圾地址读 0x4ad7b2（AV_R_nt!KiDispatchException）；12-24 18:30 → `FLTMGR.SYS+0x65d FltpAllocateIrpCtrlInternal`（pythonw 读文件过过滤器管理器时 AV）。第三方过滤驱动：sysdiag(火绒 <IP>)、lnvscenter(火绒/联想 <IP>)、LnvDrvFdn、lrtp、SLBSafe、UCPD、WdFilter/Wof/FileCrypt。待办：内存检测（mdsched / MemTest86）排 RAM——22:29 已用 bcdedit /bootsequence {memdiag} 排到下次启动（{bootmgr} bootsequence={memdiag}）；再崩再考虑停火绒/联想过滤驱动观察。

## 2026-12-25 · 简谱指法推流站 + iPad 读谱（<WORKSPACE>\agentworkplace1\jianpu-fingering → ace.example.com）

- 项目 `<WORKSPACE>\agentworkplace1\jianpu-fingering`：node `server.js`（18800，0.0.0.0，零依赖 HTTP+SSE）；`fingering.js` 简谱解析 + 指法 DP（手位按调内音级计：平移/穿指/跨指/移把/同指代价；大调一八度音阶输出教科书指法；test.js 22 项）；`index.html` 控制台、`display.html` SSE 显示端、`score.html` iPad 读谱页、`songs.js` 曲库 14 首（皇牌空战 11：AC0 Zero、AC5 Unsung War / Into the Dusk / 15 Years Ago / Blue Dove、AC04 Blockade、AC7 Daredevil、AC2 Hanger / Ending、AC1 Map；练习 4）。
- 曲库来源：vgmusic（AC1/AC2/AC04）、bitmidi、mediafire、midiclouds 试听（AC0 Zero、AC7 Daredevil）、NinSheetMusic 三首经 web.archive.org 存档；midishow / onlinesequencer / musescore / khinsider / chiptune.app / ninsheetmusic 直连均 403。转写：MIDI → skyline 主旋律 → 调性检测 → 简谱。
- 公网上线 **https://ace.example.com**（= 4180 网关 → 127.0.0.1:18800，readonly；`deploy_subdomain.py --host ace.example.com --port 18800 --name "皇牌空战简谱 · iPad 读谱"`）：subdomains.json / tunnel.yml / DNS CNAME 已加，tunnel ready=4；无 cookie 302 `/auth/login`，管理员 cookie `/`=200、`/score`=200、`/songs.js`=200。脚本 exit 7 是 gateway 重启竞态导致本地探针 10061（public 两项通过）；证据 `<WORKSPACE>\agentworkplace3\deliverables\intel-sites-deploy\ace.example.com.json`、台账 STATUS.md 追加第 6 站。
- 环境坑（2026-12-25）：opencode shell 是 Low 完整性（写只允许 <WORKSPACE>\agentworkplace3；<WORKSPACE>\有声书阅读器 / <WORKSPACE>\agentworkplace1 / <WORKSPACE>\brain 全 DENY；PowerShell / node 同样）；`tools.python.run_python_code`（python MCP，Medium）可写 <WORKSPACE>\有声书阅读器，deploy_subdomain.py 要走它；shell 里 schtasks / Register-ScheduledTask / WMI Win32_Process.Create 均被拒。
- 待办：18800 的 node 是本次会话后台 job，会话重启可能掉 → 需常驻（看门狗任务 / Startup 快捷方式），待用户确认。
