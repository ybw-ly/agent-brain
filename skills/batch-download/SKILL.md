---
name: batch-download
description: 当用户提供一批网址/链接并要求下载时自动唤起，例如"下载这些链接"、"批量下载"、"download these"、"把链接里的文件都下载下来"、"下载下面这些"。从用户消息中提取所有 http/https 网址，逐个打开网页找出其中的下载链接，然后批量下载到本地目录。也支持直接下载用户给出的文件地址，以及从 .docx 文档中读取链接下载。
---

# 批量下载（网址 → 批量下载文件）

用户提供网址列表并表达下载意图时使用本技能。

## 触发条件

用户消息**同时**满足：
1. 包含一个或多个 `http://` 或 `https://` 开头的网址；
2. 表达了下载意图，如："下载"、"下载这些"、"批量下载"、"下载下面这些"、
   "download"、"download these links"、"把文件下载下来"、"保存这些文件"。

## 执行步骤

1. **提取网址**：用正则 `https?://[^\s，,<>"']+` 从用户消息中提取全部网址，
   去重后作为下载目标。去掉网址末尾多余的标点。

2. **确定下载目录**：
   - 默认 `<WORKSPACE>\agentworkplace2\tools\批量下载`；
   - 用户明确指定了位置时用用户指定的目录。

3. **运行下载器**：调用本 skill 的辅助脚本（推荐）：
   ```bash
   C:/py/python.exe "<skill目录>/scripts/batch_download.py" <url1> <url2> ... [--out 目录]
   ```
   或直接调用主脚本：
   ```bash
   C:/py/python.exe "<WORKSPACE>/agentworkplace2/tools/word_link_downloader.py" --urls "<网址 空格或逗号分隔>" [--out 目录]
   ```
   常用可选参数：
   - `--ext-only`：只按文件扩展名（.zip/.pdf/.exe…）匹配下载链接，更精准；
   - `--page-workers N`：并行抓取网页数（默认 4）；
   - `--down-workers N`：并行下载数（默认 3）；
   - `--max-pages N`：最多处理的网页数（默认不限）。

4. **汇总并报告**：下载结束后向用户汇报：
   - 成功/失败的文件数量与文件名；
   - 保存位置；
   - 失败的链接及原因。

## 特殊情况

- **用户给出的是 .docx 文件路径**：用 `--docx "<路径>"` 替代 `--urls`，
  脚本会读取文档里的全部网页链接再批量下载。
- **网址本身就是下载文件**（如 `.../a.zip`）：脚本会直接下载，无需抓页面。
- **用户只给了一个网址**：同样按下载处理。
- **站点有反爬或需要登录（如 1lib 的 DiamWall）**：普通下载会失败
  （HTTP 513），改用浏览器模式：
  ```bash
  C:/py/python.exe "<WORKSPACE>/agentworkplace2/tools/word_link_downloader.py" \
    --browser --urls "<网址>" --out "目录"
  ```
  浏览器模式会用真实 Chrome 打开页面，首次需用户在浏览器窗口登录一次；
  登录状态自动保存在 `<HOME>\.wld_browser_state.json`，以后免登录。

### 1lib（z-library 系）下载经验（2026-08-12 实战踩坑）

1. **搜索必须用 `?q=` 查询参数格式**：`https://zh.1lib.sk/s/?q=<url编码后的书名>`；
   路径式 `/s/书名` 会返回空结果（页面只有隐藏的示例卡片 + notFound）。
2. **书页链接是短时 token，会过期**：搜索结果里的 `/book/<hash>/xxx.html`
   几分钟内失效（过期后打开报 `net::ERR_ABORTED`）。
   **绝不能"先收集 URL 列表、再逐个下载"**——必须「搜索 → 立即打开 → 立即下载」
   在同一浏览器会话内完成。
3. **搜索结果卡片 `z-bookcard` 自带元数据**：`href`（书页）、`download`（/dl/ 直链）、
   `language`、`extension`、`filesize`、`rating` 属性，可直接 JS 提取筛选；
   选版优先 **英文 + epub**（语言含 eng/英语，扩展名 epub > mobi/azw3 > pdf）。
4. **免费账户每日有下载额度**：额度用完后下载触发失败（dlfail），
   需分多天跑完；用带断点续传的专用脚本（见下）。
5. **全套系列书（批量书名而非链接）**：用专用脚本
   `<WORKSPACE>\agentworkplace2\tools\rote_downloader.py`（模式：逐本搜索→选版→下载，
   progress 存 `rote_progress.json`，自动跳过已完成，可随时中断续跑）：
   ```bash
   C:/py/python.exe "<WORKSPACE>/agentworkplace2/tools/rote_downloader.py"
   ```
   新系列：复制该脚本改 `BOOKS` 列表与 `DEST` 目录即可（导入
   word_link_downloader 复用浏览器模式函数）。

6. **三线下载（1lib + libgen + 免费公版书源）**：`<WORKSPACE>\agentworkplace2\tools\dual_downloader.py`，
   calibre 找书（Get Books）在 9.x 只有付费书店无法免费自动化，故用其同源的
   免费书库聚合实现 calibre 线：Project Gutenberg(gutendex) + Standard Ebooks +
   Open Library(archive.org)，三源并发搜索，epub 直链下载，无登录无额度。
   流程：每本书三线搜索 → **1lib 优先**（现代书全，受每日额度限制）→ **libgen 次之**
   （libgen.li 镜像，requests 可搜、**下载需真实浏览器**：ads.php 取 key → get.php
   触发下载，CDN 反爬 503；Chromium 把文件名 HTML 实体转成 &_NNN_ 需还原）
   → calibre 公版线兜底（公版书，纯 requests 直链，无浏览器依赖）
   → 断点续传 `dual_progress.json`，来源标注在报告里：
   ```bash
   C:/py/python.exe "<WORKSPACE>/agentworkplace2/tools/dual_downloader.py" "书名1" "书名2" [--out 目录] [--calibre-only] [--lib-only]
   ```
   适合：1lib 额度用尽时的公版书（经典科幻/文学），或先搜到的线直接用。
   **额度自动检测**：1lib 下载失败时检测当前页（URL 含 limit/quota/daily 或文本含
   "下载限制/额度用尽/too many downloads" 等），检测到"今日额度用尽"后，
   本书及**后续所有书**直接跳过 1lib 线转公版线，报告末尾提示补跑。
   **Open Library 受限过滤**：IA 条目 `access-restricted-item=true`（受版权保护，
   如 Better World Books 授权书）匿名下载 401，脚本自动跳过受限条目、
   遍历其余 IA 候选选可下载的（优先 epub）。

7. **骰声回响（Dicecho）桌游规则/模组专线**：`<WORKSPACE>\agentworkplace2\tools\dicecho_downloader.py`，
   下载 TRPG 规则书/模组附件（next.dicecho.com，/scenario/{id}/download 页）。
   要点：
   - **无需登录、无需浏览器**（2026-08-12 实测）：下载页是 SSR 渲染，
     附件直链 `file.dicecho.com/mod/{userId}/{文件名}` 直接嵌在页面 HTML 里，
     requests + Referer 即可下载（中文文件名需 URL 编码）
   - 附件过滤：只取 rar/zip/pdf/epub 等附件扩展名，排除封面图（png/jpg），
     正则需排除 HTML 上下文符号 `)"'` 等
   - 断点续传 `dicecho_progress.json`，默认输出 `<DRIVE>\03-Assets\G-跑团素材`
   ```bash
   C:/py/python.exe "<WORKSPACE>/agentworkplace2/tools/dicecho_downloader.py" <模组URL或id...> [--out 目录]
   ```
   支持链接：next.dicecho.com/scenario/{id} / www.dicecho.com/module/{id} / 裸 id。
   已实测：inSANe 模组《无法入眠》28MB rar 下载成功并入库 <DRIVE>\03-Assets\G-跑团素材。

## 注意

- 若链接很多（>10 个）或文件可能很大，先向用户简要确认再下载。
- 下载目录默认在 `<WORKSPACE>\agentworkplace2\tools\批量下载`，完成后明确告知用户位置。
- 失败可重试（脚本自带 3 次重试），汇报时如实说明失败项。
- 不要修改桌面主脚本；如需调整下载行为，通过参数传入。
- 浏览器模式必须在**前台终端**运行（不要用后台方式，后台进程易被终止）；
  提醒用户登录后不要关闭浏览器窗口。
