---
name: epub-translate-batch
description: 用「译书」(epub-translator) 批量翻译电子书到中文并归档时使用。当用户说"翻译这批书""把这几本翻译出来""批量翻译""译书""epub 翻译""翻译完归档""用非推理模型翻译"，或话题涉及 <WORKSPACE>\agentworkplace2\epub-translator、译本目录、scan_quality、import_batch、run_batch、美酒节之外的书籍批处理，或需要译书用的 DeepSeek API key（key 内嵌在本技能 scripts\deepseek_key.py，不要去别处找）时，务必先读本技能。它规定了固定的五步流程和现成脚本，能避免重复造轮子——历史上已两次因跳过它而自写重叠脚本、跳过质量扫描。
---

# 译书（epub-translator）批量翻译标准流程

用户有一套成熟的本地翻译工作台（FastAPI + 原生 JS，端口 8765），配套脚本都在
`<WORKSPACE>\agentworkplace2\epub-translator\tools\`。本技能把「导入 → 质量扫描 → 分波翻译 →
构建 → 归档」固化成固定流程。

## 第 0 步：先查现成工具，不要自己写脚本

**这是本技能存在的主要理由。** 已经有两次教训：

- 2026-09-15 自写 `translate_batch.py`，而 `run_batch.py` 早就在，功能重叠，事后删除
- 2026-09-20 又自写了一个 epub 块数统计脚本，结果**统计严重错误**——某本被报成 45 块，
  实际是 5389 块（自写的解析器认不出 calibre 生成的 `<div>` 结构）

所以动手前先：

```bash
ls "<WORKSPACE>/agentworkplace2/epub-translator/tools/"
```

规则：

- **不要自己写 epub 解析/数块/质量检查脚本**——`import_batch.py` 和 `scan_quality.py`
  用的是译书自己的抽取器，那才是权威口径（也是真正驱动翻译的那套）
- **不要用 `curl` 测服务**。环境里设了 `HTTP_PROXY` 指向 clash 7897，curl 会把
  `127.0.0.1` 也走代理导致失败；而且 Bash 工具的沙箱默认不通 localhost
- 所有脚本内部都已设 `requests` 的 `trust_env=False`，直接跑就行
- **不要去找 API key**。两条 key 都内嵌在本技能 `scripts/` 里——`deepseek_key.py`（在主用）
  和 `deepseek_key_alt.py`（备用），见第 4 步。**别去翻 Cherry Studio 的 `cherrystudio.sqlite`**
  ——那里被安全策略挡着读不了，2026-09-20 已经为此白费过一轮功夫

## 五步流程

### 1. 起服务（如果没在跑）

```bash
netstat -ano | grep ":8765" | grep -i listening    # 先查
```

没在跑就启动（**不要用 start.bat，它会弹浏览器**）：

```bash
powershell -NoProfile -Command "Start-Process 'C:\py\pythonw.exe' -ArgumentList '-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8765' -WorkingDirectory '<WORKSPACE>\agentworkplace2\epub-translator' -RedirectStandardOutput '<WORKSPACE>\agentworkplace2\epub-translator\server.log' -RedirectStandardError '<WORKSPACE>\agentworkplace2\epub-translator\server.err.log' -WindowStyle Hidden"
```

这个 Python 环境启动慢（首次 import 30–90s），要等够。`server.err.log` 里出现
`Application startup complete` 就是好了。

### 2. 导入 + 块数统计

```bash
C:/py/python.exe tools/import_batch.py <目录或文件> ... --epub-only --manifest tools/translate_manifest.json
```

导入**免费**，随便跑。它支持目录（递归）、单个文件、`--epub-only`、写 manifest。
输出里带每本块数、总成本预估、耗时预估——**拿这个数字去和用户确认再往下走**。

### 3. 质量扫描（花钱之前必做）

```bash
C:/py/python.exe tools/scan_quality.py <pid...>
```

判据：控制字符、U+FFFD 数、块均长过大、超长块、符号占比、连续符号串。
输出 `✓ OK` / `⚠ 复核` / `✗ 跳过`。

**这一步跳过过两次，其中一次（翻阿卡姆那批）是运气好没出事。** 批量翻译前不扫描，
等于花钱买垃圾。

扫描告警要**看实际上下文再判**，阈值给得比较保守：

- **U+FFFD 不一定是损坏**。实测两种良性命中：① 词内换行（`for␣ward`、`zom␣bies`）
  ② **破折号变成 �**（`writer � still under thirty � ventures` 实为 em dash）。
  两种都只是标点，不影响可读性。真损坏长这样：整段乱码、控制字符成片
- **`>5000 字符的块`** 是真的要留意——翻译时会被拆分或截断，构建后要验

### 4. 分波翻译

```bash
C:/py/python.exe tools/run_batch.py <pid...> --wave 4 --bs 16
```

波内并行、跑完一波再起下一波，避免 57×8 的并发打爆限流。**耗时按 ~20 块/秒估**。
任务很长（十几万块 ≈ 3 小时），用后台跑，日志重定向到文件。

翻译前确认 `data/settings.json`：

```json
{"provider":"deepseek","model":"deepseek-v4-flash","reasoning_effort":"none",
 "concurrency":8,"batch_size":16}
```

- `reasoning_effort: "none"` **必须保留**。deepseek-v4-flash 是推理模型，不关思考链
  时思考 token 占输出 92%（计费但不进译文），关掉后速度 ×9、成本 ↓85%
- `api_key` **不用去找**，key 内嵌在本技能自带的 `scripts/deepseek_key.py`（就是用户
  那条「非推理翻译用」的 key，尾号 `ea8122`）。三种用法：

  ```bash
  C:/py/python.exe scripts/deepseek_key.py --show    # 看指纹（不泄露 key），核对是不是这条
  C:/py/python.exe scripts/deepseek_key.py --check   # 打 /v1/models 验活，key 是否过期
  C:/py/python.exe scripts/deepseek_key.py --apply   # settings.json 丢了 key 时写回（先备份）
  ```

  不带参数直接跑会打印 key 本身（`--apply` 之外的脚本/命令要用时可以取）。
  `--apply` 会校正 `provider`/`api_base`/`model`/`reasoning_effort`/`api_key`
  五项，其余字段原样保留，并留 `.bak-deepseek_key` 备份；**改完要重启译书服务**。
  ⚠️ 换 key 时改脚本里 `API_KEY` 那一行即可，但**两处 skill 副本要同步**
  （Cherry 受管目录 + `<WORKSPACE>\agentworkplace2\skills\`）。

- **还有一条备用 key**（尾 `153246`，2026-08-17 那条，早被换下但一直没失效）在
  `scripts/deepseek_key_alt.py`，接口与主脚本一致，另多一个 `--status`：

  ```bash
  C:/py/python.exe scripts/deepseek_key_alt.py --status   # 译书现在在用哪条（ea8122 / 153246）
  C:/py/python.exe scripts/deepseek_key_alt.py --check    # 备用 key 还活着吗
  C:/py/python.exe scripts/deepseek_key_alt.py --apply    # 主 key 挂了/欠费时切过去
  ```

  主 key 恢复后跑 `deepseek_key.py --apply` 切回来。**两条 key 的备份文件名不同**
  （`.bak-deepseek_key` vs `.bak-deepseek_key-alt`），不会互相覆盖。
  换 key 后都要重启译书服务才生效。

### 5. 构建（翻译**不会**自动构建）

翻译跑完只是块状态变成 done，**必须显式调 build**，否则没有产出：

```bash
C:/py/python.exe -c "import requests;s=requests.Session();s.trust_env=False;s.post('http://127.0.0.1:8765/api/projects/<pid>/build',timeout=900)"
```

批量就循环调（用 python 不要用 curl，见第 0 步）。构建失败看 `tools/diag_build.py`
（已知两类坑：Windows 非法文件名、spine href 的 `%20` 编码误判——都已在
`app/routers/build.py` 修过，有 `.bak-20260915` 备份）。

#### ⚠️ 跑完总会剩几百个「未完成块」——那是图片，不是漏译

每批跑完，57 本里约 44 本会各剩 1~156 块，状态 `pending`、失败计数 0。**这些全是
图片块**（`kind='img'`、`text` 为空），在等 OCR 识图。**不要试图补跑**——重启
`translate/start` 一块都不会动（实测过）。

确认方法（查任一项目的 `projects/<pid>/state.db`）：

```sql
select kind, count(*) from blocks where status!='done' group by kind
```

结果是 `{'img': N}` 就直接去构建，不用管。图多的书剩得多（Piranesi 156、
Fire and Blood 109），纯文本小说剩 1~3 块。

### 6. 归档前：先查有没有「下错书」

「下载成功」不等于「下对了书」——这次就撞到一本：文件叫 `Piranesi.epub`，
OPF 标题却是 *Piranesi's Candelabra and the Presence of the Past*（牛津社的艺术史
专著），跟 Susanna Clarke 的小说毫无关系。**翻完才发现就白花了钱。**

归档前比对每个项目的 `state.db` 里 `meta.title` 与源文件名：把两边都小写、
**去掉撇号**（`Assassin's` 要能匹配 `Assassins`，否则满屏误报）、剔掉停用词后
算词重合度，低于 0.6 的人工看一眼。

### 7. 归档

```bash
# 多批任务就多给几份清单（不带 --manifest 时用 translate_manifest.json）
C:/py/python.exe tools/collect_from_manifest.py --dry --manifest tools/translate_manifest_b.json
C:/py/python.exe tools/collect_from_manifest.py       --manifest tools/translate_manifest_b.json
```

⚠️ **构建是独立动作，没翻译的项目也能构建出「空书」**。所以归档前脚本会回查
`state.db`，已译块数不足一半就跳过并报「未翻译」——否则会把整本原文或空文件
当成译文归档进书库。**遇到"只挑了部分书翻译"的批次时，这道闸是必需的。**

按 manifest 把产出复制到**源文件所在目录的 `译本\` 子目录**。

⚠️ **用源文件名命名，不要用构建产物自带的 OPF 标题**——OPF 标题经常是脏的：
`Book 13 - Small Gods`、`Blade Itself`（丢了 The）、`The riddle-master of Hed_ fantasy`、
`Hobb, Robin - The Farseer 02 - Royal Assassin`、`Fool's Errand (ttm-1)`。脚本里的
`clean_name()` 会取源文件名并剥掉 z-library/1lib/libgen 那些下载站括号后缀。

（`collect_outputs.py` 是写死两个系列的旧版，新批次用 `collect_from_manifest.py`。）

### 8. 校验成品

逐本开 zip 检查：`testzip()` 无损坏、`mimetype` 是 `application/epub+zip`、
正文中文占比。**中文/英文字符比的正常值是 ~28%**（英文一个词约 6 字符、
中文一个词约 1.7 字），别拿 50% 去估——否则会误以为丢了大半内容而白忙一场。

## 成本

**一律按 ¥0.0047/块估算**（小说实测区间 ¥0.0033–0.0047，取保守值）。

- 只按块数线性外推会偏低约 30%——实测 token 用量比理论值高（约 610 入 / 375 出每块）
- 例：21.5 万块 ≈ **¥1000**，50 万块以上要先跟用户确认预算

## 判断哪些书该翻、哪些不该翻

拿到书目后先过一遍，别闷头全翻：

- **已经有中文版的书跳掉**——库里若同时存在英文原本和中文译本，再机翻一遍是重复劳动
- **残本/样章要排掉**。Z-Library 上有些 epub 是试读版。判据：把 epub 解包、剥掉标签
  统计字符总数，长篇应在一百万字量级，只有几万字的必是残本
- **正文是全的、但译书只认出极少数块** ＝ 抽取器读不了这本书的结构（不是书坏了）。
  这种翻出来会大面积漏译，比不翻更糟。要单独处理
- **非 epub（mobi/pdf）另算**。PDF 最脏，建议单开一批；mobi 见下

#### PDF：先验文本层质量，别只看"有没有字符"

**只看「每页字符数 > 400 就算有文本层」会误判**——劣质 OCR 层的字符数很足，
但**空格被吃掉、单词粘连**（`THESACREDWOOD`、`TheSacredWood`、
`OSMANIAUNIVERSITYLIBRARY`）。正确判据是**平均词长**：正常英文散文 4.5~6.0。

```python
words = re.findall(r"[A-Za-z]+", text)
avg = sum(len(w) for w in words) / len(words)      # > 7.5 基本是粘连
# 抽中段页（不是卷首扉页！），每页词数应 ~300-400
```

#### PDF：块数暴涨＝分块失败，别开跑

导入后若某本块数明显离谱（190 页出 17,000 块、405 页出 39,000 块），
**均长会掉到 10~20 字符**（正常 200~400）。**翻下去会毁掉上下文且白花钱**
（实测两本占了整批 79% 的块）。

`scan_quality.py` 已加「块均长 < 80 → 复核」判据，能自动拦下这种。若仍然出现，
说明是 PDF 导入器的问题——**2026-09-20 已修过一轮**（`app/importers/pdf_importer.py`，
备份 `.bak-20260920`），根因有三个，都已解决：

1. **span 拼接丢空格**：有些 PDF 一个词一个 span，**词间空格不在任何 span 的文本里**，
   只体现在 x 间隙上。原 `"".join(spans)` 把整行粘成一坨。→ `_line_text()` 按间隙补空格。
2. **同一视觉行的多个框被当成多行**：合并规则 `abs(x0-cur_x0) > 24 → 新段` 本意是认
   缩进，但一个短语一个框时同行相邻框 x0 天然差很远 → 每框一段。→ 先聚「视觉行」。
3. **⚠️ 行底取值错误（最隐蔽的一个）**：这些 PDF 在内容流里**按 y 递减**排列同一行的
   各框，所以拿「上一个框的 y1」当行底会把行距夸大（本该 3pt 算成 5pt），
   越过 `0.8×字号` 阈值 → **每个视觉行都成一个段落**（《圣林》段落均长只有 46 字符）。
   → 改成按**竖直重叠**聚行，并维护整行的 `top`/`bottom` 取所有框的极值。

修完《圣林》17,512 → 1,755 块、《实用批评》39,018 → 3,887 块（成本 ¥266 → ¥20），
译文从「句子被切断」变成通顺散文。**对照组（地海巫师/批评的解剖/小说理论/七国骑士/
文学理论导论）零退化**——改动只在「同一视觉行有多个框」时才生效，普通 PDF 走不到。

**另一条经验**：用行距中位数标定段间距时，**必须用「行」间距，不能用「框」间距**——
同一行内那些 0.4~1pt 的微小间隙会把中位数拉到毫无意义（实测算出 1.34pt，阈值反而降了）。

#### mobi：旧 mobi7 会被拒收

译书只收 KF8/azw3，旧 mobi7 导入时报 `HTTP 400 该书为旧 mobi7 格式`。
本机**装有 Calibre**（`C:\Program Files\Calibre2\ebook-convert.exe`，
FACT 里那句"未确认有 calibre"是错的）：

```bash
"C:/Program Files/Calibre2/ebook-convert.exe" "书.mobi" "书.epub"
```

转换后把原 `.mobi` 改名 `.mobi7-bak` 让位，避免书库里两本重复。

## 其他已知坑

- **内嵌公式图的书（数学教材常见）现在能翻了**（2026-09-27 起）。元素内含 `<img>` 时，
  抽取器把它整段做成**一个 `kind='mixed'` 块**、图在原位写成 `{{IMG}}` 占位符；回嵌时按
  占位符切分译文、把**原 img 元素插回原位**（图字节不变）。所以「公式图继承」是成立的，
  别再把这类书判成「不可翻」。
  ⚠️ 若模型少写/多写占位符，**该块会保留英文原文并告警**，建构建报告里看
  `mixed_skipped`（summary 里显示为「占位块保留原文 N」）——出现这个数就去查那几块，
  通常是公式特别密集的段落。**只有 img 走占位符**，ruby/object/audio 等仍按文本节点分段
- **失败块不会自动重试**（生产者只捞 `status='pending'`）。切 key 或中断产生的失败块
  要手动重置
- **改 `settings.json` 后要重启服务**才生效
- 服务是 `pythonw -m uvicorn app.main:app`；停服务用 `tools/../stop.bat` 或
  `taskkill` 那个监听 8765 的 PID。**别误杀**别的 python 进程
- 译书的设置里 `library_dirs` 指向 G/F 两个书库，归档到书库内会被书库扫描看到，属预期
- 干跑优先：`import_batch.py` 免费、`collect_from_manifest.py --dry` 免费、
  `scan_quality.py` 免费——**只有 run_batch 花钱**，把钱花在确认过的东西上


## 缓存策略（2026-10-14 起，重要）

**`source/`（解包副本）与 `book.*`（源书副本）只属于"翻译进行中"，不再是长期数据。**

- **合成成功后自动清理**：`POST /api/projects/{pid}/build` 成功后会顺手清掉该项目的
  `source/` 与源书副本（设置项 `cleanup_after_build` / `cleanup_drop_book`，
  见 `app/cleanup.py`）。保留的是：`state.db`（译文，重合成/重排不用再花钱）、
  `output/*.epub`（成品）、`cover.jpg`。
- **所以：`projects/<pid>/source/` 不存在是正常现象**，别把它当成损坏或导入失败。
  需要时会自动重建：
  - epub/azw3：从 `book.epub` 重新解压（`cleanup.ensure_source(pid)`，合成与识别前会自动调用）
  - pdf：目录按需建；页图 `pages/pNNN.png` 由 OCR 通路惰性渲染（`vision.runner._ensure_image_bytes`），
    嵌入图 `images/*` 由 `cleanup.ensure_embedded_images(pid)` 按页重提
- **源书副本的删除规则**：只有「已有成品」或「原件还在书库（`library_dirs` 里按 `src_name` 找得到）」
  才删；两者都不满足时**保留**（它是唯一输入）。一次性大扫除会把这些项目列出来。
- **手工清理入口**：
  - `GET  /api/cleanup/report` 看能省多少（只读）
  - `POST /api/cleanup/all {"dry_run": false, "drop_book": true}` 全量清
  - `POST /api/projects/{pid}/cleanup?drop_book=true&drop_state=false` 清单个
  - 跑脚本时：`python -c "import sys;sys.path.insert(0,'.');from app import cleanup;print(cleanup.clean_all(dry_run=False))"`
- **注意**：清过源书副本的项目**无法重新合成**（build 会返回 409 并说明）；
  想重做要重新导入。译文（`state.db`）在的话，重译不会重花 API 钱。
- 前端 block 列表的缩略图走 `GET /api/projects/{pid}/image?path=…&page=…`（会按需重建），
  不要再引用 `/static/projects/<pid>/source/…`。
