---
name: chime
description: 系统报时与闹钟（50/10、35/25、40/10 番茄钟 + 自定义闹钟列表），用 Windows 任务计划程序实现，不依赖 IM 渠道。当用户要开启/调整/停用报时、番茄钟提醒、添加或修改闹钟、设置定时提醒，或管理 ChimeWhole/ChimeHalf/Chime35/Chime40Work/Chime40Rest/ChimeAlarm 计划任务时使用。
---

# 系统报时与闹钟

用 Windows 任务计划程序实现，纯系统级，**不依赖 Cherry Studio 或任何 IM 渠道**。包含两套互相独立的机制：

1. **番茄钟报时** —— 三档节奏可选（`rhythm.txt`）：`50/10`（:00/:50）、`35/25`（:00/:35）、`40/10`（每 50 分钟一轮，不对齐整点）
2. **闹钟列表** —— 用户自定义任意时刻的闹钟，图形界面管理，误差 ≤1 分钟

两套完全解耦，闹钟不会影响番茄钟的启停，反之亦然。

## 文件位置

| 文件 | 说明 |
|---|---|
| `<WORKSPACE>\agentworkplace1\chime\chime.ps1` | 番茄钟报时脚本（蜂鸣 + 弹窗 + 节奏闸门），参数 `-Kind whole` / `-Kind half` / `-Kind rest35` / `-Kind work40` / `-Kind rest40` |
| `<WORKSPACE>\agentworkplace1\chime\alarm_check.ps1` | 闹钟轮询器，由 `ChimeAlarm` 每分钟调用 |
| `<WORKSPACE>\agentworkplace1\chime\chime_common.ps1` | 共用函数库（声音、JSON 读写、到期判定），被上面两个脚本点源 |
| `<WORKSPACE>\agentworkplace1\chime\alarms.json` | 闹钟配置（UTF-8 **with BOM**）|
| `<WORKSPACE>\agentworkplace1\chime\alarm_state.json` | 当日去重状态，自动生成 |
| `<WORKSPACE>\agentworkplace1\chime\chime_control.ps1` | 图形控制台（桌面快捷方式「报时控制台」）|
| `<WORKSPACE>\agentworkplace1\chime\README.md` | 完整说明 |
| `<WORKSPACE>\agentworkplace1\skills\chime\SKILL.md` | 本 skill（改完需同步到 CherryStudio\Data\Skills\chime\）|

## 已注册的计划任务

| 任务名 | 触发 | 动作 |
|---|---|---|
| `ChimeWhole` | 每小时 `:00` | `chime_launch.vbs` → `chime.ps1 -Kind whole`（50/10、35/25 用）|
| `ChimeHalf` | 每小时 `:50` | `chime_launch.vbs` → `chime.ps1 -Kind half`（仅 50/10）|
| `Chime35` | 每小时 `:35` | `chime_launch.vbs` → `chime.ps1 -Kind rest35`（仅 35/25）|
| `Chime40Work` | 每 50 分钟一轮 | `chime_launch.vbs` → `chime.ps1 -Kind work40`（仅 40/10）|
| `Chime40Rest` | 每 50 分钟一轮 | `chime_launch.vbs` → `chime.ps1 -Kind rest40`（仅 40/10）|
| `ChimeAlarm` | 每 1 分钟 | `chime_launch.vbs` → `alarm_check.ps1`（巡检闹钟列表）|

六个任务都经 `chime_launch.vbs`（`wscript.exe`）启动，**不闪控制台黑窗**。`powershell.exe` 是控制台程序，被计划任务直接启动时 Windows 必定先分配控制台窗口，`-WindowStyle Hidden` 只是"创建后再隐藏"，仍会闪。

## 常用操作

### 管理闹钟（最常用）

让用户双击桌面**「报时控制台」**→「闹钟列表」标签页，可新增/编辑/删除/启用停用/立即测试。

直接改 `alarms.json` 也行，字段：

| 字段 | 说明 |
|---|---|
| `time` | `HH:mm` 24 小时制 |
| `label` | 弹窗显示的标签 |
| `days` | `0=周日`…`6=周六`；**空数组 `[]` = 每天** |
| `enabled` | 是否启用 |
| `sound` | `triple` / `double` / `single` / `none` |
| `popupSeconds` | 5–55 |

### 查看状态
```powershell
foreach ($tn in @("ChimeWhole","ChimeHalf","Chime35","Chime40Work","Chime40Rest","ChimeAlarm")) {
    Get-ScheduledTaskInfo -TaskName $tn | Select TaskName,NextRunTime,LastTaskResult
}
```
正常时应显示 `State=Ready`、`LastTaskResult=0`。（`267009` = `SCHED_S_TASK_RUNNING`，不是错误。）

### 立即测试
```powershell
Start-ScheduledTask -TaskName ChimeWhole
Start-ScheduledTask -TaskName ChimeHalf
Start-ScheduledTask -TaskName Chime35
Start-ScheduledTask -TaskName Chime40Work
Start-ScheduledTask -TaskName Chime40Rest
Start-ScheduledTask -TaskName ChimeAlarm
```

### 停用 / 启用
```powershell
# ⚠️ PS 5.1 的 -TaskName 不接受数组，必须逐个传，否则报"无法处理对参数 TaskName 的参数转换"
foreach ($tn in @("ChimeWhole","ChimeHalf","Chime35","Chime40Work","Chime40Rest")) { Disable-ScheduledTask -TaskName $tn }
foreach ($tn in @("ChimeWhole","ChimeHalf","Chime35","Chime40Work","Chime40Rest")) { Enable-ScheduledTask -TaskName $tn }
Disable-ScheduledTask -TaskName "ChimeAlarm"    # 只停闹钟，保留报时
```

## ⚠️ 修改代码时必须遵守

1. **所有 `.ps1` 必须保持 UTF-8 with BOM**。缺 BOM 时 PS 5.1 按 GBK 解码，轻则中文乱码，重则中文字节吞掉换行导致语法报错。改完补 BOM：
   ```powershell
   $p = "<WORKSPACE>\agentworkplace1\chime\xxx.ps1"
   $c = [System.IO.File]::ReadAllText($p, (New-Object System.Text.UTF8Encoding($false)))
   [System.IO.File]::WriteAllText($p, $c, (New-Object System.Text.UTF8Encoding($true)))
   ```
2. **`ConvertTo-Json` 必须带 `-Depth 5`**。默认 Depth=2 会把 `days:[1,2,3]` 静默压成字符串 `"1 2 3"`，星期规则无声失效。
3. **读 JSON 必须走 `Read-JsonFile`**（内部用 `-Encoding UTF8` + `TrimStart([char]0xFEFF)`）。`ConvertFrom-Json` 遇到 BOM 字符会直接抛异常。
4. **函数返回 ArrayList 要用 `return ,$list`**，否则被管道展开。
5. **UI 星期索引 0..6 = 周一..周日，JSON 是 0=周日**，映射为 `(uiIndex + 1) % 7`。这是最隐蔽的 bug 源。
6. **`alarm_check.ps1` 里绝不能出现 `Disable-ScheduledTask`** —— 闹钟不能参与番茄钟那套「连续2次未回应自动禁用」逻辑（9:30 的会议闹钟把整点报时停掉是灾难）。它也不能弹错误 MessageBox（每分钟一次），错误只走限流的 `alarm_error.log`。
7. **`alarm_check.ps1` 末尾必须 `exit 0`**，否则弹窗返回值被当退出码，任务历史全红。
8. **每个计划任务脚本开头都要拿单实例锁**，`finally` 里释放：`alarm_check.ps1` 用 `Enter-AlarmLock`（`Local\ChimeAlarmCheck`），`chime.ps1` 用 `Enter-SingleInstance "Local\ChimePomodoro"`。两把锁**必须分开**，否则整点两者会互抢。这是单实例硬保证，别删。
9. **`Write-JsonFile` 的临时文件名必须唯一**（含 `$PID` + GUID）。旧版用固定 `"$path.tmp"`，多个并发进程互抢同一个临时文件。
10. 改 `chime_control.ps1` 前先备份 `.bak`。

## ⚠️ 并发事故记录（2026-09-16 18:00）

计划任务在 `MultipleInstances=IgnoreNew` 生效前同时拉起了 **4 个** `alarm_check` 实例 → 抢写同一个 `.tmp` 全部失败 → 写失败不中止流程 → 4 个模态弹窗抢焦点 → **explorer.exe 卡死被 userinit 重启**（Application 日志 18:00:39），QQ 在 18:00:45 被波及崩溃。

三道防线，缺一不可：**命名互斥体**（`Local\ChimeAlarmCheck`）+ **临时文件名唯一化** + **`StartWhenAvailable=False`**。
抢不到锁不丢闹钟：下一分钟巡检仍在 150 秒补响窗口内。

## 部署 / 重建任务

### 番茄钟任务

```powershell
$dir = "<WORKSPACE>\agentworkplace1\chime"
$vbs = "$dir\chime_launch.vbs"; $ps1 = "$dir\chime.ps1"
$actWhole = New-ScheduledTaskAction -Execute "wscript.exe" -Argument "`"$vbs`" `"$ps1`" -Kind whole"
$actHalf  = New-ScheduledTaskAction -Execute "wscript.exe" -Argument "`"$vbs`" `"$ps1`" -Kind half"
$trWhole = New-ScheduledTaskTrigger -Once -At (Get-Date -Hour 0 -Minute 0) -RepetitionInterval (New-TimeSpan -Hours 1) -RepetitionDuration (New-TimeSpan -Days 3650)
$trHalf  = New-ScheduledTaskTrigger -Once -At (Get-Date -Hour 0 -Minute 50) -RepetitionInterval (New-TimeSpan -Hours 1) -RepetitionDuration (New-TimeSpan -Days 3650)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -WakeToRun
Register-ScheduledTask -TaskName "ChimeWhole" -Action $actWhole -Trigger $trWhole -Settings $settings -Description "每小时整点报时(50分钟工作段开始)" -Force | Out-Null
Register-ScheduledTask -TaskName "ChimeHalf" -Action $actHalf -Trigger $trHalf -Settings $settings -Description "每小时50分报时(进入10分钟休息)" -Force | Out-Null
```

> ⚠️ 重建后若要它们保持停用，**必须再 `Disable-ScheduledTask` 一次**：`New-ScheduledTaskSettingsSet` 的 `Enabled` 默认 `True`，`Set-ScheduledTask -Settings` 会把已停用的任务悄悄重新启用（踩过）。

### 闹钟轮询任务

```powershell
$vbs = "<WORKSPACE>\agentworkplace1\chime\chime_launch.vbs"
$ps1 = "<WORKSPACE>\agentworkplace1\chime\alarm_check.ps1"
$ref = Get-ScheduledTask -TaskName "ChimeWhole"     # 复用同样的 Principal
# ⚠️ 必须经 wscript.exe 走 chime_launch.vbs，绝不能直接 -Execute "powershell.exe"。
# powershell.exe 是控制台子系统程序，计划任务直接起它 → Windows 必先分配控制台窗口，
# -WindowStyle Hidden 只是「创建后再隐藏」，每分钟闪一次黑窗。
# （2026-12-04 17:49 因为照抄旧版这段错误代码重建任务，黑窗复发过一次）
$action = New-ScheduledTaskAction -Execute "wscript.exe" `
    -Argument ('"' + $vbs + '" "' + $ps1 + '"')
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 1)
$principal = New-ScheduledTaskPrincipal -UserId $ref.Principal.UserId -LogonType $ref.Principal.LogonType -RunLevel $ref.Principal.RunLevel
# 刻意不加 -StartWhenAvailable（见并发事故记录）
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 2) `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "ChimeAlarm" -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description "闹钟轮询（每1分钟）" -Force | Out-Null
```

**五个必须遵守的点**（否则闹钟静默失效，或重演弹窗风暴 / 黑窗闪烁）：
- **动作必须是 `wscript.exe` + `chime_launch.vbs`**（见上，直接 `powershell.exe` 会每分钟闪黑窗）
- `-Principal` 必须是**当前登录用户 + Interactive**。注册成 SYSTEM / session 0 会让弹窗落在不可见会话，闹钟等于没响
- **不加 `-WakeToRun`**（会每分钟唤醒电脑）
- **不能漏 `-AllowStartIfOnBatteries` / `-DontStopIfGoingOnBatteries`**（默认值是反的：电池不启动）
- **刻意不加 `-StartWhenAvailable`**（保持默认 False）。补跑对每分钟任务毫无价值，却是补跑实例风暴的来源

### 完全卸载
```powershell
Unregister-ScheduledTask -TaskName "ChimeWhole","ChimeHalf","ChimeAlarm" -Confirm:$false
```

## 自动关闭逻辑（仅作用于番茄钟）

`chime.ps1` 弹窗 30 秒没人点 → `missed_count.txt` +1，有人点 → 归 0；连续 2 次没人点 → 自动禁用 `ChimeWhole`/`ChimeHalf` 并写 `chime_auto_disable.log`。**不影响闹钟。**

## 历史备注
- 曾用 CherryStudio 内置 cron 建过报时任务，但需 IM 渠道推送才有效（当时无渠道无推送），已改用本系统方案并删除旧 cron 任务。
- 后来新增闹钟列表：独立 `ChimeAlarm` 轮询任务 + `alarms.json` + 控制台双标签页；原番茄钟任务与 `chime.ps1` 未改动。
