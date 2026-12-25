---
name: desktop-automation
description: 驱动 Windows 桌面原生应用：列出/读取窗口与可访问性树、截图、点击、输入。用 sky-desktop（@oai/sky）或 PowerShell UIA。当需要操作桌面软件界面、读取某个窗口内容、自动点击/填表时使用。替代 Cherry 的 cherry-computer。
---

# Desktop Automation（OpenCode 版）

本机没有 Cherry 的 computer-use 面板。桌面自动化走已有技能 **sky-desktop**（`@oai/sky` 直接用本机 node 跑，不依赖 Codex 桌面版），需要时先读 `sky-desktop` 的 SKILL.md 再动手。

## 备选路线

- PowerShell UI Automation：`Add-Type -AssemblyName UIAutomationClient` 读取窗口树，或用 `Get-CimInstance Win32_Process` 查进程。
- 截图：PowerShell 截屏存图后交给识图技能（`shitu-vlm`）。

## 纪律（沿用 Cherry 约定）

- **不拿用户正在操作的窗口做测试目标**；输入前确认目标窗口标题。
- 观察（AX 树/截图）→ 动作 → 再观察验证，别连点盲点。
- 有副作用的动作不自动重放；用户喊停立即停。
- 需要登录态的站点优先用用户真浏览器，不用独立 profile 的内置浏览器。
- 破坏性操作（删除/覆盖/改注册表/计划任务）先列清单等确认。
