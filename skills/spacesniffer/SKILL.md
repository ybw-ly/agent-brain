---
name: spacesniffer
description: 用 SpaceSniffer 做磁盘空间可视化与占用分析：找出哪个文件夹/文件最占空间、C 盘满了、清理大文件、扫描指定目录的体积分布、导出磁盘报告。凡是用户说“磁盘满了、C 盘红了、哪个文件夹最大、什么占了空间、找大文件、分析硬盘占用、space sniffer、treemap、磁盘空间报告”，或者需要在整盘/大目录里定位体积元凶时，使用本技能；即使没点名 SpaceSniffer 也应优先想到它。
---

# SpaceSniffer 磁盘空间分析

SpaceSniffer 是 Windows 上的免费磁盘空间可视化工具，用 **treemap 方块**表示文件和文件夹的体积：方块越大，占空间越多。点方块可以逐层下钻，适合回答“到底是什么把硬盘吃满了”。

本技能自带 **SpaceSniffer <IP> x64**（官方原版，未修改）：

- 程序：`bin\SpaceSniffer.exe`
- 文档：`references\SpaceSniffer User Manual.pdf`、`references\SpaceSniffer Quick Start.pdf`
- 许可：免费软件，个人/教育/商业可用；不要反编译或修改 exe。

它只读分析，不会删除任何文件。用户要清理时，先把目标列出来并确认，再动手。

## 先判断用哪种模式

| 用户想要 | 用什么 |
|---|---|
| 自己看可视化、点着探索 | **GUI**：`scan.ps1 -Path "..." -Gui` |
| 要一份“谁最大”的文字结论 | **CLI 导出 + 解析**：`scan.ps1 -Path "..."` |
| 找大于某个尺寸的文件 | CLI，加 `-Filter ">100MB"` |
| 找某类文件（日志/视频/安装包） | CLI，加 `-Filter "*.log;>10MB"` |
| 找很久没动过的文件 | CLI，加 `-Filter ">1year"` |

如果还需要按文件名/时间精确搜索，配合 **everything-search** 技能：SpaceSniffer 先定位大目录，Everything 再在该目录里找具体文件。

## CLI 模式（推荐给 Agent 用）

包装脚本已经处理好三个坑：路径含空格、导出配置名 `Grouped by folder` 含空格、UTF-8 中文输出。

```powershell
# 最基本：扫描一个目录，打印顶层目录和最大文件
powershell -NoProfile -ExecutionPolicy Bypass -File "<skill>\scripts\scan.ps1" -Path "C:\"

# 只关心大文件：过滤 + 导出报告
powershell -NoProfile -ExecutionPolicy Bypass -File "<skill>\scripts\scan.ps1" `
  -Path "C:\" -Filter ">100MB" `
  -OutFile "<WORKSPACE>\agentworkplace3\deliverables\disk-C.txt" -Top 30

# JSON，方便后续脚本消费
powershell -NoProfile -ExecutionPolicy Bypass -File "<skill>\scripts\scan.ps1" -Path "<DRIVE>\Games" -Filter ">1GB" -Json
```

`<skill>` 指本技能目录，通常是：

```
<HOME>\AppData\Roaming\CherryStudio\Data\Skills\spacesniffer
```

### 参数

| 参数 | 说明 |
|---|---|
| `-Path` | 必填，可传多个或用 `;` 分隔，如 `"C:\;<DRIVE>\Games"` |
| `-Filter` | SpaceSniffer 过滤表达式，见下表；省略则统计全部文件 |
| `-OutFile` | 导出文本路径；默认 `%TEMP%\spacesniffer-<时间戳>.txt` |
| `-TimeoutSec` | 超时秒数，默认 900；整盘扫描可能几分钟 |
| `-Top` | 摘要显示前多少项，默认 20 |
| `-Json` | 输出 JSON 而不是文字摘要 |
| `-Gui` | 直接打开图形界面扫描，不导出 |

### 输出怎么读

```
扫描: C:\
过滤: >100MB
匹配总大小: 183.0 MB

顶层目录 (前 3):
    1.   104.4 MB  Users
    2.    78.6 MB  Games

最大文件 (前 2):
    1.   104.4 MB  C:\Users\...\OpenWinter.exe
```

- **顶层目录**按根目录下的第一层名字聚合；父目录已包含子目录，所以取组内最大值，不会重复累加。
- **最大文件**是过滤后按体积排序的完整路径。
- **匹配总大小**是过滤后命中文件的总和；没有 `-Filter` 时就是扫描根目录的总大小。
- 目录大小是“过滤后匹配文件”的和，不是该目录的真实总量。想了解真实总量就别加 `-Filter`，但整盘导出会很大、也更慢。

## 过滤表达式

SpaceSniffer 的过滤框语法，CLI 的 `-Filter` 完全通用：

| 目的 | 写法 | 说明 |
|---|---|---|
| 大于 100MB | `>100MB` | 支持 `KB/MB/GB/TB` |
| 小于 1MB | `<1MB` | |
| 扩展名 | `*.log` | 多个用 `;`：`*.log;*.tmp` |
| 扩展名 + 大小 | `*.log;>10MB` | AND 关系 |
| 排除某类 | `\|*.jpg` | 竖线开头是排除 |
| 时间 | `>1year`、`<3months` | 默认按修改时间 |
| 指定时间类型 | `access>6months` | `create` / `modify` / `access` |
| 文件类 | `:class:Video` | 类名见配置里的 File Classes |
| 标签 | `:red` | 需要先在 GUI 里打标签 |

注意：在 PowerShell 里传 `-Filter "*.log;>10MB"`，整串用双引号包住；在 bash 里也要用单引号或双引号，避免 `>` 被当成重定向。

## GUI 模式

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<skill>\scripts\scan.ps1" -Path "<DRIVE>\Games" -Gui
```

打开后：

- **单击**方块：下钻到该文件夹
- **双击**：把该文件夹放大到整个视图
- 顶部过滤框：输入 `*.mp4`、`>1GB`、`>6months` 等
- `Ctrl+1/2/3/4`：给文件打红/黄/绿/蓝标签，方便做“待删清单”
- `File → Export`：导出当前过滤/缩放视图的报告

GUI 适合让用户自己看；Agent 要拿数据时优先用 CLI 导出。

## 常见任务配方

**C 盘满了，先找大目录**

```powershell
...\scan.ps1 -Path "C:\" -Filter ">100MB" -Top 30
```

先看“顶层目录”，再对最大的那个目录单独扫一次，逐层缩小范围。

**找某个游戏/软件占了多少**

```powershell
...\scan.ps1 -Path "<DRIVE>\Games" -Top 20
```

**找 6 个月没动过的大文件**

```powershell
...\scan.ps1 -Path "<WORKSPACE>\Archive" -Filter ">500MB;>6months"
```

**找日志/临时文件**

```powershell
...\scan.ps1 -Path "C:\Users" -Filter "*.log;*.tmp;>10MB"
```

**要一份可存档的报告**

```powershell
...\scan.ps1 -Path "C:\" -Filter ">100MB" -OutFile "<WORKSPACE>\agentworkplace3\deliverables\disk-C-2026-12.txt" -Top 50
```

## 注意事项

- **只读**：SpaceSniffer 不会删除/修改文件。任何清理动作都要先向用户确认。
- **管理员权限**：扫描 `C:\Windows`、`System Volume Information` 等受保护目录时，部分区域会报 “Unable to examine”；这是正常的，不影响其他目录的统计。需要更完整的结果时，用管理员身份运行。
- **单实例/耗时**：整盘扫描可能要几分钟到十几分钟；脚本默认 900 秒超时，可用 `-TimeoutSec` 调整。
- **导出编码**：SpaceSniffer 导出的是 **UTF-8 无 BOM**。脚本已按 UTF-8 读取；自己写解析时不要用 PowerShell 5.1 的默认 ANSI 读取。
- **不要并发扫同一个盘**：多个 SpaceSniffer 同时扫同一磁盘会互相拖慢。
- **和 Everything 的分工**：Everything 擅长“按名字/时间找文件”，SpaceSniffer 擅长“按体积找空间”。先用本技能定位大目录，再用 everything-search 精确定位文件。
