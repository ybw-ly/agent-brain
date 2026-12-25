---
name: browser-automation
description: 用 OpenCode 的 chrome-devtools MCP（或系统 Chrome 调试端口）驱动浏览器：打开页面、点击、输入、截图、读控制台/网络。当需要操作网页、抓登录态站点数据、做前端调试或网页自动化时使用。替代 Cherry 的 cherry-browser。
---

# Browser Automation（OpenCode 版）

本机没有 Cherry 的 browser 面板，用 **chrome-devtools MCP**（已在 `opencode.jsonc` 配好，`opencode mcp list` 应显示 connected）。

## 工具（chrome-devtools MCP）

连接后可用工具名以会话内实际 schema 为准，常见包括：`new_page`、`navigate_page`、`take_snapshot`、`click`、`fill`、`fill_form`、`type_text`、`press_key`、`take_screenshot`、`list_console_messages`、`list_network_requests`、`evaluate_script`、`wait_for`、`emulate`、`resize_page`、`select_page`、`close_page`。

## 使用顺序

1. 先用 `new_page` / `select_page` 打开或选定目标，再 `take_snapshot` 拿可交互元素（ref）。
2. 用快照里的 ref 做 `click` / `fill`，不要凭坐标乱点；动作后重新观察再继续。
3. 需要视觉细节才 `take_screenshot`；页面变化后旧 ref 失效，重新 `take_snapshot`。
4. 操作有副作用的动作（提交表单、发送、购买）前先确认；失败/超时后先观察是否已生效，不要盲目重放。

## 注意

- chrome-devtools MCP 起的是独立 Chrome 实例，**不共享用户 Brave/Chrome 登录态**。需要用户登录态时，用用户真浏览器 + 远程调试端口（CDP）或导出 cookie，见既有做法。
- 国内站点（B 站等）直连，不走代理。
- 抓取静态页/接口优先用 `fetch` MCP（fetch_html / fetch_markdown / fetch_json），别动浏览器。
