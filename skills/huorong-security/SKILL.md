---
name: huorong-security
description: 用火绒安全软件（本机已装 6.0）做本机安全操作：对文件/目录发起病毒查杀、查程序运行与联网/流量记录、看隔离区、启动文件粉碎/断网修复/启动项管理等安全工具。触发场景：查杀、扫一下这个文件、有没有病毒、安全扫描、看看这个下载的东西、查拦截/安全日志、某程序联网没有、流量、断网修复、粉碎文件、火绒、可疑文件安全确认。
---

# 火绒安全软件操作（本机）

- 安装位置：`C:\Program Files\Huorong\Sysdiag\bin\`（版本 <IP>）
- 运行组件：`HipsDaemon.exe`（服务）、`HipsTray.exe`（托盘）、`HipsMain.exe`（主界面）
- 数据/日志：`C:\ProgramData\Huorong\Sysdiag\`
- 另有独立产品「火绒应用商店」：`C:\Program Files\Huorong\AppStore`（夜里自动更新/装浏览器扩展的多半是它，与本技能无关）

## 1. 查杀指定文件/目录 —— 唯一官方支持的命令行（已实测）

```bash
powershell -NoProfile -Command "Start-Process -FilePath 'C:\Program Files\Huorong\Sysdiag\bin\HipsMain.exe' -ArgumentList '-s','<WORKSPACE>\path\to\file_or_dir'"
```

- `-s <路径>` = 发起**自定义查杀**。火绒官方确认：**当前只有自定义查杀支持命令行调用，其它功能都不支持**。
- 实测行为：弹出「自定义查杀」窗口 → 秒级扫完 → 显示"本次扫描未发现风险／扫描对象 N／发现风险 0／处理风险 0／总用时"。
- 多个文件：逐个调用会弹多次窗口，**优先对它们的公共目录扫一次**。
- 窗口会弹到前台抢焦点，别在用户明确不想被打扰时用；扫完不要乱点，那个窗口留给用户关。

**读取扫描结果**（没有命令行输出，用 PrintWindow 截图再看图）：

```python
import win32gui, win32ui, ctypes
from PIL import Image
res = []
def cb(h, _):
    t = win32gui.GetWindowText(h)
    if win32gui.IsWindowVisible(h) and '火绒' in t: res.append(h)
    return True
win32gui.EnumWindows(cb, None)
h = res[0]
l,t,r,b = win32gui.GetWindowRect(h)
hwndDC = win32gui.GetWindowDC(h); mfcDC = win32ui.CreateDCFromHandle(hwndDC); saveDC = mfcDC.CreateCompatibleDC()
bmp = win32ui.CreateBitmap(); bmp.CreateCompatibleBitmap(mfcDC, r-l, b-t); saveDC.SelectObject(bmp)
ctypes.windll.user32.PrintWindow(h, saveDC.GetSafeHdc(), 2)   # PW_RENDERFULLCONTENT：被遮挡也能截
info = bmp.GetInfo(); bits = bmp.GetBitmapBits(True)
Image.frombuffer('RGB', (info['bmWidth'], info['bmHeight']), bits, 'raw', 'BGRX', 0, 1).save('<WORKSPACE>/tmp_hr_scan.png')
```

然后用 Read 看 `<WORKSPACE>/tmp_hr_scan.png`（窗口标题是"火绒安全软件"，结果页有"完成"按钮）。

## 2. 程序联网/流量记录（可脚本、只读）

火绒把"程序运行记录"和"按程序的上下行流量"存在 `C:\ProgramData\Huorong\Sysdiag\applog.db`（sqlite）。**必须只读 + immutable 打开**（火绒在写）：

```python
import sqlite3, datetime
con = sqlite3.connect('file:C:/ProgramData/Huorong/Sysdiag/applog.db?mode=ro&immutable=1', uri=True)
# 表：
#   AppRunInfoList_60        进程启动记录 (fn=路径, ts=FILETIME)
#   AppNetInfoList_days_60 / AppNetInfoList_all_60   按程序流量 (fn, tx=上行, rx=下行, tsfirst, lastts=Unix秒)
#   FileInfo_60              （空）
for fn, tx, rx, lastts in con.execute("select fn, tx, rx, lastts from AppNetInfoList_all_60 order by lastts desc limit 20"):
    print(datetime.datetime.fromtimestamp(lastts), f'↑{tx} ↓{rx}', fn)
```

- FILETIME 转时间：`datetime.datetime(1601,1,1) + datetime.timedelta(microseconds=ts/10)`。
- 隔离区：`C:\ProgramData\Huorong\Sysdiag\Quarantine\`（文件本体，当前空）+ 目录里的 `QuarantineEx.db`（隔离记录，可只读试）。

**别读这些**（浪费时间）：`log\*.log` 是 base64 编码的；`db\*.db` 多数不是标准 sqlite（实测 `hips.db` 报 "file is not a database"）。

## 3. GUI 功能（无 CLI，启动对应工具或让用户操作）

主界面（HipsMain）左侧图标自上而下：火绒 logo=首页、闪电=**病毒查杀**（全盘/快速/自定义）、盾=**防护中心**、人像=**访问控制**、方块=**安全工具**、屏幕=**日志**、齿轮=设置。

常用工具（都在 `Sysdiag\bin\`，可直接 `Start-Process`）：

| 工具 | exe | 用途 |
|---|---|---|
| 文件粉碎 | `FileShred.exe` | 不可恢复删除——**必须用户明确点名才做** |
| 断网修复 | `NetDiag.exe` | 网络不通一键修复 |
| 流量监控 | `NetFlow.exe` | 各程序实时流量 |
| 弹窗拦截 | `PopBlock.exe` | 管理弹窗拦截规则 |
| 启动项管理 | `Autoruns.exe` | 开机启动项 |
| 漏洞修复 | `leakrepair.exe` | 系统补丁 |
| 安全分析 | `SecAnalysis.exe` | 安全状态分析 |

联网控制、防护开关的查看/修改也在 GUI 里（防护中心/访问控制），没有命令行。

## 4. 安全守则（重要）

- **查杀、只读查询可以主动做；一切"降低防护"的操作**（关防护项、改联网控制规则、删信任规则、退出保护）**必须先讲清楚并等用户确认**。
- 文件粉碎不可逆，只在用户明确要求粉碎某个文件时操作。
- 火绒自己会在 `C:\ProgramData\Huorong\Sysdiag\log\` 写自己的运行日志（编码存储），不要试图解读成"安全报告"。

## 5. 快速验证火绒在工作

```bash
powershell -NoProfile -Command "Get-Process HipsDaemon,HipsTray,HipsMain -ErrorAction SilentlyContinue | Select-Object ProcessName,Id | Format-Table"
```

三个进程都在 = 火绒正常运行。免费版无命令行 API、也没有 SDK——超出本技能范围的"高级操作"（如自动化全盘查杀）请直接告诉用户去界面里点。
