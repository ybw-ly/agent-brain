---
name: everything-search
description: 用 Everything（voidtools）秒级搜索本机全部硬盘上的文件。凡是"找文件、文件在哪、本机有没有、最近改过哪些、多大的文件、某目录下都有什么、统计文件数量/大小"这类任务，尤其是 Glob、dir /s、递归遍历太慢或搜不全时，一律先想到本技能。触发词：找文件、搜文件、在哪个盘、有没有这个文件、最近下载的、大文件、重复文件、文件清单、everything、秒搜。
---

# Everything 秒搜本机文件

本机装了 **Everything 1.4.1.1032**（`<DRIVE>\Everything\Everything.exe`，常驻后台，索引 C/D/E/F/H 五个 NTFS 盘；**G 盘 exFAT 不在索引内**，2026-12-14 实测），并配好其官方命令行工具 **ES**（`<DRIVE>\Everything\es.exe`，v<IP>）。全盘搜索是**毫秒级**的——涉及多目录或全盘查找时**不要用 Glob/递归硬扫**，直接用 ES（G 盘除外，只能 find 直扫）。

## 0. 前置检查与启动

```bash
ES="<DRIVE>/Everything/es.exe"
"$ES" -get-everything-version || echo "Everything 没在运行"
```

- 正常返回版本号（如 `1.4.1.1032`）。
- 退出码 `8` = Everything 没运行 → 启动它再搜：
  ```bash
  powershell -NoProfile -Command "Start-Process '<DRIVE>\Everything\Everything.exe'"
  sleep 3
  ```
- 刚启动、索引还没加载完时搜索会返回空 → 加 `-timeout 5000`（毫秒）让 ES 等待。
- `es.exe` 丢了的话：从 https://www.voidtools.com/zh-cn/downloads/ 下 `ES-*.x64.zip`（约 115KB），解压出 `es.exe` 放回 `<DRIVE>\Everything\`。

## 1. 基本用法

```
es.exe [开关] "搜索词"
```

搜索词用 [Everything 搜索语法](https://www.voidtools.com/support/everything/searching/)，高频写法：

| 目的 | 写法 |
|---|---|
| 名字含词（空格=AND） | `es.exe 报告 2026` |
| 完整词组 | `es.exe "\"项目 计划\""`（`""`内是含空格的整句） |
| 按扩展名 | `ext:png;jpg`、`ext:epub` |
| **限定目录** | `-path '<WORKSPACE>\agentworkplace2'` |
| 只看文件 / 只看文件夹 | `/a-d` / `/ad` |
| 修改时间 | `dm:today`、`dm:yesterday`、`dm:7days`、`dm:2026-10-01..2026-10-15` |
| 大小 | `size:>1gb`、`size:100kb..1mb` |
| 路径匹配（开开关） | `-p` |
| 正则 | `-r` + 模式，如 `-r "\.(psd\|ai)$"` |
| 排除 | `!node_modules` |
| 排序 / 限量 | `-sort size -n 20`、`-sort dm -n 30`（最近修改的30个） |

- **bash 里路径一律用单引号**（`'<WORKSPACE>\work'`），避免 `\` 与 `$` 被 shell 吃掉；整条搜索词用双引号包住，`>` 才不会变成重定向。
- 不写条件 = 列出全部（量很大，先 `-n` 限量或用下面的计数）。

## 2. 中文输出：一律走文件，别走管道 ⚠️

ES 往终端回显用的是本地码页（GBK），bash 里中文文件名**会乱码**。凡结果可能含中文，用导出开关落文件，再用 Read / python 看：

```bash
"$ES" -n 100 -export-csv '<WORKSPACE>/agentworkplace3/tmp_search.csv' -utf8-bom -name -size -dm -path '<WORKSPACE>\agentworkplace2' "ext:epub"
```

- `-export-csv` / `-export-txt` / `-export-json` 搭配 `-utf8-bom`（写 BOM，Excel 和读取工具都能正确认 UTF-8）。
- 想同时带列：`-name -size -dm`；要**完整路径列**用 `-path-column`（⚠️ 别写成裸 `-path`——那是"限定目录"搜索开关，会把紧跟其后的查询词当成目录吃掉，实测表现为结果为空）。列名也可用 `-add-columns path;size`。
- 只有"纯 ASCII 结果"或"只要一个数字"时，才可以直接读 stdout。

## 3. 计数与统计（先拿数字，别拉清单）

```bash
"$ES" -get-result-count "ext:psd -path '<DRIVE>\'"     # 命中数量
"$ES" -get-total-size "ext:iso size:>1gb"          # 命中项总大小
"$ES" -get-folder-size '<WORKSPACE>\agentworkplace3'        # 某文件夹总大小
```

## 4. 本机常用套路

```bash
# 最近 3 天改过的文档（全盘）
"$ES" -sort dm -n 50 -export-csv '<WORKSPACE>/tmp.csv' -utf8-bom -name -dm "ext:docx;xlsx;pdf;md dm:3days"

# 工作区里所有脚本（限目录）
"$ES" -path '<WORKSPACE>\agentworkplace3' -n 200 -export-csv '<WORKSPACE>/tmp.csv' -utf8-bom "ext:py;ps1;bat"

# 最大的 20 个视频
"$ES" -sort size -n 20 -size "ext:mp4;mkv;avi"

# 找某本书（关键词+扩展名，跨全部盘）
"$ES" -n 30 "Z-Library ext:epub"

# 命令行找出来后要人看 → 打开 GUI 带结果
powershell -NoProfile -Command "Start-Process '<DRIVE>\Everything\Everything.exe' -ArgumentList '-search','关键词'"
```

## 5. 退出码与排错

| code | 含义 |
|---|---|
| 0 | 正常 |
| 4 | 参数错（开关缺值/非法） |
| 6 | 未知开关 |
| 7 | IPC 查询失败 |
| 8 | **Everything 没在运行** → 先启动 |
| 9 | 配 `-no-result-error` 时"无结果" |

- 搜不到东西，按顺序怀疑：① Everything 没运行；② 索引没加载完（加 `-timeout 5000`）；③ 语法问题——`size:>1gb` 的 `>` 别裸露在 shell 里，用引号包住整条查询；④ 该盘没被索引（**2026-12-14 实测：G 盘是 exFAT，不在 Everything 索引里**，查 G 盘返回 0 是假象；C/D/E/F/H 有索引。G 盘只能 `find` 直扫）。
- **结果为 0 条、但计数不为 0**：检查是不是把裸 `-path` 当显示开关用了——`es.exe -name -dm -path "dm:today"` 会被解析成"限定目录＝dm:today"，一条都搜不出来。
- **ES 只搜文件名和元数据，不搜文件内容。** 内容搜索用 `rg`。
