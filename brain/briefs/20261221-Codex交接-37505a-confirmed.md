# 跑团全场景版交接 · 37505a

**以本 confirmed 版为准。旧 PowerShell 交接写入与只读校验请求仍在途，仅涉及交接文件 20261221-Codex交接-37505a.md 或其防重名副本。无须等旧请求，勿据此重复接手。**

北京时间 2026-12-21 02:26。原会话 01a292de-3c91-7d50-bda5-f34efc37505a。按授权交接，已停新批次、发布及人工写入。未终止已提交的生成请求，未开新对话或调度。交接文件写毕关闭句柄，释放本会话前台写入权。

## 授权与路径

用户“继续为每一个模组绘制跑团素材”。依各自画风覆盖地点、子房间空镜和情节变化、透明人物和物件、地图、手卡、中文故事补充和主持规则，单击投屏防剧透。实读中央 v3.7，SHA-256 前 12 位 3dd154b775fd，09 起适用，07、08 沿用冻结判据。仅续原授权，不外发、不另付费。原截止 2026-12-21 09:52:52 UTC，交接约余 15 小时 26 分钟，未另核额度。本轮已暂停。

- 先按 <WORKSPACE>\brain\AGENTS.md 查本机规则与书库项目。前次交接 <WORKSPACE>\brain\briefs\20261220-TRPG成品落盘路径修正与Codex交班.md。主库 <DRIVE>\02-Books\电子书\桌游 和镜像 <DRIVE>\02-Books\EPUB书库\桌游 只读，G 此前未挂载。
- 成品只放 <DRIVE>\03-Assets\TRPG-1214\全场景版\开团目录.html 所在目录。<WORKSPACE>\agentworkplace1\TRPG-全场景制作\全场景版 是目录联接，勿替换。保留分层版和 01—06。
- 下文 R = <WORKSPACE>\agentworkplace1\TRPG-全场景制作\work\full\revive。试装和候选在 R\stage\试装、R\stage\成品。自 <WORKSPACE>\agentworkplace1\TRPG-全场景制作 用 C:\py\python.exe -X utf8 运行 R 下脚本，共用 modulekit.py、qakit.py、review.py、intake.py、indexlive.py。先 --qa 后 --ready，复验 ZIP 与解压内容、离线投屏、桌面窄屏后才 --push，再 indexlive.py --push 更新入口并保留备份，13 起先补目录附加链接和待办名。

## 已交付与最近完成

本会话 07 死寂行星 481 图卡（477 个独立文件，4 处复用）/新增 116，08 绞肉机 174/133，09 排水渠 298/223，10 神怒 215/159，11 孤儿 343/255。合计 1511 图卡、新增 886。各 ZIP 文件数依次 579、187、317、240、366，已做哈希、离线、窄屏、Hub 和目录 11 套 123 个独立链接验证。08 喷火器、09 随身枪、10 长矛已用闭合箱包或收纳套替代，无需重派。
最近完成 13 号 319 张试装的三屏隔离复测，牛仔、猎狐帮、公屏的笔记、手卡与地图互不泄密。12—15 均未正式发布。

## 在途、锁和去重

原图 <WORKSPACE>\CodexData\dotcodex\generated_images\01a292de-3c91-7d50-bda5-f34efc37505a\。北京时间 02:18 文件名快照，12/13/14/15 分别有 800/214/76/8 条核验记录，另有 13/7/9/3 项有提示待核，非成品数。旧会话已提交的 imagegen 及登记单元可能继续在 E 盘落图、提示、路径及核验记录，结束后存续未知。未持有常驻发布锁，没有在途发布或需要接手的命令行长任务。不要杀后台，不要把旧会话的 g3 单元号当作可跨窗口恢复的 PID。先观察文件时间和核验数变化，再接管写入。队列快照只表示当时缺核验的提交项，不能直接批量补派。
- R\design\37505a-队列与样式.json 登记了 96 批，按单元和批次列键名、提示风格及拼接方法。R\design\37505a-队列快照.json 含 35 个此前待核单元，各数组首数为缺核验数量，后接已有提示的键。R\design\37505a-待派变体12.json、37505a-待派变体14.json 需先扣除已派、已核验和替代键。R\design\areaNNN.json 记地点或前景，requestsNNN*.json 为部分编辑请求。83 前 4 项及 89 余 7 项按键去重。1107 含两路。
- 查 R\verified\<key>.json 的 SHA、<WORKSPACE>\agentworkplace1\TRPG-全场景制作\work\full\<key>.src、R\prompts\<key>.json，再与原 PNG 对照，已有源路径则用 intake.py 核验。只有确认已停且无产物才补缺。勿按生成目录总数或试装旧图推算通过数。R\reviews\steps-01 至 71 已目检，steps-72.png 已落盘，交接时未读。接手第一步核对在途增量，再从第 72 张接着审。

## 续作次序

1. 蟑螂屋。<WORKSPACE>\agentworkplace1\TRPG-全场景制作\work\full\revive\motel12.py，配套 charts12.py、m12.js、qamotel.py、print12.py。135 编号节点、10 连接处、25 地图。目标 272 空镜、270 变化（235 光照和 35 特殊）、605 前景，共 1147 幅加 135 卡。395 张试装已过。核 b.swap 和剩余参考变体，按最新键补齐，最后复验 print12.py --ready。
2. 西部狂想曲。<WORKSPACE>\agentworkplace1\TRPG-全场景制作\work\full\revive\west13.py，配套 qawest.py、cards13.py、split13.js、westplans.py、charts13.py、design\d13*.txt。20 图、174 地点、独立三屏、时间/追逐/存档。132 手卡加 2 定制地图共 134 张，34 页 A4 已试。目标 434 原图加 134 卡。核对 design\swap13.json 与主脚本，替代到齐前试装旧 PNG 可能触发未列明断言，先保留。design\changes13.json 中 wind 的参考取 hollow，位置仍 find。design\poses13.json 待核 orange 和 pool、poolside、stilllab、bottles、fork 的照片。
3. 千年一候。R\design\area200—203 共 88 空镜、206—209 共 98 前景，已保存设计不等于已提交，尤其 207—209 要核队列。核 season14.json、changes14.json、poses14.json 及剩余参考图。待补会展、市集、学生单人和窗影、手卡、地图、主持及规则。
4. 快乐王子 2026。<WORKSPACE>\agentworkplace1\TRPG-全场景制作\work\full\revive\dicebook.py，原书 42 页，印刷页为文件页减 1。area230—232 已排 80 空镜至 4.4 桥下藏身处，下一项 233 从 4.5 剑桥、PDF 第 25 页起。沿用 1891 维多利亚伦敦群青与金色，未做前景和整包。
5. 依据 <DRIVE>\03-Assets\TRPG-1214\续做清单03.md、R\source\sources.json、dice.json、NN\text.txt、cross\files.json 续做 16 春夜如喜雨、17 海虾之馆、18 失灵 2.0.0、19 山间列车、20 斩仙槐、21 兔子洞、22 直到我们灰飞烟灭。骰子书 13 文件合并为 10 故事，失灵四本取 2.0.0，04 重版及 06 中英文不重做。继续核对余书。
