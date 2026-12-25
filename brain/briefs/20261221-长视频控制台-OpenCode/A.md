# MiniMax H3 长视频控制台 · OpenCode 独立开发任务 A

用户要求优先迭代本机工具，已点名交给 OpenCode。你是本阶段唯一开发者。请先说明改动，再在指定隔离副本实际编辑和跑测试，完毕写回执。执行本阶段即可。中文回复。

- 先读 <WORKSPACE>\brain\AGENTS.md。定型方案 <WORKSPACE>\agentworkplace3\deliverables\MiniMax-H3-长视频控制台-定型方案-20261221.md，协议 v3.7 已按 SHA 3dd154b775fd 冻结到 <WORKSPACE>\brain\surveys\20261221-video-console-rc1\frozen.json。按本任务单中属于你的子集验收。
- 工作目录 <WORKSPACE>\brain\surveys\20261221-video-console-rc1\work\video-console 是隔离副本，唯一可写范围为此目录及 <WORKSPACE>\brain\surveys\20261221-video-console-rc1\temp\A。同级 video-draw/draw.py 只读。只读与当前任务相关规则、文档、证据、代码。改前保留副本到工作目录 _bak_A 中带 .bak 后缀，改后用 C:\py\python.exe -B -I -X utf8 自检。用已有 Python 标准库、FFmpeg。禁止改现役项目、旧数据、外联或下载、读密钥、发其他代理、注册调度、重启、调用真实服务或使用 GPU、不 git。不删除旧文件。
- 测试仅用隔离路径。务必把 draw.COMFY_INPUT/COMFY_OUTPUT 和 engine.RUNS_DIR 改为测试临时目录，draw._http 用假接口。selftest.py 会写真实 ComfyUI input，禁止直接运行。用导入后重定向 draw 上述路径和网络再调用 selftest.main()。assets 旁已备好虚构原创参考样片。任何测试不要碰生产端。勿读其他项目。
- 无需自己检索，官方接口和方案已由委托方查过。ComfyUI POST /prompt 返回 prompt_id，GET /history/{prompt_id} 不一定立刻有值。ffmpeg xfade 要同帧率同分辨率同像素格式同时基。用同目录临时文件 os.replace 提交 JSON，独占锁防并发。保留旧 API、命令行及图构造调用。
- 完成写工作目录 result-A.json，UTF-8，含 author、phase、changed、checks（逐条含 id、实际结果和测试证据）、failed、unverified、next、结束时间（含时区）。禁止编造测试通过。测试代码放工作目录 test_*.py。大小适中、留可复用的测试。只报告简短结果和局限，不要全文复述代码。

## A 先修镜头运行与断点。只改 engine.py、server.py 的后端、必要新模块及 A 测试。B 将负责分镜、前端、暂停交互。C 将负责媒体归一、精确拼接与完整验片。

基线实测 <WORKSPACE>\brain\surveys\20261221-video-console-rc1\evidence\before-034940\baseline.json。旧版尺寸改了仍复用所有镜头，改第一镜后错误桥接旧结尾，第二镜预演 t2va 实际 fl2va，拼接失败显示 done。以下均须实际实现和离线测试。

1. A1 复现对照。构造统一的有效工序预演，CLI dry-run 和 HTTP _preview 与运行一致，首镜不可接旧末帧。首帧明确、参考、切镜按是否真实消费前驱区分。preview 不读假路径。修正服务、state 和 CLI 的成功条件，缺镜、失败或拼接异常不能留下本次 final.path 或 done。只试指定镜未齐用 partial。同步写状态并可见错误。
2. A2 按有效解析结果、实际默认值、模型/工作流版本、素材文件内容、桥接前驱选卡内容与身份计算镜头摘要，显式种子纳入，自动种子沿用已有有效卡。旧状态无摘要保留文件不盲用。卡片输出校验指纹和媒体，选卡变更复用同镜有效卡，严格按 selected，失败不偷换。下游仅依赖真实桥接，切镜截断。--only 不能混拼过期镜头。不要让旧素材/上次产物被新运行覆盖。可使用唯一本次子目录存卡片及成片；兼容首次输出 long_final.mp4。
3. A3 失败立即停，原子写状态及快照。旧状态损坏显式报错并保留。活动项目单写，重复提交 409 或返回原任务，不排两次。提交前记尝试，收到 prompt_id 逐卡立即写入，超时或提交不明必须阻止盲重发，续跑有 ID 优先查 history 或明确阻断给处置。主要保证不重复发出在途卡。不要调用全局 interrupt/free/remove。为 B 留 run_project 可选暂停回调边界与 only 首镜试跑接口。在 API 回执保留明确状态与运行标识。
4. A4 提交前统一拒绝非法结构、空值、非有限或超范围数值、重复 id、选卡越界、无效参考、危险文件名/越界输出；/file 限真实 runs 子目录。失败返回受控 JSON，避免异常退出，保留健康身份。测试旧 9 项及定向 A1-A4 并说明未覆盖项。

以可执行修复和证据为优先。不要改 UI、核心 H3 工作流或替换 concat_videos 编码算法。后两阶段会继续本副本。