# epub-conversion — 有声书书库 EPUB 统一化/替换项目

> 2026-12-14 更新。批次、累计和后处理分开核对。

## 是什么（一句话）

把有声书阅读器书库 `<DRIVE>\新建文件夹\电子书` 里的非 EPUB 书籍（pdf/mobi/azw3/docx/chm…）用 Calibre 便携版批量转成 EPUB 并**原位替换**，原件备份到 `<DRIVE>\EPUB书库`，同时改键阅读器 data 下按路径索引的 JSON；另处理"扩展名是 .epub 但真身是 pdf/mobi"的误标书。

## 管线与脚本（都在 `<WORKSPACE>\epub-conversion\`）

1. `convert_library.py` — 主程序：扫描书库 → `ebook-convert.exe` 转换 → 质量检查（文本字符数 + 目录条数）→ 状态写 `state.sqlite3` 的 `books` 表。状态：`converted`（转制合格）/ `copied`（源即合格 epub，复制进镜像）/ `warning`（文本 <100 字符，疑似扫描件）/ `failed`。
2. `swap_library.py` — 置换：converted 的 EPUB 放进书库原位，原格式文件移入 `<DRIVE>\EPUB书库` 同相对路径备份，并改键 `<DRIVE>\有声书阅读器\data` 的 `book_meta/progress/book_lang` JSON。warning/failed 不动。
3. `recover_formats.py` — 鉴定误标 epub（按内容识别真身），副本放 `review/recovered/`，结果在 `review/recovery.json`。
4. `convert_recovered.py` — 用鉴定出的真实格式副本重转 EPUB，成功后原位替换，损坏原件备份。
5. 质量判定口径：**converted + copied = 合格；warning + failed = 待人工复核**。
6. `fix_toc.py`（2026-12-13 深夜上线）— 给"未检测到目录"的 warning 书生成 NCX + nav.xhtml 目录：从正文识别 `Chapter N`/`第N章`，命中行密集相邻的页判为印刷目录页跳过；注入校验后换入书库。两批共补 25 本；28 本正文无章节标记，不补（阅读器自有文本章节检测兜底）。
7. `ocr_books.py`（2026-12-13 深夜上线）— 扫描件 OCR：pymupdf 渲染页面 → 本机 ollama `qwen3-vl:8b` 转录（横版跨页自动切半）→ 组装 EPUB 换入书库、原件备份、阅读器 JSON 改键。逐页落盘 `<DRIVE>\EPUB转换工作区\ocr\<sha1>\pages.jsonl`，中断可续跑。防护：`num_predict` 4096 封顶 + 看门狗硬断连。排除：漫画（`_扫描件待识别` 等 183 本）、地图/角色卡/<10 页小册。

## 2026-12-14 核实结果

- 首轮 6029 本已完成。最新主批次于 12 月 13 日 18:18 启动，14 日 00:26:07 结束。status.json 显示 complete，6031 本全部处理，剩余 0。转制 1388，复制 4083，警告 529，失败 31。5471 本通过主批质量检查。560 是当时的复核数，不能当作后处理后的剩余。
- state.sqlite3 的 books 表累计 6115 条历史路径，转制 1388，复制 4159，警告 531，失败 37。含旧路径和已换出的书，不代表当前书库册数。
- 00:26 第二轮 swap 日志 221 行，逐行核验 221 份 EPUB 及 221 份备份均存在。00:27 的 recover-convert 日志 25 项完成。00:47 目录修复日志 18 项覆盖、47 项跳过。各组可能重叠，不能直接从 560 中扣减。
- 06:15 另有 ocr_books.py 在运行。查 ocr-run.log、最新 ocr-log CSV 及实际进程，锁文件存在本身不能说明主批在运行。旧 review/queue.json 和 12 月 13 日任务单仅作历史参考。
- <DRIVE>/EPUB书库 同时存放镜像和原件备份。<DRIVE>/看书 已并入其他目录。历史盘点见 <WORKSPACE>/agent-hub/_snapshot/20261214-0615/epub-conversion.md。

## 2026-12-14 上午补充（OCR / 补目录）
- OCR 试点《接受美学与接受理论》496 页 → 25.2 万字 EPUB 已入书库并验证（仅 p392 模型两次 500，缺 1 页）。
- 全量 OCR 自 00:53 运行中，候选 256 本；实测 15–32 s/页，预计数天。运行日志 `<WORKSPACE>\epub-conversion\ocr-run.log`，逐本结果 `ocr-log-*.csv`；曾因模型对地图书失控生成挂死，加防护后重启，页级缓存零损失。
- 主批 + 置换 + 误标重转 + 目录补全部完成：书库内可用 EPUB 5547 本（1388 转制 + 4159 复制）；failed 37 本为加密 PDF / 结构损坏 / 旧式 .doc/.chm，留待人工。
- **坑（已修）**：误标 epub 的备份路径与转换输出路径相同，swap_library 每跑一轮就把书库/备份再对调一次（131 本被换回损坏原件）。`fix_mislabeled.py` 已全部校正并把 DB 记录钉成 copied；swap_library 已在置换成功后自动钉记录，勿回退这段逻辑。

## 后续核验

OCR 运行时只读核查，不重启或清理工作区。结束后按当前书库路径、置换、重转和 OCR 结果去重，复核警告和失败。

## 相关文件

- 状态/日志：`<WORKSPACE>\epub-conversion\state.sqlite3`、`status.json`、`run.log`（首轮全量）、`recovery-resume.log`（当前轮）、`swap-log-*.csv`
- 复核队列：`<WORKSPACE>\epub-conversion\review\queue.json`、`review\index.html`（人工复核界面）
- 误标书：`<WORKSPACE>\epub-conversion\review\recovered\`、`review\recovery.json`

## 2026-12-14 晚 · 书库翻译与 OCR 低显存切换

- 本条更新此前运行状态。旧 Ollama qwen3-vl:8b 翻译和 OCR 已停，旧模型已卸载。用户要求先优化、同步记忆，再只恢复翻译。OCR 仍暂停，勿直接重启旧 ocr_books.py --apply。
- 翻译入口 <DRIVE>\EPUB转换工作区\zh_batch_20261214\resume.bat → queue_zh.py。使用 <DRIVE>\Qwen4-SC117\low.json 的 Basalt qwen4-sc117，127.0.0.1:8118/v1，实测上下文 8192。共享模块 <WORKSPACE>\epub-conversion\lowvram-20261214\engine.py。无 Ollama 自动回退。先查进程、progress.log 末尾和 /v1/models；服务离线时用 <DRIVE>\Dev\Python\Python312\python.exe <DRIVE>\Qwen4-SC117\low.py start。
- 单次测试模型专用显存 6.97 → 4.74 GiB，Basalt 日志显示约 16 GiB 放入 RAM。仍用 GPU，非纯 CPU。两个新客户端共享单请求锁，间隔为请求耗时的 85%（3–45 秒），系统可用内存低于 4 GiB 时等待。实际负载随请求变化。详见 projects/epub-conversion.md。
- <WORKSPACE>\epub-conversion\lowvram-20261214\checkpoint.json 已按日志、state.sqlite3、主库 EPUB 与原件备份核对，保存 6 组待改键路径、4 本跳过和第 11 本《神经网络原理》的路径。旧 CSV 因缓冲为空，勿据此判定没做过。未改阅读器 JSON。第 11 本 540/654 页片，pages.stopped.jsonl 是停机快照，原 pages.jsonl 在 <DRIVE>\EPUB转换工作区\ocr\8519151c3a14db3c。
- OCR.STOP 保持暂停。新 ocr_resume.py --resume-pages 仅供确认恢复后移开 OCR.STOP 并用 H 盘 Python 续当前书页片。已做一张既有页对照，尚未整本验收。此入口不换书、不写索引。后续入库前须核对 OCR 质量、合并 checkpoint.json 的 rekey，备份阅读器数据，避免遗失旧映射。
- 翻译切换前 cache.sqlite 1152 条，当前 Cosmere_RPG_Errata_v103.epub 日志 198/332。保留文本哈希缓存，同书可能混合两模型译文。翻译目录 STOP 文件用于暂停，worker.lock 为进程锁。每批最多 10 段、约 1050 字符。检查进程、端口与 translated 增量，不能只看锁文件。
- 翻译脚本已备份为同目录 queue_zh.py.bak-20261214-low，E 盘上述目录另存脚本、日志和 cache.sqlite.bak。回退时先用 STOP 等待退出，备份现行脚本后恢复旧脚本即可，保留最新数据库。旧脚本将重新占用 Ollama，先确认资源。未改系统启动项。

- 20:39 另一个 nohup 进程拉起旧 OCR，已在第一本处理期间停止，无新增置换。旧入口 ocr_books.py --apply 已增加 lowvram-20261214/OCR.STOP 暂停检查并验证，备份 lowvram-20261214/ocr_books.py.203854.bak。恢复新页缓存任务时也要避免旧入口同时运行。

- 20:43 翻译实测首批 JSON 校验失败，已改为逐段标签对齐，单段直接翻译，由本地编码 JSON。保留质量检查和拆分重试。旧适配器备份 engine.py.bak-json。

- 20:44:26 已同步后恢复翻译，启动时 PID 51380（后续以实时为准）。Cosmere_RPG_Errata_v103 从 198 推进到 238/332，拆批重试后继续，缓存 1152 → 1192，SQLite quick_check 通过。21 次短采样整卡显存均值 6388 MiB，GPU 平均 32.48%、峰值 99%，当时可用 RAM 约 8.3 GiB。仅翻译在跑，OCR 暂停，Ollama ps 为空。与此前双任务负载不同，不能视为长期保证。

- 20:56 初译适配器更新为 lowvram-20261214/numbered.py，逐行编号并验证数字、图片标记和重复译文，拆分重试。queue_zh.py 部署与 E 盘副本 MD5 e3c37bfa79ecb6754a17e07c7f70b611，切换前缓存 1770 条，备份 cache.2056.sqlite.bak 和 *.bak-2056。续跑优先上次启动的主库 EPUB。书名与实际内容冲突的 Babel.pdf（苏美尔语文集）按哈希待核。结构检查通过不代表精校完成，Cosmere 勘误等有跨段重复及数字差异，见 qa-20261214-205402.csv、review-2052.csv。

- 21:04 书库初译已接入 recovered-inputs.json。Eurotemps、Last Light of the Sun 原件为误标 RAR，译前核实双 SHA256 和 ZIP，输出仍按 G 盘原目录，保留原包。单段未通过时先存合格片段，末尾只重试失败段，有缺段不发布。主库脚本和 E 盘副本 MD5 e563401e49b32f529ebcc8ab1ce28ae0，备份 *.bak-2104 和 cache.2104.sqlite.bak（2537 条）。lowvram-20261214/epub-screening.csv 为 20:47 快照中 5210 份未配对 EPUB 的粗筛，非实时剩余量。Cosmere_RPG_Errata_v103（串段修订稿）.epub 在同一工作区，调整 68 块，未覆盖主库。

- 21:10 已核对 422 份 PDF（lowvram-20261214/pdf-audit-2110.csv）：409 份抽样文本稀少，6 加密，3 文件头无效，1 无页，2 中文，唯一密集外文为实际内容与文件名不符的 Babel.pdf。OCR 保持暂停。Locus 第663期镜像验证通过，已复制到 E 盘，recovered-inputs.json 现共 3 项（备份 .bak-2107），运行中的 60872 仅加载了前两项，Locus 需下一次正常启动载入。两份企鹅系列镜像虽为合法 ZIP 但只有错误响应，不作为译源。

- 21:25 Politeness 已补译第404、422、666段并经 assemble_reviewed.py 回读，671/671 去重段，主库原目录译本675块、18个书脊文档，原件未变。progress.log 中该书 review 早于独立发布，统计时合并 lowvram-20261214/published-reviewed.jsonl、paired-translation-2112.csv（3份补齐）和实际成品。7份前言修订稿保存在 preface-fixes-2115（22段，其他文件逐一比对），未覆盖主库。原件兼容性复核及剩余疑点见 review-evidence-2115.json。

- 21:31 Calculus 源 EPUB 是 PDF 重排，公式失真。工作区 calculus-reference 有 63 张原页，58 个非空白页与 EPUB 原锚点完全对应。运行 calculus_stage.py 可只读查缺，文本齐后生成独立 Calculus-bilingual.epub（对照式，勿发布 test-only 或 original-reference）。仅在初译退出本书、全部校验后再核对目标是否已存在。已按 PDF 第17页核对和补译去重片段 136–138。原书和镜像未修改。

- 22:21 Calculus（中文版）.epub 已由 publish_calculus.py 写入主库原目录，SHA256 282ee84ca468c1b39c2154a253e459d4531812810f6c6309e116b3f5e0ed12ff。队列 review 的 10 段均已对照原页补齐并回读。共 251 条修订，1804 块，15 个书脊文档，58 张原页，569 个保留的公式片段仍可能提取失真，请依原页复核，非数学终校版。最终统计合并 published-reviewed.jsonl。

- 22:25 主库其他\donald-trump-and-the-lie.epub 是双栏错行版，原件未动。通过 STOP 正常退出旧进程，缓存 quick_check 正常；从镜像同名 PDF 文字层按栏拼接，<WORKSPACE>\epub-conversion\lowvram-20261214\recovered-9783092a5fec\paper.epub 为已验证输入，92 块、121 个去重片段、7 图 2 表、参考文献保留原文。recovered-inputs.json 已添加映射，旧映射备份在该子目录；reflow.py 记录生成方式，测试包不可发布。新单实例 25920 用 qwen4-sc117，已核实载入映射。日志中的 paper.epub 对应原书，人工补译按 paper.epub 的 SHA256 计算，输出须使用主库原名。

- 22:51 donald-trump-and-the-lie（中文版）.epub 已发布至主库其他目录，SHA256 7e9e0b3a60b96c0cca76c47cf26f2e2ecb19b20ad21b0dfdddd8ce3a3ead62b8。paper.epub 的 17 个未通过项均已核对补齐，合计 42 处人工处理；121/121 个片段、92 块、9 个原图表、94 个参考文献块回读通过。原图表内部标签和参考文献保留原文，图表标题和说明已翻译。详见 recovered-9783092a5fec/publish.py 及 published-reviewed.jsonl，勿重复计为失败。

- 22:54 通过 STOP 在 84/223 断点退出 25920，备份缓存 backup-2254/cache.sqlite.bak（4738 项，quick_check 正常）。两处 queue_zh.py 新 MD5 ab0846aff4ef5c525adb37a8e0ed6946，连同 assemble_reviewed.py 各有 .bak-2254。新增 bookproof.py 检查正文回读、图片与原始哈希，按原书哈希加载 glossary-*.json，复试前可读取同书同段的数字一致补译。回退仅在退出后成对恢复脚本与 assemble_reviewed.py，保留最新缓存。单实例 24848 续跑，OCR.STOP 保持。
- 22:58 Survival Horror（中文版）.epub 已发布，SHA256 ab2785709233253359d05a53ae60e1147309a6e1ec34ccdd11635c44a265fc2a，223/223 去重片段，228 块均与缓存应用译名表后完全相同，3 个书脊文档，个别 hidebehind 保留英文。A类勘误（中文版）.epub 依双语原页恢复 11 块（旧 EPUB 中文乱码），记录见 published-reviewed.jsonl。上一轮13项复核分类在 review-25920.json；按原件路径和哈希去重，勿重复计入。

- 23:04 复核 review-25920.json 的 Math.chm，用 Calibre 内置 chm.chm 直接读取 MathOperation.htm 和两张嵌图，恢复翻译 Math（中文版）.epub，核对公式与矩阵、图片、ZIP 和 XML，SHA256 a9e3297f5e2dc1854df6b2e3f3b55fe462e9fc560e3551517d7add80f91c75a8，已记录 published-reviewed.jsonl。原 CHM 未动，汇总时扣除旧复核项。
- 23:06 单实例 51460，先停原队列再更新。两份 queue_zh.py MD5 29a2150429f950e9cf7d70c168937a58，原脚本和 assemble_reviewed.py 备份后缀 .bak-2306，缓存快照 backup-2306/cache.sqlite.bak。最终组装阶段也按原文件和源段哈希读取 reviewed-*.json，数字与占位符校验保留。The Enchiridion 仅此版本输入合并排版单换行，51 章标题含 XXIX[2] 统一，已修订导言及部分正文夹杂英文。仍在初译，试打包 check-ench-* 不可发布。

- 23:28 The Enchiridion（中文版）.epub 主库已核验 SHA256 cf40a92dbd9a86bf39ea2a520931dda71f8f3a9cdffadb6b68ffd2759bf97d76，397/397，372 块，51 章，89 条内部链接（含 11 组脚注双向跳转）与原书一致。23:22 恢复单实例 26052，两份 queue_zh.py MD5 21eeeb106f48514ac88a135c7ed3b16c，旧脚本和 assemble_reviewed.py 后缀 .bak-2322，backup-2322/cache.sqlite.bak。复用已验证修订，enchlinks.py 仅修复这一本的脚注链接。其他书按需用 link_review.compare 检查，重排恢复书须对照实际输入。
- 交叉引用复查发现 Calculus 主库译本的部分段内链接转为普通文字，正文和对照图片完整。另存于 <WORKSPACE>\epub-conversion\lowvram-20261214\calculus-reference\Calculus-page-links-v2.epub（SHA256 9157e58d70b9b7adc1fd383ceba5a9893f5f236098eba88deae483489f8faa33），按段落归并重复引用，恢复74个段落与目标页的对应关系，原书损坏的 #41/#51 按同页号重定向，无断链。主库已有译本未覆盖。勿用不带 v2 的未完成中间包。

- 23:43 C4T1（中文版）.epub 已在主库学术\英语\入门发布。原 EPUB 逐行截断，题目会产生重复空格，已对照同名镜像 PDF 由 c4_reflow.py 重组为 c4t1-reference\C4T1-reflow.epub（recovered-inputs.json 已登记、旧映射在子目录备份），保留第一套和第二套开头两页，原书和镜像哈希未变。成品 SHA256 5f6fa799970bbbbe45e32b1bbf7acd13e68e10469e86159f14d426af38cc79f7。回读确认 400 个去重片段、410 个文本块、62 个填空和示例标记、29 个目录链接及29张原图一致。日志末次 translated 397 之后 3 项已走复核，已校验合并 292 处。队列实例 53432，OCR.STOP 保持。后续类似试题先查原页与图表，不套用 C4T1 的页码规则。

- 23:49 书库翻译连续三次连接 8118 失败后自动暂停，原因未定。已备份 low-server.log 和 low-engine.log 到 lowvram-20261214\ineq-reference 后通过 low.py start 恢复低显存 qwen4-sc117。23:50 实测模型权重 16.0 GiB RAM、3.9 GiB CUDA，Windows 单进程专用显存约 4.7 GiB；低内存等待 30 秒生效。未启用 OCR 或回退 Ollama。单实例 9652 已从 Inequalities 恢复。该书为关于贝尔不等式的论文，原书公式错行，使用 ineq_reflow_v3.py 生成的 ineq-reference\Inequalities-reflow-v3.epub（SHA256 60360fd58c053cb3f204516b06cbc02a7c2f9eba77de2b8526b98ed430de9ced）并登记 recovered-inputs.json。原版 11 页、31 个公式、1 个表、两处参考文献均有原图，72 个正文块共 83 个翻译片段，组装测试已通过，正式成品仍需另查。

- 23:56 更正上条。已核对另一个 MMD 渲染会话，用户批准其暂时停用 Basalt 和 Ollama，渲染完成后由该会话恢复。此前 23:50 提前重启服务，23:52:46 书库进程 9652 再次因服务不可用正常退出。渲染占用期间不抢先启动服务，待 8118 恢复并核验 qwen4-sc117、渲染已结束且无其他队列时再续跑。Inequalities 已切换 ineq-reference\Inequalities-reflow-v4.epub（SHA256 620ebaf6f7521e95a113380cc842fae5316842da712e07466cd96134b33ff5da），第 53 段 p 6= 依 PDF 第六页还原为 p ≠，勿回退 v3。映射备份 recovered-inputs.json.v3.bak。组装测试 72 块，45 张图逐一匹配 PDF，离线复核 52/83，check-v4.epub 仅供测试，不可发布。

- 2026-12-15 00:02:52 主库学术\数学\Inequalities（中文版）.epub 已通过 queue_zh.one 离线组装，复用 Qwen4 译文和人工校译 83/83，主库回读和验收副本 SHA256 均为 bc90359426594d68154c91257fb35f3f47409c059dfcff28e099825a22b63a72。72 个正文块、11 个目录目标、45 张图片（含原页、公式、结果表、文献），原书和镜像哈希未变。学术\论文资料\Historical Linguistics 镜像只有一张 ERIC 摘要卡，勿当作 525 页全书。The Pleasure of the Text 的原 EPUB 开头为书末，书名页在末尾。镜像 PDF 40 个跨页中第 25、26 个文本层完全相同，处理时注意扫描重复与原页顺序。

- 2026-12-16 02:34 本地 Qwen4 SC117 翻译 worker（PID 25300，resume_shared_1215.py，cwd <DRIVE>\EPUB转换工作区\zh_batch_20261214，12-15 01:09 起）仍在跑，不占 Codex 额度；progress.log DONE 24 本（近 24h 13 本），在译 Wide Sargasso Sea.epub 796/1211。用户指示：等 Codex 额度恢复后让他校对这批新译中文版 EPUB——待办单见 <WORKSPACE>\brain\briefs\20261216-codex额度恢复后待办-校对翻译.md（含 24 本清单与校对规范入口）。


## 2026-12-22 · 翻译前置自动术语表（termbase.py）

- 新增 <WORKSPACE>\epub-conversion\lowvram-20261214\termbase.py：开译前从原文抽专名/术语（大写词/二元组/缩写，最多 24 条）用本地 Qwen4 定译名，写 glossary-<sha256>.json（schema [term, variants, preferred]，允许空 variants 和多词术语）。
- 
umbered.py 每批把命中的术语注入 prompt（原文→指定译名）；queue_zh.py 的 sk(xs,names) 调 	ermbase.pairs_for；ookproof.py 放宽术语校验。worker 新 PID 15524（旧 5924 已优雅停），首本 Personalities+Discontent 自动建表 23 条（日志 glossary built）。
- 回退：*.bak-20261222-glossary（numbered.py/bookproof.py/queue_zh.py）。已 DONE 29 本旧译文不在新流程内，审核需单独补表与一致性修正。
