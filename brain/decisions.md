# decisions.md — 决策与原因

> **只增不改**。翻案时不要删旧条目，在下面追加"改判"，写清什么时候为什么改了。
> 格式：日期 / 决定 / 原因 / 什么时候该重新评估。

## 2026-10-15 遇到问题先查官方手册

**决定**：工具/产品有官方文档时，第一步读手册，禁止先逆向。
**原因**：sky 桌面自动化靠扒方式和试参数绕了一整天，手册 `Computer Use → Windows foreground use` 两节就写清了 Windows 没有后台模式、有预授权配置。
**重估条件**：无。这条是铁律。

## 2026-10-15 外部执行器只用子代理模式

**决定**：Codex 用 `codex exec` 包成技能 `codex-exec`，不当翻译引擎、不放进循环。
**原因**：单 turn 固定 ~97k input token 开销；翻译会被版权拒答（2000 词节选也拒）。
**重估条件**：官方改计费或取消拒答策略。

## 2026-11-27 群共享只走织 HTML 快照

**决定**：跑团群共享用织导出的自包含 .html，直接丢群。
**原因**：可读性；docx / 腾讯文档路线实测体验差，已否决。
**重估条件**：织的快照功能被移除。

## 2026-12-04 技能坚持双份 + MD5 校验

**决定**：技能源在 `agentworkplace1\skills`，部署副本在 Cherry `Data\Skills`，改完必须同步并比对。
**原因**：这类"两份"结构栽过多次（技能、VBS 启动项）。
**重估条件**：出现统一加载机制。

## 2026-12-05 C:\py 标准库丢失 → 用 msi 载荷补回，不重装

**决定**：从 python.org 3.12.10 的 `core/lib/exe/tcltk.msi` 用 `msiexec /a` 解包补齐 `Lib`/`DLLs`/`tcl`，再补 pip/requests/bs4/playwright/tkinter。
**原因**：安装器因注册表指向已不存在的 `<DRIVE>\Dev\Python\Python312` 而跳过安装（`WixBundleInstalled=1`）；直接重装会动到正在跑的 6 个服务。
**重估条件**：需要整体升级 Python 版本时。

## 2026-12-05 1lib 429 不换线，等自然恢复

**决定**：遇到持续 429 不急着换出口/换源，按慢速模式（gap 600s + 命中后 1800s 重试）跑。
**原因**：12-05 11:43 起全量 429，12-06 早上自动恢复，一次没换就通了；换线成本高于等待。
**重估条件**：连续 24 小时以上未恢复。

## 2026-12-05 B站抓取用 yt-dlp + 登录 cookie + order=stow

**决定**：`yt-dlp --cookies bili-cookies.txt "space/<mid>/video?order=stow" --playlist-end 50`。
**原因**：B站 `space/wbi/arc/search` 匿名访问返回 -352 风控；URL 的 `order=stow` 就是"按收藏数排序"，不需要自己算。
**重估条件**：yt-dlp 改了 B站 extractor 的参数处理。

## 2026-12-05 派活给外部 Agent 用「任务单文件 + 一句话」

**决定**：写 `briefs/*.md`，聊天里只说路径，不在 GUI 里敲长文本。
**原因**：GUI 自动化在 Electron 应用上极不稳定（坐标被拒、AX 分页、cursor 过期），反复重试浪费时间。
**重估条件**：目标 Agent 提供稳定的 CLI 入口。

## 2026-12-06 舞蹈视频按「时长 + 标题词」筛，不按分区

**决定**：B站 `tname` 返回空、`tid` 不可靠（糖小V 把舞蹈发在 tid=21 日常区），改用 时长 ≤420s + 标题排除 vlog/直播/综艺/花絮。
**原因**：实测分区字段拿不到有效值。
**重估条件**：B站接口恢复 `tname`。

## 2026-12-13 遇到问题第一优先级：环境感知 + 上网检索

**决定**：遇到任何问题时，第一步是感知实际环境（进程、文件、日志、端口、真实状态）和上网检索官方/可靠来源，之后才动手修改；禁止凭记忆和猜测回答现状类问题。
**原因**：用户明确指定为第一优先级。多起事故（gateway 进程堆积、A2DP 假死）都是先看真实状态才定位到，凭印象推断会跑偏。
**重估条件**：无。与"先查官方手册"铁律并列执行。

## 2026-12-13 AGENTS.md 只放稳定规则，临时分工一律进 briefs

**决定**：`AGENTS.md` 不再写入带日期的任务令、分工安排、项目状态；这类内容只进 `briefs/`。2026-12-13 顶部的临时分工段已移除（内容在 `briefs/2026-12-13-Kimi协作.md`）。
**原因**：临时运营指令被放在全局规则最前面，每个 Agent 都把它当最高优先级，行为明显发散（倾向派活/拆解/写文档而不是直接干活）。
**重估条件**：出现专门的多 Agent 调度层时。

## 2026-12-13 经验三层体系同步顺序：Cherry FACT 滞后时以 brain 为准回填

**决定**：`brain/facts.md` 与 Cherry 注入层 `Data\Agents\*\memory\FACT.md` 漂移时，以**更新的实测内容**为准互相回填，并在 facts.md 保持端口/路径等硬事实完整（本次补 8780 视频索引、ffmpeg 双份、video-mobile 转码旁路）。
**原因**：brain 建成后无人维护（git 仅 1 个 commit），Cherry 层反而更新，三层各自漂移。
**重估条件**：建立自动同步或单一来源时。

## 2026-12-13 分工调整：Kimi Code 主控，Cherry 接杂活，Codex 暂停

**决定**：Codex（GPT）因额度不足暂停派活；Kimi Code 升任主控（协调 + 执行 + 验收），杂活/批量核对类任务打包派给 Cherry。此前"Codex 保留架构、重构、验收"的分工中止，待额度恢复重估。
**原因**：用户明确指示（额度少得可怜，先别管 GPT）。
**重估条件**：Codex 额度恢复或用户另作安排。

## 2026-12-13 扫描件分类处置：漫画不 OCR，文字书 OCR 成 EPUB 归档

**决定**：warning 扫描件分两路——漫画/图像小说（约 230 本，含 `_扫描件待识别` 183 本漫画连载）保持原样；文字书扫描件（256 本）用本机 ollama `qwen3-vl:8b` OCR 转文字 EPUB 进书库，原件进 `<DRIVE>\EPUB书库` 备份。
**原因**：用户指示"漫画就漫画，别的转文字epub归档"。试点实测中文竖版 13.6 s/页质量高；英文横版跨页整页喂会空输出，切半页后正常。
**重估条件**：全量跑完抽验整体质量；公式/表格重的书若质量差再调管线。

## 2026-12-13 ollama 批量调用的硬性防护

**决定**：所有 ollama 长批量请求必须 `num_predict` 封顶 + 看门狗线程到点强制断开连接，不再只依赖 socket timeout。
**原因**：stream=False 时模型失控生成会持续吐字、不断重置 recv 超时，请求可挂死 40 分钟以上（Starship Geomorphs 地图书实测）。
**重估条件**：ollama 提供服务端生成超时/上限参数时。

## 2026-12-14 散装视频归档进 agent-hub\archive\media\散装视频

**决定**：`<WORKSPACE>\Downloads`、`<WORKSPACE>\新建文件夹`、`<WORKSPACE>\莉音` 的 32 个散视频按 时事军事 / 长片 / 短片杂项 / 录屏 四类搬入 `<WORKSPACE>\agent-hub\archive\media\散装视频`（分类即目录名，直接作视频索引的 cat），并加入 `video-index\scan.py` 的 `DEFAULT_ROOTS`；MD5 重复件（`135396.mp4` 与 `v-acctoken=MTEx...`）不删，隔离在 `media\_重复待删\` 待用户确认。
**原因**：散视频堆在下载目录无法被 8780 索引；既有归档约定就是 `agent-hub\archive\media\<类别>`（B站舞蹈合集先例）。破坏性操作（删除）按铁律先列清单等确认。
**重估条件**：出现统一媒体入库管线，或用户确认删除重复件后。

## 2026-12-14 人物建模走「标准形体 + 服装壳层」分离工程线

**决定**：图片→建模的角色管线固定为四层：geo.py（角色无关机制）、body.py（标准形体+捏脸参数场）、outfit.py（服装壳网格）、make.py（每角色标定 CAL/YMAP/CORR）。换新角色只重测标定，不改几何机制。
**原因**：v1 单体 make.py 把身体、衣服、贴图标定混在一起，换人设图等于重写；分离后身体底模可复用、服装可独立显隐替换，捏脸参数在烘焙端和查看器端同源（params.json）。
**重估条件**：接入真正的基础模型（BFM/HRN 头模）或需要多角色共享衣柜时，再评估 body.py 是否换成参数化人体模型。


## 2026-12-14 视频按盘就地归拢，不跨盘合并

**决定**：按用户口径「E盘视频归E、F盘归F」执行——F 盘整盘视频（563 个，含 <DRIVE>\pian\视频、<DRIVE>\新建文件夹、<DRIVE>\迅雷下载、<DRIVE>\BaiduNetdiskDownload、<DRIVE>\非书归档\视频）搬进 `<DRIVE>\视频归档\<类别>`，保留相对子路径，只动视频扩展名文件；E 盘残余（新建文件夹\dwhelper、BaiduNetdiskDownload）进 `散装视频\成人`/`网盘教程`；G 盘只统计未动。video-index 两根 <DRIVE>\迅雷下载\* 改到 <DRIVE>\视频归档\迅雷下载\*。同时按用户指示删除 QQ 三份冗余中的两份旧数据（<DRIVE>\QQData-old-20261205-1144、<DRIVE>\qq，最新文件均停在 2026-12-05，活目录 <DRIVE>\QQData 当日有 login.db-wal 写入）。回收站删不动（卷不支持），转永久删除。
**原因**：用户明确口径；跨盘合并会把 8780 索引根、网盘同步目录（<DRIVE>\BaiduSyncdisk 未动）全打乱，按盘就地归拢改动最小、同盘 rename 即时完成。
**重估条件**：G 盘剩余空间（115 GB）耗尽需要迁移 porn/video-mobile 时，或用户决定统一媒体盘时。

## 2026-12-14 网页听书：目录树与桌面端同源 + 书库响应缓存

**决定**：web_player（:8767）书库从「扁平目录卡片」改为与桌面阅读器「智能分类」同源的层级目录树。后端 `_book_obj` 新增 `dir_parts`（复用 `library_index.directory_parts`，SCAN_ROOTS 去掉已不存在的 <DRIVE>\看书，与 main.py 一致）；前端 app.js 客户端建树、面包屑逐级浏览、单链折叠（甲 / 乙）、按数量降序。直接读书入口：书行 📖（续读位置进阅读页）、详情页「📖 继续阅读/开始阅读」。同时给 `/api/library` 加响应缓存（key=stamp+进度文件mtime+数据版本+元数据扫描完成标记，TTL 10 分钟），命中后 0.2s，此前每次全量重算 40–190s（5508 本 regex+stat）。
**原因**：用户要求「网页版目录同步本地听书的目录结构，UI 优化方便直接读书」；全量重算是书库页打开慢的主因。
**注意**：磁盘繁忙（OCR/ComfyUI 并发）时服务冷启动可达 5 分钟（5508 个 isfile stat + 21s import）；`<WORKSPACE>\agentworkplace3\tools\web_player_monitor.py` 会在进程消失后自动拉起新实例，手动重启前先确认没有第二个 pythonw 抢端口（当天踩过双实例）。文件备份：`server.py.bak-dirtree-20261214`、web 下 `*.bak-dirtree-20261214`。
**重估条件**：元数据扫描完成后缓存仍频繁失效，或桌面端目录规则（_GENERIC_DIRS 等）再变。

## 2026-12-14 人设图走本地 animagine-xl-4.0-opt

**决定**：给视频收藏 UP 主出三视人设图，用本机 `animagine-xl-4.0-opt`（动漫特化 SDXL）+ `sd-batch/generate.py`，不用 SDXL base 1.0。
**原因**：用户要"像 Codex 那样"的动漫人设图；Codex 云端额度不足（见 12-13 分工）；base 模型非动漫特化，人物排版和脸质量差距大。
**重估条件**：有云端生图 API 额度；或需要贴合真人长相时（本批是纯文字提示的"印象人设"，没上 IP-Adapter 人脸参考）。


## 2026-12-14 G盘成人→F、舞蹈→E、删 video-mobile 转码旁路

**决定**：`<DRIVE>\porn`+精品国产AV+AV解说（共 347G，含非视频）搬 `<DRIVE>\视频归档\porn*`；`<DRIVE>\舞蹈`（56.4G）与 `<DRIVE>\[BBTTBA]舞蹈大合集`（53.4G）搬 `<WORKSPACE>\agent-hub\archive\media\`，video-index 四根改到 E；17 个已转码手机版随原片改挂 `video-mobile\E\...` 并改写 `_transcode_state.json`。随后按用户"不算独立内容的删了吧"删除整个 `<DRIVE>\video-mobile`（95.3G 转码派生副本），移动端回退原片直放。G 盘可用从 115 GB → 485 GB。
**原因**：用户明确指示；G 盘 94% 满是全盘最紧的一块；E 有 630G、F 有 800G 余量。转码副本可重建（transcode.py + state 保留），删了不可重建的只有时间。
**重估条件**：移动端看非 h264 片又成刚需时，重跑 transcode.py 重建旁路（全量约 5-6 小时）。

## 2026-12-16 ComfyUI 生图改动回滚（负向词 + FaceID 权重）

**决定**：把我今天对 ComfyUI 生图做的两轮改动全部回滚到改动前：12 个工作流还原（负向提示词回到原版）；`local_character_xl\settings.json` 还原 `weight 1.0 / weight_faceidv2 3.0 / lora_strength 0.62`；使用手册还原。节点仍是 12-15 07:32 的 v2.2 FaceID（未动）。回滚备份在 `<WORKSPACE>\ml\work\comfy-anime-20261214\neg-backups-20261216\`。
**原因**：阶段一未经固定种子对照就全量改负向词（事后对照证明新旧出图几乎无差别）；阶段二把“糊”误归因于 FaceID 权重、同时动了多个变量并调低权重，用户实测脸糊、姿态出不来，不如原版。
**重估条件**：要再改生图预设时，必须固定 seed 单变量 A/B、用户确认后再全量写；详见 `<WORKSPACE>\brain\briefs\20261216-comfy生图调整回滚-两阶段教训.md`。


## 2026-12-17 历史任务归档前先做经验提炼，归档不等于学会

**决定**：批量归档/删除 Cherry 历史会话之前，先从导出的转录里把可复用经验提炼并写进 `<WORKSPACE>\brain\facts.md` / `decisions.md` / 项目文档 / Agent memory；归档只是把会话移入回收站（30 天可恢复），删除则不可逆，两者都不会把经验写进长期记忆。
**原因**：用户 2026-12-17 提醒「批量归档之后删了或者扔那是不是已经把经验整理学习好了」。核查发现不少教训只存在于会话里（磁盘巡检、Codex 迁移、B站 -799 频控、续传截断等），brain 里无记录。
**重估条件**：无（常设流程）。

## 2026-12-09/13 B站抓取改判：order=stow 不可靠、-799 绕道、竖屏滤镜

**决定**（改判 2026-12-05 的「order=stow 就是按收藏数排序」）：
1. `order=stow` 只在部分接口生效，另有接口会退化成推荐列表 → 用 `order=stow` 取「最多收藏」前先用该 UP 数据验证；不生效就拉全量投稿再按收藏数排序。
2. `/x/space/arc/search` 老接口约 250 条后会被 -799 频控长时间封（90s 间隔重试也不放行）→ 改用带 wbi 签名的接口；仍被限就绕道合集、系列 `/x/series/archives`、搜索枚举 + related BFS。
3. 竖屏视频的格式过滤不能写 `height<=1080`（会把 1080×1920 的 1080P 全排除，下成 480×852）→ 用 `height<=1920` 或按短边判断。
**原因**：2026-12-09 豆豆子ex（4282930）抓到 250 条被 -799 封；12-09 泡芙喵 order=stow 退化；12-13 -氢氧根（31715815）抓完发现全是 480×852 重下。
**重估条件**：B站接口恢复 `order=stow` 全量可用或 -799 消失。

## 2026-12-15 大文件下载/续传：按体积核对完成，解析脚本清单用 AST

**决定**：判断下载完成必须核对 Content-Length / 清单声明大小（不能只看 EOF）；续传脚本解析 JOBS 列表用 AST 提取常量，**禁止 exec 整个下载脚本**。
**原因**：2026-12-15 模型下载 fl2va int8 实际 5.38G（服务端 20.97G）、w4a8 11.09G（声明 12.55G）都只是 EOF 就判完成；修续传脚本时把 `_dl_minimax.py` 整个 exec，里面旧下载循环把 `.part` 以 `wb` 打开截断（11G→70MB）。
**重估条件**：下载器换成自带校验的库（如 hf_hub 的 etag 校验）。

## 2026-12-16 蓝屏后不猜原因，先留证据再动手

**决定**：遇到蓝屏/死机，先看 `Get-WinEvent`（BugCheck 1001、Kernel-Power 41、WER 1001）和 `C:\WINDOWS\Minidump`，判断是否真蓝屏及 dump 存在，再决定排查方向；不要先动任何软件/服务。
**原因**：2026-12-16 11:39 蓝屏（0x0000003b，dump 121626-21390-01.dmp）当时只查了重启后新起来的 8787 服务；12-17 02:30 死机由 ESENT/注册表 I/O 错误链定位为 C 盘写入故障（非蓝屏）。两次都是先看事件日志才有结论。
**重估条件**：无。

## 2026-12-17 循环会话上下文阈值管理 + 命令行归档

**决定**：
1. 长循环会话上下文到 **600k 预警、750k 交接**（开新会话接棒），不要拖到 1,048,576 上限；超限后 `update_goal` 校验带全量历史被 API 400 `Prompt is too long` 拒，goal 卡 active 会空转到 round_limit。
2. 归档历史会话**走命令行**（`<WORKSPACE>\agentworkplace3\tools\archive_cherry_sessions_cli.py --apply`，写 `agent_session.deleted_at`，等价于界面「批量归档」入回收站 30 天），不再用桌面自动化点 UI；写前先导出最终转录（`archive_cherry_agent_history.py`）并把原 deleted_at 记录到 undo json。
3. 归档循环会话（blocked/paused/complete）前，先把成果与教训写进 `<WORKSPACE>\brain\facts.md` / `decisions.md` / Agent memory，再归档。

**原因**：2026-12-17 凌晨多个循环会话（124d232b/f2f14218/46537e9d/be1331a2）撞 1M 上限卡死 goal，监督会话派人手工/界面归档麻烦；用户明确要求「不能命令行吗还非要用鼠标」。

**重估条件**：Cherry 官方提供会话归档 API/CLI 时改用官方接口。


## 2026-12-17 循环冲突时先挂起重开任务，等在跑任务跑完再搞

**决定**：重开（续作）的循环任务若与在跑的循环在资源/文件/端口上冲突，先挂起（保持 goal paused，不启动重活），等前者跑完（complete/blocked/收尾）后由监督通知再恢复；循环中若提出「性能不够/显存不够/内存不够/等硬件资源」，也先挂着记入待办、最后跑，不要卡在那里。本轮：在跑高优先级 loop_tts 19db5fdc + loop_art2 48e175a3；重开 loop_3d a3ec09e5（GPU/ComfyUI 冲突→挂起）、loop_news 295aeab7（无直接冲突可跑）。
**原因**：2026-12-17 07:44 用户明确指示；同时用户要重启电脑，监督已向全部循环发紧急暂停指令。
**重估条件**：用户更改优先级或资源冲突解除。


## 2026-12-20 demoConsole 退役，管理员远控并入听书网关并直连 OpenCode


**原因**：demoConsole 只做 Codex/Kimi/Cherry 一次性 CLI 派单，维护四套适配；用户要直接联系 OpenCode 并复用听书现有管理员体系。8781 实际被 ComfyUI seq_gui 占用，图片画廊移到 8791 避免撞口。

**重估条件**：OpenCode API 变更、管理员鉴权策略调整、或要开放给非管理员时重审。
## 2026-12-20 循环协议升 v3.2：S0 强制站点覆盖 + 性能/调度 query + 用户 B站线索必须转写

**决定**：
1. S0 不再只报「来源 ≥5 类」，必须交站点覆盖表（不同域名 ≥5）；教程/工作流类主题必须覆盖视频平台（B站/YouTube）或写豁免；每轮至少 2 条 B站定向 query。
2. 生成/推理/渲染类轴强制跑「加速/调度/步数/二采/续接/PrefixStream/pi-H3」性能类 query，G0 T 轴增 T7「加速与调度」（不适用须写原因）。
3. 用户投喂的链接为 P0：无字幕必须下载音频本地转写，不得以「无字幕」暂缓；同时做 UP 主/主题关联检索、工作流隔离下载。
4. 用户复核指出漏检 → 当日回扫 SURVEY-MISSED（补录+漏检成因+修正项）并升版协议、同步 `facts.md`。

**原因**：2026-12-20 视频控制台调研（`surveys/20261220-video-console`）漏掉整片 B站调度/加速/续接生态（pi-H3 两步+pi-Flow Scheduler、PrefixStream、5 种续接+桥接等），15 条 query 无一条性能词、中文只刷到 CSDN、唯一 B站线索 BV1JECHzQEVD 因无字幕被暂缓、回扫被推到 7 天后靠用户发现。

**重估条件**：web_search 提供稳定的站点过滤/视频摘要能力，或协议合并进统一模板时重审。


## 2026-12-20 04:18 听书守护升级：基于 v3.2 的真实报错干预闭环（协议 v3.3）

**决定**：
1. 听书服务守护不再只记“进程退出/状态不新鲜”，改为四要素真实报错（错误码/服务/原始证据/现场+时间）落事件台账，噪声（客户端断开、无人收听进度告警）显式排除。
2. 自动干预阶梯（补起 monitor/guard/gateway/watcher/gallery → 受控重启受影响组件 → 复探验证），每事件最多 3 轮；未恢复自动派 OpenCode 修复代理（独立归档会话、限流、只动听书栈、写 agent_result.json），由守护复探验证后才算 resolved，禁止接受代理自称成功。
3. 不再让用户人工收发：真实报错自动邮件通知管理员（同事件同状态一封 + 冷却/小时限流）；通知通道自身修好 `gateway.py` 的 mail.env 路径回退（旧路径 `<WORKSPACE>\agentworkplace3\.secrets\mail.env` 不存在 → `~/.secrets/mail.env`）并做 SMTP 自测。
4. 按循环协议 §19 机制缺口当日升版：v3.2 → v3.3（`<WORKSPACE>\brain\briefs\20261220-循环协议-v3.3.md`，追加 §22–24），旧版保留；`facts.md` 记 MD5。


**重估条件**：邮件通道更换/管理员名单变更、monitor 原生化告警与自愈、或 OpenCode 自动化可直接接事件推送时，重审本守护与协议 §22。

## 2026-12-20 新闻脉冲 v3.3 迭代：看板 + 8765 守护上线，rule v6e 保持未部署

**决定**：1. 按协议 v3.3 做一轮新闻脉冲迭代，交付 `<WORKSPACE>\brain\surveys\20261220-news-pulse\` 全套（状态 PARTIAL）；2. 上线只读五域看板 `GET /api/domain-pulse/board` + `/domain-pulse.html`（含 drift 告警展示），8765 升级 v1.18.0；3. 把 8765 纳入既有 `web_player_error_guard.py`（NEWS_DOWN/NEWS_PULSE_ERROR/NEWS_PULSE_STALE + 四要素证据 + 复探验证 + OpenCode 代理新闻栈范围），不另造独立守护；4. **rule v6e 不部署**（切换会重置 186 条开放队列，沙盒 BSS 0.0839 CI 跨零）；5. 拉起 8765 并经 demo 网关验证链路可达（公网未登录 302/401）。
**原因/教训**：规则标签 BSS（all 0.2065 / 新队列 0.3544）好看，但旧 293 窗口人工标签下 v5 BSS −0.0068（无技能），必须同时报口径；新队列 n=33 ECE 0.1425 触发 `ECE>0.12` 漂移告警，证明「新队列方向为正」不等于校准通过；v6e 切换是队列结构问题，不能只看 F1；旧评估脚本硬编码 293 条会在样本增长后 KeyError；五域账本此前只在 API 里，用户看不到开放预测/结算/drift 告警。
**重估条件**：用户书面确认接受重置队列（或开放队列自然减少/新 33 条完成人工窗口口径重标）后重新评估 v6e 切换，必要时先做 R3 版本化双写；`drift_alerts` 持续出现或更多结算后复查；用户在浏览器登录确认 `https://news.example.com/domain-pulse.html`；2026-12-27 回扫 S0 未饱和站点/query 与旧评估脚本兼容性。


## 2026-12-20 高危差事资料库 v2：旧 Weave 画布降级为兼容/回滚基线，离线 HTML 资料库上线 I 盘

**决定**：
1. 旧《高危差事》Weave 画布（13 板块/142 卡/53 来源）不再作为主交付，旧文件原样保留为回滚基线；其 142 卡全文收入 v2「旧库全文」可搜索。
2. v2 主推形态 = 离线单文件 HTML + JSON/CSV/MD 配套，交付 `<DRIVE>\03-Assets\高危差事资料库-v2\`；融合 80 条结构化条目（11 模块）、57 项风险图谱、27 张典故、12 张 d12 表、13 张速查卡、可填写一页委托。
3. 按循环协议 v3.3 留全套轮次证据：`<WORKSPACE>\brain\surveys\20261220-high-risk-library\`；交付状态 COMPLETE（数据 16/16 + E2E 29/29 = 45/45）。
4. 95 条来源全量链接探测：68 可达、27 为 403/412 反爬标注「受限（浏览器可开）」不冒充可达；4 条失效/深链已换官方入口并人工核验 200。
5. 不提供任何操作级危险细节；跑团改编明确标「跑团化改写」；旧图谱 57 项只读收入未改字。

**原因**：用户判旧库“挺失败”：画布依赖织、无检索/随机骰/可填表单/打印版式，142 张散文卡字段不一，现代域（航空调查/DVI/LOF 打捞/引航/核保障/化武/禁核试/ICRC/UNHCR/ODIHR/渔业观察/临床试验等）与地区覆盖不足，来源无核验状态。v2 把“资料库”变成桌边真能用的工具，同时保留旧库全部内容与史料严谨性。

**重估条件**：27 条受限来源经浏览器抽查有真失效、用户桌面试跑反馈工具不顺手、或下一轮补齐 P1 空白（中国近代/地区史/战地记者/私营监狱/包税专书）后重审模块结构与版本号；若用户更想要导入织/跑团平台，则另评 Weave 同步或数据导出适配。

## 2026-12-20 08:40 新闻脉冲：用户两项都授权 → rule v6e 切换上线 + 定时协议环

**原因**：用户明确回复「两项都授权」；v6e 已过 293 窗口人工标签（F1 .663→.879）与 65 独立留出，v4 标签精度差；此前协议轮靠人工触发且漂移告警只在 JSON 里，用户要的是持续自我修订闭环；但模型/标签/队列结构变更风险高，不能交给自动化无授权修改。
**已知代价/遗留**：新基线 BSS .0965（原 v4 规则标签 .1895，但口径不同不可直比）、AUROC .615、ECE .162、Δ CI [−.04891,−.00099] 勉强排除 0、全量校准斜率极端；176 开放样本与后续新结算待验证；旧 v4 台账/脚本可回退（步骤见 V6E-SWITCH.md §6）。
**重估条件**：2026-12-21 09:40 首次定时运行结果；新结算队列 n≥10/30 后复查 BSS/ECE/漂移；人工窗口口径重标后发现 v6e 假阳/假阴升高；或用户要求扩权让协议环自动改代码/规则时，先改 v3.3 门禁并加人工审批。

## 2026-12-20 08:45 新闻脉冲产品语义：首页「事态发展」、副页「事态预测」、按主体兜/搜新闻

**决定**：1. 首页（`/`）对外名称与文案改为「事态发展」，副页 `/domain-pulse.html` 改为「事态预测」；2. 预测语义统一为「主体（国家/地区）所处的事态变化」——展示每个主体当前事态（Stage 1/2/3 + 近 28 天是否已有同域结局）与未来 14 天进入某领域「结局事态」的概率，默认按主体分组，弹层显示主体/当前事态/预测变化/具体条目；3. 新闻收集与搜索以主体事态为基础：新增 `/api/domain-pulse/subject` 与页面「主体事态新闻档案」搜索区（按主体×领域×预兆/结局×英文关键词兜新闻，支持分页与主体卡片直达）。
**原因**：用户要求首页做成事态发展、副页改成事态预测，预测的是主体所处的事态变化，并基于这个来兜和搜新闻；原页面只按领域概率卡片展示，用户看不出主体和当前事态，也不便检索具体新闻条目。
**重估条件**：若将来接入多语种/全文检索或把预测模型升级为显式多状态转移（状态机），重审主体事态定义与搜索后端；当前预测仍沿用 rule v6/domain_pulse_v5 的 14 天二元结局口径，不宣称新模型技能。


## 2026-12-20 高危差事资料库 v2.1：新增「秩序之外」三模块（佣兵/商队/开拓者），v2.0 保留为回退基线

**决定**：
1. 按用户追加“还有佣兵、商队、开拓者总之是各个时期运行在相对安全的社会秩序之外的社会活动”，以 v3.3 开新一轮交付 `<DRIVE>\03-Assets\高危差事资料库-v2.1\`；v2.0 目录、旧 Weave 画布、旧图谱均不动。
2. 新增 M11 佣兵与暴力企业家（9）、M12 商队/朝圣/长途贸易（9）、M13 开拓者/边疆/法外自治（12），共 30 条；45 条新来源；4 张 d12 表；2 张速查卡；10 张典故。
3. 总计 110 条 / 14 模块 / 140 来源（95 OK + 45 受限）/ 57 图谱 / 37 典故 / 16 表 / 15 速查卡；真实 Chrome file:// 实测 49/49 PASS。
4. 敏感题材反浪漫化：自警团/海盗/殖民/私刑/契约奴/外籍军团等条目必须写被排除者/受害者（妇女、仆人、原住民、奴隶、随营者）与伦理边界；不写任何武器/暴力/规避执法操作细节。
5. 新来源中 17 条为 403/412/429 反爬，如实标「受限（浏览器可开）」；CA State Library 换目录页 403、TPWD 416 Range 改无 Range 200，均人工核验。

**原因**：v2.0 已覆盖古代佣兵/私掠/镖局与近现代审查/救援，但缺：现代佣兵比较（外籍军团/廓尔喀/黑森）与随营人员；无国家地区的商队融资/护卫/驿站/朝觐/护航/马帮；开拓者与边疆法外自治（车队/宅地/矿工法庭/自警团/公契/契约奴/海盗宪章/私兵远征/捕鲸/牛道）。

**重估条件**：下一轮补 P1 空白（维京/草原商队、拉美边疆、晋商票号一手、外籍军团/廓尔喀批评史、受限来源抽查）后评估是否出 v2.2；若用户希望 v2.1 合并回单一目录或同步织/跑团平台，再另定发布形态。

**重估/回滚**：删除 `<DRIVE>\03-Assets\高危差事资料库-v2.1\` 即回退 v2.0；brain 备份 `.bak-20261220-highrisk-v21`。
- 2026-12-20 11:31 Discord 来源按用户纠偏改为「自托管直连」并收尾：托管 MonitoRSS 测试 feed 已删除、MonitoRSS bot 已踢出（HTTP 204）；Discord 用户 token 已从 `<HOME>\.secrets\discord.env` 删除，`server/discord_watch.py` 仅使用 Bot Token（`Authorization: Bot` + `User-Agent: DiscordBot (https://news.example.com, 1.0)`），不再回退用户 token；保留 `discord_bot.env` 的 News Pulse Bot（当前 API 200，仍在 `alotofshit`）。新增 4 个直接 RSS 源入 `config/feeds.json`：`cnn-world`(http)、`sky-news-world`、`wapo-world`、`moscow-times`；`ingest.refresh(only_ids=4)` 10.2s / 4 ok / 0 errors / 55 new，DB 计数 6/10/9/30。`tests/test_core.py` 目录断言更新为 169，135 项测试通过。8765 重启 PID 16052。v3.3 调研交付 `<WORKSPACE>\brain\surveys\20261220-discord-news-bots\`（G0/QUERIES/SITES/CANDIDATES/SHORTLIST/ROUTE-LEDGER/S3/S4/SURVEY-MISSED/PRODUCTION-EVIDENCE/DONE）。教训：不得再用用户账号 token 自动化；Discord 用户账号因此被封（用户可走 `https://discord.com/appeals`，id 1534513195396366489），RSS/Telegram/自托管主时间轴不受影响。

## 2026-12-20 12:35 次元脉冲（acg-pulse）：新建独立 ACGN 情报聚合站，不改新闻脉冲

**决定**：1. 按用户「类似新闻脉冲 搞个前沿动漫游戏影视等等情报追踪聚合站点」，新建独立项目 `<WORKSPACE>\agentworkplace3\acg-pulse\`（Python 标准库单进程 + SQLite + 原生 JS，端口 8776 仅回环）；不复用/不修改 `global-news-timeline` 的库与配置。2. 四个页面：`/` 情报脉冲（筛选矩阵 + 中文优先时间线 + 脉冲/升温/活跃信源/今日放送）、`/radar.html` 前沿雷达（AniList 趋势动画/漫画 + Bangumi 放送表 + Steam 四榜）、`/briefing.html` 次元简报（分版 + DeepSeek 今日总览 + 打印）、`/sources.html` 信源矩阵。3. 信源 58 个 RSS/Atom 直连（日 9 / 欧美 43 / 中 4 直连 / 韩 2），无聚合平台；分类用确定性词表（v4，实体加分修正影视先验误判）；标题用 DeepSeek JSON 批量译中文（附通行译名表），摘要按需走 gtx→DeepSeek→MyMemory；简报 AI 只基于已收录标题与统计。4. 雷达封面图经本机 `GET /api/img?u=` 白名单代理（修复 Bangumi 图片直连超时）。

**原因**：用户要一个与新闻脉冲同气质、但垂直 ACGN（动画/漫画轻小说/游戏/影视/产业活动）的情报追踪聚合站点；独立建站可避免污染新闻脉冲的 8765 数据与规则实验，也便于单独迭代。

**验证/代价**：单测 20/20、实时 API 冒烟 47/47、Playwright 系统 Chrome E2E 46/46；58/58 信源 OK；共 1207 条 / 24h 445 条 / 24h 中文覆盖 100%；8776 PID 23192（WMI 脱离启动，无开机自启/守护）。DeepSeek 为标题翻译主链路（小成本、凭据读听书 `briefing.local.json`），gtx 并发易 429 已降级为摘要回退链一环。


## 2026-12-20 12:40 书影（bookscreen-intel）：新建独立出版物情报聚合站，不改新闻脉冲


**原因**：用户要一个类似新闻脉冲气质、但聚焦出版业/新书书评/剧集改编/桌面出版印艺的出版物情报聚合站；独立建站避免污染新闻脉冲 8765 的库与规则实验。

**验证/代价**：单测 23/23；Playwright 系统 Chrome UI 验收 23/23（0 console/page error，0 failed request，桌面/移动无横向溢出）；首轮 91 源 90 成功/1 失败（printmag 403 WAF），入库清理后 1191 条；72h 497 条/62 源。


## 2026-12-20 12:47 书影补充「国际消息」：世界版页面 + 首页地区筛选 + 21 个国际源

**决定**：1. 用户追问「国际消息呢」后新增 `/world.html` 国际消息页（`intl=1` 排除 `country=CN`；10 地区标签：欧洲/北美/东亚/南亚/东南亚/中东与北非/非洲/拉美/大洋洲/国际组织；默认 7 天；地区/时间/搜索/中译/收藏/展开链/加载更多；右侧地区分布、活跃国际信源、国际高频主体）；首页侧栏加「地区」筛选并显示语言+国家代码。2. API `articles/chains/facets/trends/export.csv` 增 `region`/`intl`，`meta` 返回 regions；DB `articles` 加 `region` 列自动迁移回填；`config/regions.json` 维护国家→地区映射。3. 新增 21 个已探测国际源（西/意/法/波/俄/印/加/墨/哥/尼日利亚/阿拉伯文学/韩剧/WIPO），配置 113 / 启用 111（107 RSS+4 HTML）/ 停用 2（folha、hani-culture 无日期）；`lefigaro-livres` 改直连；词表加意大利语、俄语、drama。4. 东南亚无稳定一手 RSS 源，不硬凑综合娱乐源，世界页用空态说明。

**原因**：用户需要出版物情报里的「国际消息」有明确入口与覆盖，而不是只藏在语言筛选里；同时保持与首页相同的确定性规则、可追溯与本地优先架构。

**验证/代价**：单测 24/24；首页 UI 26/26；国际页 UI 18/18（0 console/page error、0 failed request、桌面 1440/移动 390 无横向溢出）；库内 1482 条（可见 1266），国际 7d 779 条 / 89 源 / 8 地区有更新；`printmag` 仍 403，`hani-culture`/`folha-ilustrada` 停用。


## 2026-12-20 12:40 开源安全情报聚合站 v1.0（sec-pulse，8779）：自建单体 + 本地 qwen3:14b

**决定**：1. 按循环协议 v3.3 新建「开源安全脉冲 · OSS Security Pulse」（`<WORKSPACE>\agentworkplace3\sec-pulse\`，v1.0.0，`127.0.0.1:8779`），交付 `<WORKSPACE>\brain\surveys\20261220-opensource-security-pulse\` 全套（状态 COMPLETE，候选池新建站，不替换现役）。2. 架构选 R1 自建单体：Python 3.12 stdlib（ThreadingHTTPServer + urllib + ElementTree）+ SQLite WAL + 原生静态前端 + 本地 Ollama `qwen3:14b`（`think:false`、`format=json`、`num_predict=300`、fallback `gpt-oss:20b`）；不引 Docker/Node/Postgres，不用云 API，无凭据。3. 31 个公开来源（CISA KEV 1861 全量、GitHub Advisories API、NVD API 2.0、oss-security Openwall 月度归档、Ubuntu USN、RustSec、Exploit-DB、OpenSSF/供应链博客 7、研究与安全媒体 15、Seebug/先知 2），5 种解析器；首轮 18s 入库 2529 条，31/31 源 ok。4. 规则（8 类/5 级/CVE·CVSS/27 生态/项目词典）为主标注，本地模型做中文标题/摘要/类别/严重度建议/受影响/标签 + 每日简报（5.6s）；LLM 猜测 ecosystem 必须与标题/摘要规则提取一致才采纳。5. 队列上限 260（优先 KEV/高危/新条目），旧 KEV 保留原文不重复消耗模型；`qwen3-vl:8b` thinking 不收敛、content 空，淘汰。6. 验证：probe 31/31、E2E 45/45（桌面+移动）、S4 抽样 JSON 100%/中文摘要 100%/负对照 3/3 未编造 CVE/未误判；生产证据 `PRODUCTION-EVIDENCE.json`。
**原因/教训**：用户要求“开源软件 本地小模型 开源安全 情报聚合站”；周边项目（acg-pulse 8776、bookscreen-intel 8792、global-news-timeline 8765）已有模板但本域需突出开源软件/供应链/恶意包与本地模型简报；现成重栈（IntelFeed/OpenCTI/CVE-Radar/Dependency-Track/DiTing）需 Docker/多服务，不适合第一版快速本地闭环；619 条待富化×4s 间隔会拖到 ~2h，必须设队列上限+压短推理；LLM 会把 Mitel MiCollab 误标 Linux/Kubernetes，需文本证据过滤。
**重估条件**：2026-12-27 回扫（OSV.dev/EPSS/OpenSSF Malicious Packages 明细/发行版与中文源；人工金标 F1；队列完成后的分层 LLM 一致性；B站/YouTube 转写）；若需公网访问须先加鉴权+限流；若数据量 >1 万条或需语义检索再评估 FTS/向量（qwen3-embedding:0.6b 已在机）。


## 2026-12-20 13:15 跑团资料汇总站 TRPG Hub（8793）上线（候选池新建站，COMPLETE 构建侧）

**决定**：1. 按循环协议 v3.3 新建「跑团资料汇总站 · TRPG Hub」（`<WORKSPACE>\agentworkplace3\trpg-hub\`，v1.0.0，`127.0.0.1:8793`），交付 `<WORKSPACE>\brain\surveys\20261220-trpg-hub\` 全套；用户口径=全量本地门户 + 外部导航/情报流 + 稳定 `/api/intel` + 公网 `trpg.example.com`（4180 readonly）+ 归档 `<DRIVE>\03-Assets\G-跑团素材`。2. X0 选 R1 自建单体（Python 3.12 stdlib + SQLite WAL + 原生 JS + `/files` 白名单），淘汰 FreshRSS/Miniflux/Yarr/静态站/RSSHub n8n/第三方 API/Wiki（见 CANDIDATES X0）。3. 本地只读索引 2064 文件（电子书主库 1685+EPUB书库 312+G 素材 67），28 入口、44 团、22 笔记；`/files` 只开放开团/资料顶层，work/备份/穿越 403。4. 外部情报 17 启用源（8 类解析器，直连优先+代理回退），首轮 17/17 OK/397 条/0 重复；Kickstarter CF403 停用+仅导航；48 导航链接 40 可达/8 受限如实标注。5. 稳定 API `/api/intel`（schema `trpg-hub.intel.v1`）+ 每日归档 `<DRIVE>\03-Assets\G-跑团素材\trpg-intel-archive\YYYY-MM-DD\`（items.json/digest.md/meta.json + latest/index）+ 进程内调度（无计划任务/自启）。6. 验证 21/21 单测、51/51 E2E、留出 11/11、负对照 5/5、P95 19–100ms。

**原因/教训**：用户明确四项口径；周边已有 4 个同构情报站（8765/8776/8779/8792）与 4180 动态子域，最小运行面是单进程 stdlib+SQLite；核心教训：① URL 去重主键不能随意剥离 `#fragment`（魔都TRPG SPA `#/moduleDetail?keyId=` 会把 24 条折成 1 条，靠 evidence「源解析数 vs 入库数」对账才发现，修复+回归测试后 397 条）；② 公共 feed（EN World 论坛、itch tag-tabletop）有非 TRPG 噪声，诚实标来源不硬滤；③ 403 源不绕反爬不伪造，停用+仅导航。

**重估条件**：2026-12-27 回扫（Kickstarter RSSHub/官方入口；OPF/PDF 元数据抽取；itch 标签 feed 代理稳定性；是否加 Windows 计划任务需用户确认）；若本地条目 >5 万或需要 BM25/语义检索再评估 FTS5/向量（qwen3-embedding:0.6b 已在机）；公网如出现需求变化（多用户/写能力）先改网关 readonly 策略并评审。


## 2026-12-20 13:20 情报聚合站四站全部上线 example.com（acg/oss/books/trpg）
**决定**：按「做完一个上一个」逐个部署四个在建情报站：待构建会话真收尾（最新消息无 running tool、updated≤idle、文件稳定≥90s、本地 200）后用统一 deploy_subdomain.py 发布到子域名（4180 网关动态路由 subdomains.json + tunnel.yml + DNS CNAME）；全部经网关登录（管理员可写、白名单只读）。上线后补齐主站互通（网关注入 INTEL_NAV_HTML 全站导航、主站/新闻/事件页互链）与自动翻译（acg 服务端自动译；books 自动中译默认开+Ollama 兜底；oss 自动中译默认开+Google/MyMemory/Ollama 快速接口）。教训：不能用会话列表的 outcome/idle 旧值判完工（bookscreen 12:42 出现过 resumed 但 idle stale），必须看最新消息 running tool 与 updated/idle 关系；上线不等于完工，还需导航互通与翻译开关实测。
**原因**：用户要求把几个新情报站逐个推到发疯域名下并指出不能漏主站互通/自动翻译。
**重估条件**：站点大改/新增子域、网关鉴权或翻译通道变更时重审。任务台账 deliverables\intel-sites-deploy\STATUS.md（DONE 4/4）。


## 2026-12-20 15:40 信息聚合站自动翻译统一改走本机 Ollama（仅回环、qwen3:14b）

**决定**：新闻脉冲（8765）、次元脉冲（8776）、书影（8792）、开源安全（8779）及事件追踪（8770，经新闻脉冲本机中枢）自动翻译统一只走本机 Ollama `qwen3:14b`（`think=false`，`keep_alive=5m`，超时 90s），不再调用 Google/MyMemory/DeepSeek/Apertium 等外网翻译接口；保留已有 SQLite 翻译缓存。
**原因**：用户明确要求自动翻译改为只占用本机内存/显存的本地模型。实测 qwen3:14b 显存约 9.2GB（GPU 总用量约 12.1/16.3GB），单条/短批量翻译 0.2–0.6s（预热后），ComfyUI 队列为空时切换，不影响已有生图批次。
**已知代价/遗留**：冷启动首条翻译约 5s（Ollama 空闲 5 分钟卸载模型）；Ollama 与 ComfyUI 共用 16GB 显存，若同时跑大图生图可能需等待或卸载模型；acg 既有 1232 条 deepseek 缓存与各站旧缓存保留（新译文写为 ollama:qwen3:14b）；books 的旧 `_google/_mymemory` 方法代码保留但不再调用。
**重估条件**：翻译并发排队超时、显存不足影响 ComfyUI 生图、或用户要求换成纯 CPU / 更小模型时，调整模型与超时；回退用各文件 `.bak-ollama-only-20261220`。


## 2026-12-20 15:55 所有信息聚合站统一补自动中译（默认开）+ 背景介绍；网关放行只读翻译接口

**决定**：6 个公开情报站（新闻/次元/书影+国际/开源安全/跑团/事件）自动翻译默认开启且界面可关，全部只走本机 Ollama qwen3:14b；跑团新增 `/api/translate` 与前端懒翻译；网关对已登录只读用户仅放行 `POST /api/translate`，其余写操作仍 403；各站主入口加可折叠「背景介绍」面板，写明来源/更新/版权/本地翻译与原文为准。
**原因**：用户要求「所有站点都要加上自动翻译和背景介绍」；此前跑团无翻译、事件和部分独立页默认关、书影国际页默认关，且网关只读规则会拦截非管理员 POST 翻译请求（仅管理员能翻）。
**已知代价/遗留**：公开非管理员翻译仍依赖网关登录态；只读放行仅限 `/api/translate`；Ollama 空闲 5 分钟后卸载，冷启动首条约 5s（超时 90s 已放宽）；背景介绍目前加在各站主入口（及跑团情报页/书影国际页），次级页未逐页重复。F 冷迁移因服务重启曾中断，已改用脱离启动的 resume 脚本续跑，日志同 `F-cold-to-I-20261220.out.log`。


## 2026-12-20 16:05 卡片级背景介绍统一补齐（本地 Ollama）+ Python MCP 换本地零依赖实现

**决定**：1. 除新闻脉冲原有卡片「背景介绍」外，次元/书影（含国际页）/开源安全/跑团/事件追踪全部新增卡片或详情「背景介绍」按钮，点击后调用各站新增 `GET /api/background`（按站点 id 传参），由共用 `ollama_bg.py` 走本机 Ollama qwen3:14b 生成 180–320 字背景介绍并 SQLite 缓存；不自动批量请求。2. Python MCP 弃用 `uvx mcp-run-python`（Deno/Pyodide 启动依赖外网且当前网络下超时失败），改为 `<WORKSPACE>\agentworkplace3\tools\opencode_python_mcp.py`（纯 stdlib、本地 Python 3.12 子进程，工具名保持 `run_python_code`）。
**原因**：用户明确纠偏「Ctrl+F5 后没看到背景介绍/拓展」，此前只加了站点级「关于本站」面板，未补齐各站条目级背景介绍；Python MCP 因网络拉取 Pyodide 依赖超时在 `opencode mcp list` 报 failed。
**已知代价/遗留**：卡片背景介绍基于条目标题/摘要（事件额外含前 4 条信号文本），不抓原文，信息有限时会明说；新闻脉冲仍沿用 DeepSeek 读原文生成；事件页现在每卡都有按钮，点击才会请求（避免并发压 Ollama）；`GET /api/background` 为只读 GET，网关现有只读策略自然放行；旧会话需新开或刷新获取新 python MCP。


## 2026-12-20 16:20 情报站卡片分享功能统一补齐（通用 Canvas 分享卡）

**决定**：新增通用 `share_card.js`（纯前端 Canvas 2D，无外部依赖）生成 1080×1440 PNG 分享卡；次元脉冲、书影（首页+国际页）、开源安全脉冲、跑团资料汇总站、事件追踪（时间线/摘要/详情）均加「分享卡片」入口，弹窗提供下载 PNG/复制文字/系统分享；新闻脉冲原分享卡与 P2P 保持不动。各站静态白名单已放行 `/share-card.js`。
**原因**：用户要求「还有每个的卡片分享功能」；此前只有新闻脉冲有分享卡片，其余 5 站没有。
**已知代价/遗留**：分享卡在浏览器前端绘制（不依赖服务端）；中文换行基于 Canvas measureText，超长标题/摘要自动截断加省略号；系统分享仅 HTTPS/支持 Web Share 的浏览器显示；不生成二维码（仅显示域名与截断链接）。新闻脉冲仍是独立旧实现（含 P2P/长图链分享）。


## 2026-12-20 18:06 循环协议升至 v3.6（修正历史回放、独立审阅声明与适用范围缺口）

**决定**：1. 按 v3.5 §13 递增次版号至 v3.6，发布 `<WORKSPACE>\brain\briefs\20261220-循环协议-v3.6.md`（SHA-256 `7fe110e47cb352143f1bc73d813c2bff0051b4f968b45920b81bb1ec0f11f515`，MD5 `dfc5bd5794e0499762683619c7a2d568`），登记为中央新轮协议，旧 v3.3/v3.4/v3.5 原文保留，历史轮不追溯改判。2. 历史回放硬门禁：`--replay` 只允许 `claim=review`，`complete`/`adopted`/`resolved` 直接 FAIL（退出码 3），不得把回放当当前健康/采纳/恢复。3. 报告须有非空 `author`、审阅索引须有非空 `reviewer` 且二者不得相同；工具只核对声明结构，不证明真人独立或内容真实。4. 新增 G35 适用范围：未启用档位（survey/replace/service/notice/watch/lead/action/miss/revision/recovery）必须在 `plan.not_applicable` 写非空理由；缺项、空值、冲突、未知档名单列。5. 验证计数拆分报告为 gate_cases=82、classify_cases=5、control_cases=3、holdout_cases=8、cli_cases=9、resume_tests=14、total_checks=121，旧 v3.5 五类缺口由字节一致 `compat/gate35.py` 复现。
**原因**：2026-12-20 只读复核实测 v3.5 `--replay` 可返回 `gate=COMPLETE`/退出码 0（连带 adopted/resolved）；“独立审阅”只是第二份自报 JSON；省略 `profiles` 可静默跳过 G33/调研检查；原 78 项 `gate_tests` 标签偏高。
**重估与回退**：新反例、中央登记冲突、解包/摘要不一致或约定复核日到期时重开。回退：停止引用 v3.6，按 `登记/version.json` 的 `prior_versions` 读回 v3.3 原文；v3.4/v3.5 原件保留，不改业务数据。旧控制器 `loop33/history.py` 仍固定 v3.3 只做历史回放，未改；新轮读 v3.6。

## 2026-12-20T18:16:18+08:00 循环协议 v3.7
用户要求制作并向所有循环进程广播。原版同名尾空格、错批默认引用与问号占位三例误放行，在新版均拒绝采纳。保持 G01–35 编号，按原始执行回执迁移。独立审阅缺口保留，不把发送成功当成已采纳。出现新误判、版本冲突或下轮调用失败立即复核，最迟 2026-12-27 复核执行器读取。回退按 <WORKSPACE>\agentworkplace3\loop37\pkg\登记\version.json 恢复 3.6 引用，旧记录与已发生动作保留。


## 2026-12-20 19:10 F 冷数据迁移收官口径：只迁唯一资料，跳过重复/可重装

**决定**：按用户 19:00 指示，F→I 迁移不再搬 1.34TB 全量；仅保留并补迁个人/唯一资料（此前已完成的视频归档/迅雷下载/非书归档/pian + jixie 内 Desktop/微信/邮件/Google/epub/cad 等个人目录 + 新建文件夹/paotuan/_backups/_keep-20261216/zlab/LocalSend）。明确跳过：jixie 其余（软件/游戏安装包/云盘缓存）、CloudStaging（pian 的重复 7z 分卷）、SteamLibrary、BaiduNetdiskDownload、BaiduSyncdisk、download、其余应用/缓存杂项与根目录安装包；跳过项原样留在 F，不删除不格式化。
**原因**：重复归档与可从网盘/Steam/官网重下的软件游戏继续搬运只浪费时间和 I 盘空间。
**已知代价/遗留**：jixie 中止前已复制到 I 的约 227.62GB（`<DRIVE>\99-Staging\F-冷归档\jixie`）与 CloudStaging 已复制 8GB（`<DRIVE>\99-Staging\F-冷归档\CloudStaging-20261212`）为冗余部分副本，未擅自删除，待用户确认清理；F 盘仍保留全部已复制/已跳过源数据，未格式化前不能当作清理完成；`资产目录.html` 已刷新但其中 `F-冷归档` 408.83GB 含上述冗余副本。

## 2026-12-21 本地跑团素材工坊 v1.0 方案定版

用户确认本地美术制作台六步流程，详见 <WORKSPACE>\ml\work\trpg-art-20261216\工坊定版方案.md 。优先美术规划与审片锁稿，模型基线冻结，MiniMax-H3 仅试用，动态场景后置。自动质检与成品选用分开。《绞肉机》先验导入到发布回退，再扩大生产。具体失败有证据时重评模型。

## 2026-12-21 · Video-Console RC1 迭代与源码同步（VC-RC1 / D，协议 v3.7）

**决定**：按冻结清单 frozen.json 完成 A 稳定接续补修、B 分镜工作台、C 合成媒体验收；独立复核 D1 通过后仅做可回退源码同步（buildE 三文件），不重启 8790、不宣称生产采纳。
**原因**：用户要求「按照最新循环协议，你来做吧」；Codex 交接暂停在 A 后，B/C 未实现，独立验收首轮发现 A3.no_resume_guard 反例（resume=False 绕过未决提交防重），A 补修后独立复核又发现 A4 缺独立证据/README 8-9 不一致/回退脚本缺失/B2 无保存重载，补正后 buildE 全部通过。
**回退**：备份 <WORKSPACE>\agentworkplace3\backups\video-console-20261221-0441；回退时覆盖 engine.py/server.py/README.md 后重启 8790；演练见 R\evidence\D-rollback。
**重估条件**：重启 8790 后需按 /api/health（service/service_ok/phase/features）与页面冒烟另立生产采纳证据；如出现真实 H3 推理或版本变更需重开受影响项。

## 2026-12-21 04:53 · 8790 重启生效（buildE，用户确认后）

**决定**：按用户确认重启生产 8790；旧 PID 24096 → 新 PID 54512；现网加载 buildE 并核验 health/UI/离线起稿冒烟；仍不宣称正式 PROD_ADOPTED。
**原因**：用户选择“现在重启并验收新版”；源码同步已完成且无运行中任务。
**回退**：备份覆盖三文件后重启；回退演练 R\evidence\D-rollback。

## 2026-12-21 · Video-Console VC-Q4：Qwen4 读参考图驱动真实 MiniMax H3 全合成（最终验收闭合）

**决定**：按用户最终验收口径，以本机 Qwen4（Qwen4-35B-A3B-abliterated-NVFP4，Basalt 8118 low）读取参考设定图并写出完整 6 镜 30 秒分镜计划，再由现网 8790（buildE）+ ComfyUI 8188 的真实 MiniMax H3 逐镜 ref2va 生成并经溶解拼接产出成片；不新增源码改动，只新增 `plans/qwen4-fandance.json` 与 `runs/qwen4-fandance/`。Qwen4 用后停止，Qwen4 与 H3 严格单卡串行。
**原因**：用户先说「承接进度然后继续迭代…跑通然后闭合」，随后明确「最终验收项目是让qwen4来跑一个全合成，参考图也在资料里」；参考图为 12-20 上传的成年动漫女性设定图（`<DRIVE>\Cache\Temp\codex-clipboard-72ac6fb4-ca27-4686-be2c-22858f186737.png`）。原 VC-R2（灯塔文案）未执行即被替代。
**结果**：Qwen4 24.37s 产出合法计划（714帧/29.75s/偏差-0.25s，validate errors=[]）；真实 H3 首镜试片 168.5s partial 无 final（pid 38cf0e4f…），整片续跑 276.7s done（s01 复用无新提交，s02-s06 真实完成）；成片 `runs/qwen4-fandance/long_final.mp4` 714 帧 29.75s h264+aac 864x480 24fps、音视频差 0.0s、完整解码无错（sha256 ef43a8d0…）；Qwen4 视觉复核 pass=true score=9（仅 s04 旋转帧轻度动态模糊）；浏览器/自测/边界检查全部 PASS；独立复核 `subagent-independent:ses_d6a0eb9b6ffeDDSzCIBbLn6J9s` overall=PASS，Q1–Q6 全 PASS，prod_adopted_claim_allowed=false（G1–G10 非阻断缺口见报告）。详细证据 `<WORKSPACE>\brain\surveys\20261221-video-console-qwen4\review\Q4-DELIVERY.md`。
**边界/遗留**：Q5 前在队列空/无活动任务时调用一次 8188 `/free` 释放本轮 H3 空闲缓存（事后登记 `frozen.rev1.json` sha256 5181e831…，非 interrupt/清队列）；Q4 s01 复用判据以四证替代字面 `reused_cards=true` 并登记 `frozen.rev2.json`（sha256 07e89df1…）；Q5 为同模型单次非盲自评（score=9 非基准分，有效独立观察为 s04 运动模糊）；未做 chain.py 同条件 A/B、人工盲评、GPU 提速，不宣称 PROD_ADOPTED；内容为成年动漫角色暧昧折扇舞（非露骨，无裸露/性行为）；外部 Ollama qwen3:14b 多次占用 GPU（观测窗口 07:52–08:00、08:10:10；Ollama 日志另见 07:52:35、08:02:29→08:03:12、08:13:14 启动），非本轮脚本发起、未杀未归属。
**回退**：本轮未改生产源码/模型/工作流；如需移除本轮产物，仅删除新建的 `plans/qwen4-fandance.json` 与 `runs/qwen4-fandance/`；README 可用 `README.md.bak-vcq4-20261221` 恢复，facts/decisions 可用 `.bak-20261221-vcq4` 恢复。参考图副本只在本轮工作区，原文件未动。
**重估条件**：若要主张生产采纳/质量胜出，需另做 chain.py 同条件 A/B 与人工盲评；若要换更露骨内容或更长/更多镜片，须另立轮次评估资源与内容边界。

## 2026-12-21 · Qwen4 本地部署应用方案定型（Q4-DEPLOY-20261221，协议 v3.7）

**决定**：Qwen4 本机部署定型为 **low.json 6-16 档 + 512K 上下文（max-context=524288，kv nvfp4，KV 弹性上限约4.1GiB）+ 127.0.0.1:8118 + Basalt 原生 OpenAI/Anthropic 兼容 API**；应用分层为 Cherry Studio 主入口（对话/看图/写作/分镜）、OpenCode 工具型次入口、Qwen4 出片台（8795）生产入口（剧情→分镜→MiniMax H3 出片）。8117 sc117 高配停用；Ollama 关闭；Cherry/OpenCode 的默认主模型保持 DeepSeek，不替换。定型文档：`<WORKSPACE>\agentworkplace3\deliverables\Qwen4本地部署应用-定型方案-20261221.md`；工作区与验收：`<WORKSPACE>\brain\surveys\20261221-qwen4-deploy\`（D1–D6 全 PASS）。
**原因**：用户要求「基于最新的循环协议 找个qwen4本地的部署应用方案的定型吧」。本机 16GB 显卡需要和桌面/ComfyUI/Ollama 共存；low 档 cuda0 3.9GiB + ram 16.0GiB 的 6-16 结构最省显存；512K 上下文 KV 上限 4.1GiB 能覆盖 OpenCode 的 12.4k 工具提示词与 Cherry 20k+ 对话（实测 23,034 tokens HTTP 200 4.38s）；同权重下 nvfp4 KV 比 int8 仅 +0.0063 KLD / −0.23pp Top-1，可接受。Ollama 不能加载 .basalt，且 qwen3:14b 占 9.6GB 时弹性 KV 被挤到 ~20,369 cells 导致 20,281 tokens 请求失败——关闭 Ollama 后通过。sc117 高配 ~10GB/16k 在共存与长上下文上均无优势，停用。
**实测依据**：low-server.log `placed cuda0 3.9GiB / placed ram 16.0GiB / loaded 19.9GiB / kv 0.4/4.1GiB cuda0 elastic slots=1 ceiling=524288 / weights loaded ctx=524288 images=on`；冷加载 16.89s；短对话后整卡 used≈7.8GB/free≈8.1GB；Cherry 23333 网关 200/0.69s；OpenCode 简单问答 rc=0 3.6s + Read 工具 rc=0 1.9s；8795 state qwen port=8118 ctx=524288 loaded=true；`low.json` 备份 `low.json.bak-20261221-ctx4g`，opencode 备份 `opencode.jsonc.bak-20261221-qwen4`。
**已知代价/遗留**：512K 未实填仅测到 23,034 tokens；KV 为弹性，被其他 GPU 程序挤压时实际可用上下文会缩小（看到 context 过长先查显存与 Ollama/ComfyUI 占用）；视频输入因缺 FFmpeg DLL 关闭（仅文本+图像）；Cherry 默认仍 deepseek 且模型列表若未刷新需重启 Cherry；Qwen4 与 MiniMax H3 互斥（出片前停、出片后启）；单并发 max-running=1；未把 Qwen4 8118 注册进本地服务控制台（low.py start 为启动器会退出，由快捷方式/出片台按需拉起）。
**回退**：`low.json.bak-20261221-ctx4g` 恢复 8192 版并 `low.py stop`→`low.py start`；OpenCode 用 `opencode.jsonc.bak-20261221-qwen4` 恢复；Cherry provider_id `320fbab8-…` 改回 8117；`low.py stop` 停服务，`control.py start` 可回 8117 高配。
**重估条件**：需要 >23k/512K 实填或视频输入时另测；Ollama 被其他程序自动拉起或更换更大显存硬件时重评；用户要求 Cherry 默认切 Qwen4 时另改偏好并复测。

## 2026-12-21 · 接手《千地生计》世界书并按整改方案做 v2 体例校准（协议 v3.7）

**决定**：接手 `<WORKSPACE>\agentworkplace1\TRPG-世界书`（千地生计世界书/用户口称扎啤世界书）整改，按 `<WORKSPACE>\brain\briefs\20261221-千地生计-风土志整改方案与交接.md` 先在独立修订层 `W\atlas\revisions\v2.json` 完成 9 篇定标条（V27/V28 两通志 + N286–N288 + N294–N297）：先总后分、原据为主体、推演另列、来源/核阅在后、隐情只入主持。渲染层 `atlaspack.py`/`desk.js` 增 fmt=2 分支，旧 1024 条旧格式和旧卷保持不动；生成 `stage\试读V2` 双读本预览 1029 篇（不写入 I 盘成品目录）。
**原因**：用户要求接手并按中央循环协议改；整改方案指出旧稿把「写到小人物」写成每篇虚构故事、原据后置，旧八栏/verify 判据属旧版，需保留旧数据另立修订层与新判据。
**结果/证据**：`W\evidence\v2-test.json` 32/32 PASS（结构、隔离、顺序、MD 下载=Python md、搜索、离线）；旧卷 50_fish/51_mir 摘要未变；独立只读复核 `A\r2-风土志\review-v2-calibration.json` verdict PASS（9 篇校准通过，附 F1–F8 非阻断建议）；记录 `G0-2.3-地方志整改v2.md`、`v2-criteria.json`、`W\atlas\records\风土体例整改-v2-校准.md`。
**未做/边界**：跨题材（非费伦/规则拓展/短材料）试写未做；51_mir 其余条目未写；旧 1024 篇未逐篇复核；未出包、未正式全量独审、未发布 I 盘；不把 1024 当整改合格数。
**回退**：`src\atlaspack.py`、`atlas\ui\desk.js` 用 `backups\atlaspack.py.1797825246367.bak` / `backups\desk.js.1797825246367.bak` 覆盖恢复；删除新增 `atlas\revisions\v2.json` 与 `stage\试读V2` 即可回旧渲染；旧卷/旧计划/旧回执未动。
**重估条件**：整改方案扩写其余批次或跨题材留出后；旧审回执与新版判据冲突时按协议增补修订号；用户改范围或截止前复核。

## 2026-12-21 · KOTOR1/2 现代化方案与部署

**决定**：采用 KOTOR Community Portal Rev12 高价值核心（K1：K1CP+可编辑 exe 宽屏 3440x1440+HR Menus/HD UI+FadeFix+Dialogue Fixes+Redrob HD 角色；K2：3C-FD Aspyr 修复+TSLRCM 1.8.6+K2CP+Water/Stutter+主菜单宽屏+Redrob HD 角色），不做 180+ 长尾全量。
**原因**：原 Steam 仅暂存未安装，先补装；全量 build 需 DeadlyStream/Nexus 账号交互且含 15GB 过场动画；Nexus cookies 在 Cloudflare 403 下不可用；所选核心全部可直链下载并留有日志/哈希证据。
**回退**：backups/KOTOR1_vanilla 与 KOTOR2_vanilla 完整副本；K1 启动直接 exe，K2 经 Steam。
**重估条件**：需要 4GB 补丁/过场动画/全量长尾时再按 Full Build 补装；K1 Steam 校验会覆盖补丁 exe。

## 2026-12-21 14:20 · KOTOR HD 扩容

**决定**：在角色/UI HD 基础上追加 39 个 DeadlyStream loose-file 场景/特效/UI HD 包，资产型文件直接并入 Override，重复 TGA/TPC 只留 TGA。
**原因**：用户追问高清化完整性；这些包无需账号、风险低、可整体由备份回退。
**未做**：15GB 过场动画、Nexus 独占 Ultimate 行星贴图（Cloudflare 403，无 API key）、少量 TSLPatcher HD 项与全量长尾。

## 2026-12-21T14:54:45+08:00 循环协议 v3.8
用户要求按“可执行是入场券、效果是定案依据；允许主 T 特别高、辅助 T 可低，重点是稳定可控可复现的 T 产物”的逻辑优化中央循环协议。修订为两道门：先可执行门槛，后按主效果排序；未过门不进入排序，单次高效果不能越过执行门，速度/成本只能作辅助且仅在效果接近时用于次序。survey/replace 新增强制 selection 与 G36/G37，工具核结构，业务内容由独立复核核原件。
基线 v3.7 包 137 项 PASS；v3.8 包 166 项 PASS，旧例保持原判，新增缺 selection、占位、轴重叠、reruns 不足/布尔/文本、fixed 空、缺 G36/G37、G36/G37 失败等反例均拒绝。未做独立审阅、未广播、未改任何业务项目或 GPU 服务。出现新误判、版本冲突或下轮调用失败立即复核，最迟 2026-12-28 复核执行器读取。回退按 <WORKSPACE>\agentworkplace3\loop38\pkg\登记\version.json 恢复 v3.7 引用，旧记录与已发生动作保留。


## 2026-12-21 · ComfyUI / MiniMax H3 优化轮（v3.8，t18 后）

**决定**：1. 保持现役 ComfyUI 启动参数 --use-ck-attention --port 8188 --listen 127.0.0.1 与默认 Auto/Ref2VA 行为不变。2. 把已验证的优化作为**可选**落地：安装 ComfyUI-piFlow 1.4.3 + 2/4step pi-H3 1.5 DWD 适配器（ModelScope 校验 SHA256，Apache-2.0/模型衍生许可），在 ideo-draw/draw.py 增 --pih3-steps {0,2,4}（仅 FL2VA）与原生 BlockSparseAttention 参数 --sparse-attn none|spark-attn|sol-attn 等，默认全部关闭；README 记录实测与用法。

**依据（同输入 1344x768/5s/单卡，seed 424242，复现 424243）**：FL2VA 8步 176.7s→6步 124.4s（-29.6%，观感同级）；Ref2VA 6步 132.4s→Spark-Attn 112.4/108.3s（均值 -16.6%）、Sol-Attn 100.3/120.4s（均值 -16.6%，波动大）；pi-H3 DWD 2步（真实场景首帧+内置 Spark）48.2/54.2s（均值 -61% vs FL2VA 6步，-72.7% vs 8步），4步 75.3s（-39.5% vs 6步）；产物均 h264+aac/1344x768/5.17s 可解码，抽帧对照同级。证据 <WORKSPACE>/brain/surveys/20261221-comfy-h3-opt/RESULT.md、contact_sheet.png。

**边界/重估条件**：pi-H3 仅 FL2VA，不能用于 Ref2VA；三视图设定图作 first_frame 会出现三视图过渡，需用真实场景首帧/纯文本；未做多提示词多人盲评，因此不设为默认。若后续多提示词盲评通过，可把 FL2VA 默认切 pi-H3 2/4步，并为 Ref2VA 默认启用 Sol-Attn/Spark-Attn；未测 cache flags/--fast/0.49.2 升级/SelfLift/latent 接力/PrefixStream/Triton。回退：移除 piFlow 目录与两个 pi_h3 适配器，还原 draw.py/README.md 的 .bak-20261221-opt。

## 2026-12-22 05:5x · 决定：Qwen4 部署 v3.8 R2 终判 PARTIAL；排序 C5-L64K 第一（推荐未采纳），现役 C1-L512K 保持

- 背景：用户问“按现行循环协议 Qwen4 本地部署是否已是最佳”并同意开轮；轮次 Q4-DEPLOY-R2-20261222（v3.8 survey+action，profile 含 survey 排序 + action 测试写外部状态）。
- 结论：执行门 6/6 PASS；core_floor：C2-L8K（8192）、C3-H16K（int8/KV/16384@8117）因 33,004-token 被拒 0/6 未过；C1/C4/C5/C6 过。**EFFECT_RANKED：C5-L64K > C6-L128K > C1-L512K > C4-L1M**（primary_t 三项核心并列；约束满足率差次 C5/C6 6/6 > C1 4/6 > C4 2/6；C5 vs C6 余量持平、时延 C5 优）。**首选推荐 C5-L64K（max-context=65536，其余 low 6-16/nvfp4/8118 不变），未采纳未切换**。
- 为什么 G1=PARTIAL：独立复核把 G02（S0 未覆盖 §7 每轴中英四类+X0 结构组合查询）、G14（视频仅 1 条 B 站检索且缺逐视频记录）、G27（frozen/S0 在 S3 开始后生成，冻结时序不成立）改 UNKNOWN；gate.py（claim=review）判 PARTIAL exit 2。核心实测数字/排序/回滚/空闲重载/留出/负对照/声明边界均复核通过。未用改证据或放宽判据换 COMPLETE。
- 为什么不立即切生产：（1）本轮未声明 replace/adopted，协议要求另立 replace 轮做 REFERENCE/INVOKE/OUTPUT 同 run_id 与盲评；（2）n=2 样本、读图 60–110 字合规跨次波动 6→4 / 2→6，C5/C6 领先不具统计显著（若只看长上下文与 validate，C1/C4/C5/C6 完全并列）；（3）用户批准前保持现役。low.json 已还原 524288（`dfb5642f…`），8118/8117 停止，sc117 未改。
- 下一步/重估：用户批准可把 low.json 改 65536 并补 3–4 次重复复测后按 replace 轮采纳；补 S0 四类×中英与 X0 组合查询 + 第二条 B 站检索与逐视频记录以消 G02/G14；下轮先冻结 frozen 再开始 S3；512K–1M 真填满；X0-B/C/D/F 另轮下载安装后同 harness。全部截止 2026-12-29。回退：`backup/low.json.orig`（dfb5642f…）覆盖并 low.py stop；证据/报告在 `<WORKSPACE>\brain\surveys\20261222-qwen4-deploy-r2\`（`FINAL-NOTE.md`、`evidence/gate-result.txt`）。

## 2026-12-22 05:55 · 决定：按用户「切」执行 Qwen4 生产配置切换 C1-L512K → C5-L64K

- 用户批准切换（v3.8 PARTIAL 结论已如实告知：核心实测通过、排序第一；3 UNKNOWN 为调研覆盖/冻结时序）。执行：low.json 仅 `max-context 524288→65536`（SHA `96921f17…`，备份 `low.json.bak-20261222-c5` = `dfb5642f…`）；重启后 `/health max_context=65536 loaded=true`，冒烟全过（短 JSON 18/18、33,004-token 长上下文 6/6、8790 validate errors=[] 6/6 镜 60–110 字 29.75s within=true）。
- 客户端同步上界：Cherry SQLite context_window/max_input_tokens→65536 + 名称/描述 64K；OpenCode qwen4 limit.context→65536（均留备份/旧值 JSON）；Cherry 23333 网关与 OpenCode CLI 实测 200/输出正常。
- 诚实边界：切换后服务实际配置为 64K；不改变本轮 G1=PARTIAL（G02/G14/G27 未补）；n=2 噪声问题仍在 → 若后续 512K 场景需要可一行回退；建议之后补 3–4 次复测并按 replace 轮补正式采纳记录。记录 `surveys\20261222-qwen4-deploy-r2\SWITCH-C5-20261222.md`。
## 2026-12-22 06:00 · 决策：新增「前沿雷达」聚合站并默认仅管理员可见
- 背景：用户要求按 3.8 协议为所有做过的部署/搭建项目做前沿消息收集、沿用聚合平台架构并上架发疯，目前仅管理员可见。
- 决策：沿用标准库单进程+SQLite+原生JS+RSS/Atom+本机 Ollama 架构新建独立项目 `frontier-radar`（8797），不改其它站源码/库；项目清单用「登记表 + 关键词规则」关联消息（透明可改）；网关增加 `admin_only` 动态子域能力而不是写死 host；上线用 `deploy_subdomain.py --admin-only` 并验证非管理员 403。后续若要开放给白名单只读：把 subdomains.json 中 `frontier.example.com.admin_only` 改为 false 并在 gateway nav 权限逻辑中放开，无需改站点代码。
- 理由：沿用既有平台降低维护成本；admin_only 给新站观察期；59 源实测 59/59 可直接抓取，7/8 成项目 30 天内已有命中；离线/浏览器/网关/公网四层验证均有证据。未做：人工盲评、长期稳定性与误配率量化。
## 2026-12-22 07:03 · 决定：危局差事剧本工坊 crisis-forge 交付并判定 COMPLETE（v3.8）

- **决定**：采用 R1「确定性数据驱动工坊」（57 条风险幻想转写 + 13 地点卡 + 12 差事骨架 + 标准库 `forge.py`/`verify.py`，按组合键 `site|risk|scenario|contract` 去重、seed 可复现、台账/覆盖度/队列 + 离线索引）；不采用 R3 本地 LLM 逐份生成（依赖用户正在测试的 Qwen4、21GB 内存、不可复现）、R4 只做灵感表（不完整）、R5 改三源原件（越权）、R6 写死 12 份（不可续产）。交付 `<WORKSPACE>\agentworkplace3\crisis-forge` 与成品 `<DRIVE>\03-Assets\TRPG-1214\危局差事剧本库`（21 份：batch-001 12 + batch-002 6 + holdout 3；组合空间 756，剩余可配 735）。
- **原因/证据**：`verify.py` 三批 PASS；隔离/溯源/复现 54/54/负例 9/9/性能 0.182s/三源哈希未变均实测；独立复核 30/30 PASS；`gate.py` COMPLETE（30/30，exit 0）。证据路径 `<WORKSPACE>\brain\surveys\20261222-crisis-forge\`（`FINAL-NOTE.md`、`evidence\EVIDENCE-G1.md`、`G1-CHECKLIST.md`、`gate-result.txt`）。
- **余项/重估条件**：真人跑团实测未做（仅结构+独立抽读）；旧卷 11 地点为 legacy 背景未按 v2 复核；规则无关（5e DC 参考）；reviewer 记 3 项非阻断（coverage 副作用已恢复并修 forge.py；isolation-check 字段假阳性；notes/fantasy_notes 命名与个别骨架衔接偏硬待润色）；回查 2026-12-29，或用户指定地点/规则系统/需要 batch-003 时重开。
- **回退**：三源只读；删除新增成品目录即可撤销正式成品；删除工作区 `batches/library/registry.json/coverage.json` 即回空工坊（data+forge+verify 可重跑）。

## 2026-12-22 07:20 · 决定：风土志存量复核批次 1（v3.8，S5 回查后 COMPLETE）
- **决定**：按整改方案第 3 步先建全量台账（1034 行）再逐篇重写 P0 高叙事密度总志；本批 12 篇追加进 `atlas/revisions/v2.json` 并另出 `stage/试读V2b`，不改旧卷/旧审/src/旧试读；不在本轮宣称 1024 全量完成或发布 I 盘。
- **依据/证据**：首轮独立复核 FAIL（3 项）→ S5 修订（V01 原据/推演拆分，V15/V18/V06/V11 删改旧主持栏，isolation/grounding 逻辑修正）→ 复验 27/27 PASS → gate COMPLETE（27/27 exit 0）。`<WORKSPACE>\brain\surveys\20261222-fengtu-stock-review\{FINAL-NOTE.md,review.json,review-notes.md,report.json,evidence\}`；W 台账 `atlas\records\存量复核台账-v1.json/.csv`、`存量复核-批次1记录.md`。
- **回退**：用 `W\backups\v2.json.bak-20261222-stock1` 覆盖 `atlas/revisions/v2.json`，删台账/记录/`stage/试读V2b` 即回本轮前。
- **重估条件**：回查 2026-12-29；下一批按 ledger P0 余 38 行继续；如需跨题材/规则拓展留出或 I 盘发布另开轮。

## 2026-12-22 07:23 · 决定：危局怪物图鉴 v2 采用“风险机理×载体×神话皮”确定性迭代并交付 4104 条（v3.8 COMPLETE）
- **决定**：在 crisis-forge 下新增 monster-forge v2（不改 v1/三源）：抽象=57 风险转写；具象=6 载体（生物/器物构装/场所建筑/现象天候/植物菌类/群聚组织）；换皮=12 神话皮（原生+11 神话）；确定性 seed 组合 57×6×12=4104 条，输出 bestiary（MD 分册 + entries.json + 离线 index.html）并复制 I 盘 `危局怪物图鉴`。不采用逐条手写（不可持续）或 LLM 随机生成（不可复现、有内存/显存争用风险）。
- **依据/证据**：audit 0 错、矩阵 4104 全唯一、validate 0 错、HTML 0 外链/缺 id、QA 6/6、复现 27/27 文件一致（tree `f1466f38…`，约 2s）、成品 38 文件 93MB 与工作区一致；独立复核 28/28 PASS；gate COMPLETE（28/28，exit 0）。`<WORKSPACE>\brain\surveys\20261222-cf-bestiary\{FINAL-NOTE.md,review.json,review-notes.md,evidence\}`。
- **回退**：删除 `<DRIVE>\03-Assets\TRPG-1214\危局怪物图鉴` 与工作区 `bestiary\`、`monster_forge.py`、`monster_verify.py`、`BESTIARY-README.md`（及本轮临时 qa/verify 文件）即回退；v1 与三源未改。
- **重估条件**：回查 2026-12-29；下轮可降模板重复度（更多 ritual/resistance 变体）、补插图/六维属性/平衡测试，或按用户指定加更多载体/神话皮/风险。


## 2026-12-22 07:3x · 图生模型迭代：R4-h CPU 原型落地，G1=PARTIAL；不替换现役（v3.8）

- 背景：用户要求「根据 3.8 协议和现有技术资料，迭代一下图生模型（仅限于图生模型这个工程项目）」。范围只覆盖 dance-3d/W3，不碰 W1/W2/W4。
- 决策：按 v3.8 `profiles=[action]`、`scope_type=artifact`，执行路线台账列为「下一轮最先做」的零成本 R4-h（手工/SAM 掩膜分件），产出 `NightReview\R4H-20261222\out\model_42_r4h_rigged.glb`；现役 R1 `final_skirtfix.glb` 保持不动，不写 adopted/complete。
- 结果：六部件标签+27 岛；禁止骨权重 3,406.13→0；arm80 12.57→11.81、seq12 12.14→12.11、f450 IoU 0.9965；开放边 2,012→6,023 为代价；残差 11.81 远超历史强目标 ≤1.5。负对照 ungated 52 岛/12,450 开放边/16,906 fallback 证门控必要。复跑逐字节同 SHA-256 `74577778…`。
- 判定：G1 PARTIAL（claim=review；UNKNOWN:G05 主推未到 T3 重训、G06 无独立留出、G25/G27 计划与 RUNNING 晚于 S3）；B-* 10/10 PASS；独立复核见 `review.json`。
- 失败/教训：SAM 不能在剪影外填色的板上直接跑（须白底）；ref04 前视不以画布 x=256 对称，臂提示须按剪影 run 而不是镜像坐标；裙片掩膜会压到腿导致 fragmentation，须叠加 leg-bone 距离门控 y≤0.50 与连通清理；权重约束后禁止骨质量统计要用 `jo_new` 重算（旧 `jo` 会虚报 1199/50）。
- 回退：删除 `R4H-20261222\` 与 `<WORKSPACE>\brain\surveys\20261222-tusheng-r4h\`；旧版/基线未改。回查 2026-12-29，解锁=GPU 独占空窗或用户批准 + 预算/许可。


## 2026-12-22 07:35 · 决定：怪物图鉴概念图先走工坊底层 art_pipeline 小样（pilot-01，6/6 成功）
- 先用 rt_pipeline.py（Ming-Image 2 生物/场景/现象/植物/群聚 5 张 + Qwen-Image 2.1 透明危器 1 张）验证「图鉴条目→提示词→出图」链路；不改工坊源码/基线；不宣称工坊产品化网页台已实现。出图期间短停 Qwen4 8118，完成后用 <DRIVE>\Dev\Python\Python312\python.exe low.py start 恢复（health 200，惰性未加载权重）。交付 <WORKSPACE>\agentworkplace3\crisis-forge\bestiary-art\pilot-01\ 与 I 盘 危局怪物图鉴\concept-art\pilot-01\（6 PNG + 联系表 + manifest + prompts + 日志 + README，23 文件 SHA 一致）。下一步如继续：写「图鉴条目→prompt/CSV」批量桥接与审片登记；当前不改任何已审证据。

## 2026-12-22 07:55 · 决定：图鉴升级 v3，威胁来源优先于怪物外观
- 用户明确「要的是暗示的威胁来源，不是元素拼拼乐；怪物只是风险载体，风险从敌人到社会、从心理到物理」→ 新增 57 条 risk_abstractions，载体语义改为风险维度，条目先讲 threat_source/四层风险/暗示线索/复发机制/杠杆，再讲形体；遭遇种子三层递进；重生成 4104 条并同步 I 盘。后续概念图提示词也应围绕「暗示威胁来源」设计（而不是往怪物身上堆元素）。


## 2026-12-22T08:11:55+08:00 · 回滚 v3.9；改用《循环协议更新协议 v1.0》+ 循环协议 v3.8.1 判例钩子

**决定**：按用户纠正回滚 v3.9（移出 briefs 留档），恢复 v3.8 为唯一现行正文；单开《循环协议更新协议 v1.0》管“如何更新循环协议”；循环协议仅以 v3.8.1 修订号加非强制判例钩子，判例库保持独立。
**原因**：上一轮把领域验收（P0）直接写进循环协议前置条款属于层次混淆；正确层次是循环协议（通用）→ 判例库（可选参考）→ 项目 frozen 清单（强制重验）→ 更新协议（改协议的协议）。用户明确“应该独立开一个该如何更新循环协议的协议……协议上留个钩子可以参考判例”。
**回退**：v3.8 原文件未动；v3.9 移入 motion-skeleton\archive\reverted 并标已回滚；facts/decisions 有 `.bak-v39-20261222` 与 `.bak-rollback-v39-20261222` 两级备份。


## 2026-12-22 08:3x · 决定：全身分块自动化 v1 管线跑通但抽卡审核 FAIL（52.4%），按预注册保留失败不重抽（v3.8.1）

- 背景：用户「需要抽卡审核就抽卡审核，就按这么说的弄吧」→ 按 v3.8.1 开全身分块自动化专项，先预冻结 G0/S2/RUNNING 再执行（修正上轮 G25/G27 时序）。
- 决定：单命令 `run_div_pipeline.py` 从 R4H 六部件标签派生 Face 得 7 块多节点 GLB（`9a5fb962…`）+预览+21 抽卡；抽卡 52.4% 未过 90% → B-SAMPLE-AUDIT FAIL，按预注册不重抽不调阈值；不替换现役、不写 adopted。
- 教训：① 抽卡卡不能用未做可见面深度/行位移的裸顶点投影（S03/S11/S12/S17/S18/S19 落白底/错位）；② Face 块只是 y>0.84 上头部 4,001 面，不是完整脸；③ 遮挡点会投到别的表面（S01 裙点投到丝袜腿、S06 臂点投到腰饰）。
- 下一步：修订版改为可见面采样或 per-block 隔离渲染抽卡、按 RIF 重定 Face 独立网格；再服装 X2 与脸外观专项。回查 2026-12-29。

## 2026-12-22 08:40 · 决定：发布《节省协议 v1.0》并挂到全局 AGENTS.md §6
- 决定：把成本纪律作为独立协议叠在循环协议 v3.8 之上（冲突取更严者）；所有 Agent 批量/多轮/长会话前必读 `<WORKSPACE>\brain\briefs\20261222-节省协议-v1.0.md`；v3.8 仍是验收/证据协议，正文不动。
- 原因：500+ 对账暴露的空转、全量重做、一次性调研、长上下文与并行 loop 教训；不改规矩下次还会烧。
- 回退/重估：AGENTS.md/facts/decisions `.bak-20261222-saving`；回查 2026-12-29 看单轮工具数/重做次数/是否先小样/上下文是否 600k 前交接。


## 2026-12-22 08:5x · 决定：图生角色项目按 v3.8.1+节省协议重新定型，弃旧工程文件，VRM 独立头身底模 smoke 通过

- 新项目 `<WORKSPACE>\agentworkplace3\tusheng-rebuild\`；弃用旧 `model_42.glb`/R4H/DIV 产物；底模换为具有独立 Face（9 材质/560 morph targets）、Body（Tops/Bottoms/Shoes primitive）、Hair 的 VRM 头身。
- smoke 用 @three-ws/render 1.33s 产出全身正/侧与脸部 4× 特写，五官清晰可辨；L1 smoke 通过，待下一轮做 ref04 脸部贴图/服装重贴与 3 样本闸门；旧版只读封存。


## 2026-12-22 09:0x · 决定：图生重构用 VRM 底模先做 ref04 配色小样过 3 样本闸门，暂不做几何替换

- 不改 base_A 网格/骨架，只脚本重着色 8 张贴图（红发/红瞳/炭黑上装/暗鞋）+渲染 3 样图；因外观口径（脸型/发型/服装件）未确认，按节省协议停在 3 样本闸门，不继续全量。

## 2026-12-22 10:4x · 发布《循环迭代协议 v4.0（人类可读成果交付版）》，退役跑分/gate 交付环节（U5）

- 决定：按《循环协议更新协议 v1.0》U0–U5 发布 v4.0（`<WORKSPACE>\brain\briefs\20261222-循环协议-v4.0.md`，SHA-256 `4789976A3A8B46899F4678F41D7C73C9D9C4097CDB1EA7963911CBB63A9CB976`，MD5 `C337FDEEAFCF778756E208C895CC8116`），替代 v3.8.1；U4 用户批准原话：“那就把跑分交付这个环节取消掉吧”“我的意思是把循环中所有的跑分相关内容 都是替换为人类一般可读的成果交付，来做这个循环协议的更替”，并于 2026-12-22 10:4x 明确选择“确认发布 v4.0（推荐）”。新交付环：半页交付卡 → 可看可用实物/小样 → 一页人话交付单 → 用户点头；L0/L1 复核可选，L2/关键交付必做独立人话复核（只谈实物，不做逐行对账/打分）；G01–G37/B-*、PASS/FAIL/PARTIAL/COMPLETE、gate.py、review.json/frozen.json 对账一律退役；旧轮只读不追改、不自动迁移（理由见提案 §4）。
- 证据/记录：提案与 U0/U1 反例 `<WORKSPACE>\brain\briefs\20261222-循环协议-v4.0-提案.md`；独立复核 rc1“需修改”→rc2“可发布” `<WORKSPACE>\brain\briefs\20261222-循环协议-v4.0-复核记录.md`（reviewer `ses_d64621f2effedFrx0RSmyX799s`）；草案 `20261222-循环协议-v4.0-rc1.md`、`-rc2.md` 保留。
- 同步：`<WORKSPACE>\brain\briefs\20261222-节省协议-v1.1.md`（SHA-256 `10464488883E56B8C42EAE88CF2998C7B35DF97F09F1136F2C1CF5A2562F191A`，MD5 `B737EC7B4D084A0A4CA85592660F87EB`）取代 v1.0 作为入口；`<WORKSPACE>\brain\AGENTS.md` 已加 v4.0 交付条款并改指 v1.1。旧 v3.8.1 与节省 v1.0 原文未改（v3.8.1 SHA-256 `74448EF1B6E1E0EFD688C7DA542EE14C0B04E1C95654D3F208414FEBB1784A8C`；节省 v1.0 SHA-256 `F53EF2DF46808B10B6D760FA4BAEAD2865F6A64F8DD0164BBE9E283068A2B3BA`）。
- 回退：改前备份 `AGENTS.md.bak-20261222-v40`、`facts.md.bak-20261222-v40`、`decisions.md.bak-20261222-v40`（哈希见提案 §5）；回退=三份备份还原、v4.0 移出 briefs 归档并标已回滚、AGENTS 指回 v3.8.1+节省 v1.0、facts/decisions 追加回滚记录、读回验证。广播：未做外部广播（仅更新 briefs 与 AGENTS 入口）；实际读入：本会话已读回 AGENTS/v4.0/v1.1；首次新轮使用：待发生。

## 2026-12-23 · 决定：把“伪人工（人机混合）路线”列为交付/重构的正式候选

- 决定：按用户 2026-12-23 指示“以后有必要考虑这种伪人工手段”，以后每次路线比较、重构、选型必须至少评估一条非全自动（伪人工/人机混合）路线——如 Blender/参数化底模 + 脚本 + 人工看图修形（改脸型/发型/服装独立件/UV/贴图/绑骨）；不得只列 AI 自动生成或现成模板，并在交付卡写明选或不选的理由。AI 自动路线连续 2 次视觉验收不过，必须重开伪人工路线评估。已写入 `<WORKSPACE>\brain\AGENTS.md` §2。
- 依据：12-14 `avatar2` 参数化建模曾在 `Compare4.html` 四路对比排第一却未进入后续路线台账；12-22 图生重建只走 AI/VRM 脚手架，Blender 仅被当查看器/导入器；用户 2026-12-23 指示。
- 回退：改前备份 `AGENTS.md.bak-20261223-pseudomanual`、`facts.md.bak-20261223-pseudomanual`、`decisions.md.bak-20261223-pseudomanual`。

## 2026-12-23 · 决定：确立“简单闭环 → 工程规范 → 革新”开发研究范式

- 决定：按用户 2026-12-23 指示写入 `<WORKSPACE>\brain\AGENTS.md` §0.1：① 先用现有技术路线跑通看得见、用得着的简单闭环（哪怕手工/伪人工），再凹质量到工程规范；② 前两步没站住，不追技术革新或范式革新；③ 技术革新与范式革新对称，二者都可从外界引入，但必须服务于已闭环的主线，不能拿外部新概念/新协议/新模型绕开未闭环问题；④ 先做指标、先换路线、先改协议、先追新模型 = 跑分/漂移。
- 应用：图生模型等项目的下一轮先做“现有路线的最小闭环交付”，不再先上四阶段生成/新协议/新模型对比。
- 回退：改前备份 `AGENTS.md.bak-20261223-paradigm`、`facts.md.bak-20261223-paradigm`、`decisions.md.bak-20261223-paradigm`。

## 2026-12-23 · 更正 §0.1 研究范式：第一阶段是公开项目工程整合落地（最简单），新技术/新范式引入是后面需讨论的部分

- 用户更正原话：“我们应该在该领域公开项目工程文件尽可能地整合落地 是这个最简单 然后后面新技术和新范式的引入，这个是后面难的需要讨论的部分”。
- 更正内容：已改写 `<WORKSPACE>\brain\AGENTS.md` §0.1 为四步：① 第一阶段（最简单）= 找该领域公开可用的项目工程文件（代码/权重/工作流/工具链），尽可能原样整合跑通落地成端到端闭环；不重造轮子、不先追新模型/新协议，伪人工/Blender 只是工具之一或兜底而非主体；② 第二阶段 = 闭环后凹到工程规范；③ 第三阶段（最难、需讨论）= 引入新技术与新范式（对称、可从外界引入，但不自动启动）；④ 顺序反了就是跑分/漂移。
- 回退：改前备份 `AGENTS.md.bak-20261223-paradigm2`、`facts.md.bak-20261223-paradigm2`、`decisions.md.bak-20261223-paradigm2`。

## 2026-12-23 · 发布双协议：《探索协议 v1.0》+《交付协议 v1.0》，节省协议同步 v1.2（U5）

- 决定：按用户 2026-12-23 明确指令“那就搞双协议吧，探索就读探索的 交付就读交付的”，发布双协议：探索轮读 `<WORKSPACE>\brain\briefs\20261223-探索协议-v1.0.md`（SHA-256 `A8F0010946136C805C72896C93536D63B391D538BB91DE224304311A5574E0F6`，MD5 `CDC5F6343E086436E034C1B6DAA7DA7C`）；交付轮读 `<WORKSPACE>\brain\briefs\20261223-交付协议-v1.0.md`（SHA-256 `F3C5AAB14048A01FF077AEADC7FC35EDE6276B1780FB65E0B3AF5DD7AF337915`，MD5 `94337AC151A5522D4B423A887495EBB6`）。原 `循环协议 v4.0`/`v3.8.1` 原文只读留档，交付内容并入交付协议 v1.0。
- 内容摘要：探索轮=先广后深、至少两类方法族（含公开工程整合/伪人工非全自动基线）、事无巨细查一手证据但有预算、反驳优先+最便宜证伪实验、慢慢打磨测试方案、多候选可并存不提前唯一定型；产出候选地图+推荐最小实验/小样。交付轮=保留 v4.0 人类可读交付底线（半页交付卡→实物/小样→≤12行一页人话交付单→用户点头；L0/L1复核可选、L2/关键交付独立人话复核必做；改前备份/自检/重试2次停）；新增有界承诺（只冻结一个小样/批次并写重开条件）。切换：探索→交付需用户点头；交付连续2次验收不过（视觉/功能/数据等）/关键假设被推翻/新不确定性→回探索；判不准默认先探索。删除探索入口混入交付协议（§2去“方向未定”、§4限定轮内小选型）。
- 过程/留证：提案与 diff/回放 `20261223-双协议-提案.md`；独立复核 `20261223-双协议-复核记录.md`（rc1“需修改”4项必改→起草者已全部修订进最终稿）；草案 `20261223-探索协议-v1.0-rc1.md`、`20261223-交付协议-v1.0-rc1.md` 保留；U4 用户原话见上。同步：`20261223-节省协议-v1.2.md`（SHA-256 `5B2EE1274383931FE9C57BA0CD1F0DBB1901B33DFCDE6C2314BE64425E6FBEB7`，MD5 `70E5CBC64BCC299E6B10B477A5F49B38`；v1.2 将探索轮视为“深度调研”、上限以探索卡为准，L2指向交付协议）；`AGENTS.md` §0.2 双协议入口 + §2/§6 指针改双协议/节省 v1.2。旧 v4.0（SHA-256 `4789976A3A8B46899F4678F41D7C73C9D9C4097CDB1EA7963911CBB63A9CB976`）、v3.8.1、节省 v1.1/v1.0 原文未改。
- 回退：改前备份 `AGENTS.md.bak-20261223-dualproto`、`facts.md.bak-20261223-dualproto`、`decisions.md.bak-20261223-dualproto`；回退时恢复三者，节省 v1.2 移出 briefs 标“已回滚”并指回 v1.1，两份新协议移出 briefs 归档标已回滚，旧 v4.0/v3.8.1 可指回，追加回滚记录并读回验证。广播：未做外部广播（仅更新 briefs 与 AGENTS 入口）；实际读入：本会话已读回 AGENTS/v1.2/两份新协议；首次新轮使用待发生。

## 2026-12-23 · 决定：图生模型旧路线完全推翻隔离，按探索协议 v1.0 重新开始探索

- 背景：用户指令「根据新的协议，先把图生模型这块完全推翻隔离，先探索（基于探索协议）现在的业界建模技术、规范」。
- 处置：六个旧目录整体移入 `<WORKSPACE>\agentworkplace3\_isolated\20261223-tusheng-old\`（dance-3d 82.78GB、tusheng-hybrid、tusheng-rebuild、tusheng-ref、tusheng-stdgen、motion-skeleton），索引与回退见该目录 `INDEX.md`；`<WORKSPACE>\brain\projects\dance-3d.md` 加隔离头注；旧结论（路线排序/Study41–92/VRM 底模方案/lochara 整合与自拟合同/R4H、DIV 产物）一律作废，不作新前提。
- 新起：探索工作区 `<WORKSPACE>\agentworkplace3\modeling-explore-20261223\`，探索卡 `ECARD.md`（问题=业界图生 3D 角色技术族+资产规范；四方法族；预算 ≤2h、检索 ≤15 次、只读一手来源、不下载不跑 GPU）。
- 回退：按 INDEX.md 的 Move-Item 清单还原六个目录，恢复 `decisions.md.bak-20261223-isolate` 与 `projects\dance-3d.md.bak-20261223-isolate`，删除 modeling-explore-20261223。

## 2026-12-23 · 更正：图生模型探索误做成「图生 3D 生成」调研，按用户更正只重做「建模工程」调研

- 用户更正原话：「不对 怎么还在图生模型，我不是让你只调研建模工程吗？」——探索范围是业界 3D 建模工程技术、规范（角色/道具/环境的流程、拓扑、UV、面数/LOD、命名、绑定、质检、影视管线），不是图生 3D 生成模型。
- 处置：已杀 TRELLIS.2 试跑进程（未产出文件）；按旧口头批准建的 `<WORKSPACE>\agentworkplace3\modeling-deliver-20261223\` 整目录删除（新建、无用户数据）；按用户「停 comfy」停掉的 ComfyUI 8188 保持停止（启动脚本 `<WORKSPACE>\ml\ComfyUI\start_comfy.vbs`）；重写 `<WORKSPACE>\agentworkplace3\modeling-explore-20261223\` 的 ECARD/REPORT/CANDIDATES/SOURCES 为建模工程版（15 次检索，来源 68 条）。
- 结论要点：行业 8 段流程、六条技术族（SubD 硬表面/雕刻/布料/毛发卡/扫描清理/程序化）、成文规范数值（拓扑环线、面数、UV texel density 与 padding、命名前后缀、骨名、4 影响权重、质检、USD/Alembic 影视管线）。
- 旧隔离决定不变（`_isolated\20261223-tusheng-old\` 保持只读留档）。

## 2026-12-24 · 发布：探索协议 v1.1 + 节省协议 v1.3（验证式采样条款增补）
- 触发：用户转发 B 站 BV1778J6tEMg（Stanford LLM-as-a-Verifier/arXiv:2607.05391 简述）+「这个能不能写进协议里」「写进去吧」。
- 变化：探索协议 §2 新增「多候选 + 验证择优（可选）」（N=3–5 独立候选 + 显式评分细则，写进探索卡；候选生成不计入重做次数，≈8× 成本按节省协议计入预算）；节省协议 §四 新增验证式采样成本条款（≈8×、仅高价值判断/小样、不用于批量）。交付协议未改（复评钩子仅提案保留）。
- 入口：`E:rainriefs61224-探索协议-v1.1.md`（SHA-256 `3FC172183EBB5A4B5595628BD03B22013A50CCCF9B5DB3D36591C2F3AC60E3A1`，MD5 `DBD31FD2DB17F3902A102C72DA00B878`）；`20261224-节省协议-v1.3.md`（SHA-256 `A1F4371FEF2468E39EAC85A92C9313AA9ED8A666EDA15741456BF4667B5E82B0`，MD5 `EF58592005C2EB4630ACD796F5A975C3`）；旧 v1.0/v1.2 原文保留只读。
- 过程：提案 `20261224-验证式采样-协议增补-提案.md`；复核 `20261224-验证式采样-复核记录.md`（两轮，第二轮通过）；AGENTS.md L31/L51/L89 已同步；回退=AGENTS.md 改回旧文件。
