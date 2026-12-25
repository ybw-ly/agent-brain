# 任务：为电子桑迪三书状态制作独立可视化编辑器

## 背景与现状

电子桑迪是本地 RP 助手，当前监控由 `<WORKSPACE>\agentworkplace3\tools\snowluma-rp\books_monitor.py` 运行，面板使用 `http://127.0.0.1:5098`。

三书定义：
- 事件书＝跑团笔记。实时投影：`books/eventbook.json`；原始资料为 `<WORKSPACE>\NoteVault\希尔凡跑团\希尔凡案卷：三链并进.weave.json` 与 `<WORKSPACE>\agentworkplace3\weave\vault\星孩\sessions\` 下的场次 Markdown。
- 世界书＝规则书。规则约束：`books/worldbook.json`；COC PDF 文本索引：`books/rulebook_pages.json`，原始 PDF 为 `<DRIVE>\paotuan\COC7th规则书.pdf`。
- 人格书＝角色卡。权重与人格配置：`books/personality.json`；演化记录：`books/personality_evolution.json`；原始角色卡为 `<WORKSPACE>\Downloads\桑迪 华生.xlsx`。

人格演化参数现已在 `books/personality.json` 中：`shift_probability` 默认 0.02、`shift_min_abs` 默认 0.2、`shift_max_abs` 默认 0.5。程序在 `books_monitor.py` 中读取这些值。

## 要做的事

1. 在 `<WORKSPACE>\agentworkplace3\tools\snowluma-rp\books_editor\` 新建独立编辑器，使用 `127.0.0.1:5100`，不要占用 5098。
2. 提供中文可视化界面，至少包含：
   - 事件书：当前场景、时间、地点、已知事实、待办线索、事件与实际行动历史。
   - 人格书：五维人格权重、RP 阈值、2% 概率与偏移幅度、当前状态、演化历史及每次变化的事件依据。
   - 世界书：硬性规则、合法性检查、按关键词检索规则书页码与摘录。
   - 三份原始资料的来源路径和只读预览。
3. 对允许编辑的 JSON 提供表单或结构化编辑，不要只显示一个巨大文本框。保存前验证 JSON 和数值范围，使用临时文件原子替换，并保留带时间戳的备份。
4. 不得修改原始 `.weave.json`、场次 Markdown、COC PDF 或原始 Excel。它们只能作为只读来源。
5. 提供 `start.bat` 启动编辑器。优先复用 `uv run --with openpyxl python ...`；不要引入不必要的前端构建依赖。
6. 自检：JSON 合法、编辑器可启动、页面可访问、表单保存会更新对应 JSON 并留下备份、原始文件哈希不变。

## 边界

- 不要修改或重启 `books_monitor.py` 当前运行的服务。
- 不要修改 `<WORKSPACE>\agentworkplace3\tools\snowluma-rp\books_monitor.py` 或根目录现有面板。
- 不得调用任何 QQ/OneBot 发送接口，不得向群里发送测试内容。
- 不要读取或输出任何 API key、token、cookie。
- 不需要 git commit/push。
- 需要实际运行并验证，不要只交设计稿。

## 验收标准

- 编辑器可通过 `http://127.0.0.1:5100` 打开。
- 能查看并编辑三书允许修改的配置，保存有备份且原始资料不变。
- 启动方式明确，验证命令和结果写入任务文件末尾。

## 实施与验证记录（2026-12-08）

### 启动

```bat
cd /d <WORKSPACE>\agentworkplace3\tools\snowluma-rp\books_editor
start.bat
```

启动脚本使用 `uv run --with openpyxl python app.py`，默认打开 `http://127.0.0.1:5100`；无人值守验证时使用 `start.bat --no-browser`。编辑器仅监听 `127.0.0.1:5100`，并通过本地 HTTP 把用户主动触发的监控操作转发到 5098 后台。

实现文件为 `app.py`、`index.html`、`styles.css`、`app.js` 和 `start.bat`。三书及人格演化配置使用结构化表单；保存校验 JSON、字段类型和数值范围，检查文件版本冲突，写入同目录临时文件并 `os.replace` 原子替换。时间戳备份位于 `books_editor/backups/<配置名>/`。

### 验证命令

```bat
C:\py\python.exe -c "import ast,json,pathlib; p=pathlib.Path(r'<WORKSPACE>\agentworkplace3\tools\snowluma-rp\books_editor'); ast.parse((p/'app.py').read_text(encoding='utf-8')); [json.loads(x.read_text(encoding='utf-8')) for x in (p.parent/'books').glob('*.json')]; (p/'start.bat').read_bytes().decode('ascii'); print('AST, JSON, ASCII BAT OK')"
C:\nodejs\node.exe --check <WORKSPACE>\agentworkplace3\tools\snowluma-rp\books_editor\app.js
curl http://127.0.0.1:5100/api/books
curl "http://127.0.0.1:5100/api/rules?q=射击"
curl http://127.0.0.1:5100/api/sources
curl http://127.0.0.1:5100/api/source?id=weave
curl "http://127.0.0.1:5100/api/source?id=session&name=2026-12-02.md"
curl http://127.0.0.1:5100/api/source?id=excel
curl "http://127.0.0.1:5100/api/source?id=pdf&page=5"
```

另用内联 Python `urllib` 脚本对与表单相同的 `POST /api/book/<name>` 接口逐一执行保存、数值修改后恢复、非法值及过期版本测试；用系统 Chrome headless 渲染页面，并通过 Chrome DevTools Protocol 实际点击事件书保存按钮。原始文件使用 Python `hashlib.sha256` 对照开发前哈希。

### 验证结果

- Python AST、全部书籍 JSON、JavaScript 语法及 BAT 纯 ASCII 检查通过。
- `http://127.0.0.1:5100` 首页和 `/api/books` 均返回 HTTP 200；5098 原面板仍返回 HTTP 200。
- Chrome 实际渲染事件、人格、世界和原始资料四个页面，结构化字段与实时数据均出现，无初始化错误。
- 事件书、人格书、人格演化、世界书均完成真实保存；备份内容与各自保存前字节完全一致。
- 人格演化概率实测从 `0.02` 改为 `0.0201` 后读回成功，随后恢复为 `0.02`。
- 非法概率 `2` 返回 HTTP 400，过期文件版本返回 HTTP 409，两种情况下目标文件均未改变。
- Chrome 中实际点击事件书保存按钮成功，生成 `backups/eventbook/20261208-202614-904126-eventbook.json.bak`。
- 规则关键词“射击”返回 50 条页码与摘录结果；Weave、场次 Markdown、Excel、PDF 索引文本只读预览均成功。
- 原始 Weave JSON、原始 Excel、COC PDF 和 19 份场次 Markdown 共 22 个文件的 SHA-256 全部保持不变。
- 未修改或重启 `books_monitor.py`，未调用任何 QQ/OneBot 发送接口。

## 5098 界面整合记录（2026-12-08）

- 5100 新增默认“RP 与聊天”页面，每 2.5 秒只读载入 `latest.json`，展示事件、人格、世界规则、最终决策、候选评分、自动化状态和最近 50 条群消息。
- 原 5098 的立即刷新、复制候选、实际发送候选、自动化开关和取消自动发送均已整合到 5100；实际发送前有二次确认。5098 仅作为后台执行服务，不需要再打开其页面。
- 5100 的 `/api/choose`、`/api/cancel`、`/api/mode` 仅转发对应本地操作到 `127.0.0.1:5098`，没有新增 OneBot 接口。
- 实测浏览器自动化开关关闭并恢复原开启状态；无候选时测试选择转发，未发送群消息。真实候选发送和倒计时取消未做线上测试，以免干扰跑团群。
- 聊天筛选、事件书切换与原有表单均通过浏览器检查；5100、5098 和三书读取接口正常。
- 现有 5098 监控曾在 `books_monitor.py` 的 `update_eventbook` 中出现 `list index out of range`。该问题属于原有监控逻辑，本次界面整合未修改它。

## 后续自动发送与跑团状态修正（2026-12-08）

- 按用户要求，三书监控的自动发送等待从 180 秒改为 15 秒，实际修改 `books_monitor.py` 并重启 5098；离线计时实测 15.000 秒。
- 修复重启后 `session_active` 丢失：从状态文件恢复开团和自动化状态，并补处理事件书最后消息之后的积压消息。KP 的 `Link Start` 提供确定性开团信号，候选推理前即保存开团状态。
- 修复防抖期间最后一批消息为空导致的 `list index out of range`：新增 `pending_messages` 累积批次，不再只处理最后一次轮询的消息。
- 全角/半角圆括号内容统一视为游戏外讨论，从事件书与 RP 模型输入剥离；纯括号消息和 `.log on/off` 不触发剧情或人格演化。规则已同步写入 `books/worldbook.json`。
- 离线测试覆盖括号剥离、纯游戏外消息不调用模型、KP 与普通用户的开团权限、状态恢复和启动积压；未在测试中发送群消息。
- 实际恢复后，5100 显示 `sessionActive=True`，事件书场景为“8月5日 下午7点左右 / 城下街内 费金的住处”。候选生成期间收到新剧情会取消旧倒计时并重新判断，避免发送过时 RP。

## 专家 Agent、问询与笔记转录（2026-12-08）

- 5100 新增“05 专家 Agent”页，支持综合判断、剧情线索、规则核查、RP 决策四种问询。本地 `qwen3:14b` 根据三书、剥离括号后的近期群聊和规则书摘录回答；问询不自动发送群消息。
- 每次回答包含结论、建议、引用依据和六段执行轨迹，记录事件/人格/规则/聊天的实际使用情况及模型耗时。最近 20 次问询保存在 `books_editor/agent_history.jsonl`，可在页面重新打开。
- 事件书新增“笔记直接转录”：输入不超过 16000 字符的场记，本地模型生成场景、事实、线索和事件摘要的增量预览；确认后走原有版本校验、原子替换和时间戳备份。表单有未保存修改时禁止转录，避免覆盖用户输入。
- 真实模型问询成功，返回当前场景、六条依据和完整思考链，耗时约 130 秒；历史记录与浏览器渲染均验证。
- 真实模型把已有“弗丽德准备走人”正确判为无新增修改，未重复写入，游戏外括号备注未进入结果。
- 使用隔离的临时事件书验证转录数据的真实原子写入与时间戳备份，正在使用的正式事件书哈希保持不变。
- Python AST、JavaScript 语法、47 个 DOM 引用、三书/监控/专家历史接口均通过检查；保留已有局域网访问支持。


## 局域网访问更新（2026-12-08）

- `start.bat` 现在默认追加 `--lan`，编辑器监听 `0.0.0.0:5100`；直接运行 `app.py` 而不带 `--lan` 仍只监听 `127.0.0.1`。
- 手机与电脑连接同一家庭网络后访问 `http://<LAN_IP>:5100`。启动终端也会打印当前局域网地址。
- Host 和 Origin 仅允许本机地址或私有 IPv4，且必须使用 5100 端口；公网 IP 和域名 Host 返回 403。
- 当前没有登录验证，局域网设备可以查看及操作页面。仅限可信任的家庭 Wi-Fi，不要配置公网端口映射。

验证命令：

```bat
curl --noproxy "*" http://127.0.0.1:5100/
curl --noproxy "*" http://<LAN_IP>:5100/api/books
curl --noproxy "*" -H "Host: <IP>:5100" http://127.0.0.1:5100/
```

结果：本机与局域网地址均返回 HTTP 200，局域网 API 正常返回四书数据，公网 Host 返回 403；内置浏览器通过 `http://<LAN_IP>:5100` 完整初始化 RP 监控页面。监听状态为 `0.0.0.0:5100`，5098 仍由原进程监听。尚未使用实体手机验证；若手机无法打开，需检查是否连接同一 Wi-Fi 以及 Windows 防火墙是否允许 Python 的专用网络入站连接。
