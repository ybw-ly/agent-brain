---
name: sky-desktop
description: 用 @oai/sky 直接驱动 Windows 桌面的真实窗口——列出并读取任意程序的窗口与可访问性树、截图、点击、输入文字、按键、滚动。不依赖 Codex 桌面版，用本机 node 跑。当需要「操作某个桌面程序」「看看某个窗口现在什么内容」「截某个程序的图」「自动点击/填写某个软件」「读取别的程序界面上的信息」时使用。触发词：驱动桌面、桌面自动化、操作窗口、点某个按钮、在某个软件里输入、截这个窗口、读取窗口内容、sky、GUI 自动化、UIA、模拟点击。
---

# sky 独立桌面自动化

本机有一套 OpenAI 的 `@oai/sky`（v0.7.6）运行时，**可以脱离 Codex 桌面版独立驱动 Windows 桌面**，用我们自己的 node 就能跑。它走 `SendInput` + UIAutomation + `Windows.Graphics.Capture`。

> 包装器：`scripts/sky_run.mjs`。**不要绕过它手搓**——所有踩过的坑都在里面填好了。

## ⚠️ 先查官方手册，别瞎摸索

这套东西是 OpenAI 的正式产品，**手册写得比逆向清楚得多**。遇到行为不符预期、报错看不懂、要配权限/策略时，**第一步是查手册**：

```bash
node ~/.codex/skills/.system/openai-docs/scripts/fetch-codex-manual.mjs
# 返回 manual 路径 + outline 路径（缓存在 %TEMP%\openai-docs-cache\）
# 然后按 outline 的标题→行号直接读对应章节
```

手册源：`https://developers.openai.com/codex/codex-manual.md`。本技能里凡是标注"官方手册"的结论都来自它。

**相关章节**（outline 里的行号，随版本变化，用标题搜）：
- `Browser` / `Browser extension` —— 浏览器扩展的安装、站点权限、allowlist/blocklist、排错
- `Computer Use` —— 平台支持、Windows 前台限制、`always_allowed_app_ids` 配置、安全指引、禁用范围

血泪教训：我一开始靠翻文件、扒二进制字符串、试参数逆向，绕了一大圈还把"Windows 分不清浏览器 URL"当成 bug——**手册里 `Windows foreground use` 和 `Configure Windows app policy` 两节直接把这些讲透了**。

## 0. 前置条件（就两条）

- **node**：本机 `C:/Program Files/nodejs/node`（v24.19.0 实测可用）
- **`CODEX_CLI_PATH`**：包装器会自动找（读 `~/.codex/config.toml` → glob `%LOCALAPPDATA%\OpenAI\Codex\bin\*\codex.exe`）。**helper 会自己拉起一个 `codex app-server` 进程取登录态**，所以 Codex 必须处于已登录状态。

```bash
NODE="/c/Program Files/nodejs/node"
S="<WORKSPACE>/agentworkplace1/skills/sky-desktop/scripts/sky_run.mjs"
"$NODE" "$S" apps
```

## 1. 命令

```
node sky_run.mjs <命令> [选项]

apps                              列出可启动应用（含各自窗口）
windows [--filter RE]             列出窗口
state   --app NAME [--text] [--shot FILE] [--no-shot] [--no-activate]
click   --app NAME (--index N | --x N --y N) [--count N] [--button left|right|middle]
type    --app NAME --text STR
key     --app NAME --key CHORD
scroll  --app NAME --x N --y N [--dx N] [--dy N]
setvalue --app NAME --index N --value STR
drag    --app NAME --from-x N --from-y N --to-x N --to-y N
action  --app NAME --index N --action LABEL     Raise / Expand / Collapse …
activate --app NAME
launch  --app NAME                              notepad.exe 或 .exe 路径

通用：--window N  同名窗口取第几个（默认 0）
      --no-approve  不自动接受审批（默认自动接受，stderr 会记一行）
      --timeout MS  helper 超时，默认 20000
```

`--app` 按子串匹配窗口标题、进程路径，或应用的 `displayName`（不区分大小写）。匹配不到会报错并列提示。

### 典型流程

```bash
# 1) 看有什么窗口
"$NODE" "$S" windows --filter chrome

# 2) 读窗口：可访问性树 + 截图（默认会把窗口提到前台）
"$NODE" "$S" state --app "Cherry Studio" --text --shot <WORKSPACE>/tmp/cs.jpg

# 3) 按树里的元素索引操作（推荐，比坐标稳）
"$NODE" "$S" click --app "Cherry Studio" --index 37
"$NODE" "$S" type  --app "Cherry Studio" --text "hello"
"$NODE" "$S" key   --app "Cherry Studio" --key Return

# 4) 启动一个程序再操作
"$NODE" "$S" launch --app notepad.exe
```

## 2. 本机实测结论

**已验证可用**（都有客观证据）：

| 能力 | 证据 |
|---|---|
| `list_apps` | 返回 40 个应用 |
| `list_windows` | 返回 27 个窗口，含真实标题 |
| `get_window_state` 可访问性树 | Cherry Studio 拿到 **22,380 字符**中文 AX 树，带元素索引（`按钮 对话`、`区域`、`文档 … RootWebArea`） |
| 截图 | Cherry Studio 3440×1392 JPEG；记事本窗口 743×748 JPEG |
| `launch_app` | `launch --app notepad.exe` 真的把记事本拉起来了 |
| `type_text` | 截图确认文本**逐字**落在记事本里（状态栏「40 个字符」） |
| `press_key` `Return` | 截图确认「行 1, 列 41」→「行 2, 列 1, 41 个字符」 |

**尚未实测**：`click` 的点击动作、修饰键和弦（`Control+X`）、`scroll`、`set_value`、`drag`、`perform_secondary_action`。参数已按官方 `.d.ts` 对齐，但**首次使用请先在小目标上试**。

## 3. 坑（都踩过，务必看）

**① 截图必须先激活窗口——这是官方设计，不是我发现的 bug。** 官方手册（Computer Use → *Windows foreground use*）原话：*"On Windows, Computer Use runs on the active desktop. It can't operate in the background while you keep using the same Windows session, so expect ChatGPT to move the pointer, type, and take over the foreground while the task runs."* **Windows 上没有后台模式。** 窗口不在前台时，截图会**静默返回该矩形处的桌面内容**——你会以为在看 A，其实看到的是压在 A 上面的 B。所以 `state` 默认先 `activate_window`；`--no-activate` 只在不需要截图时用。

**② 浏览器类目标会被策略拦住。** 形如：
> Computer Use has been stopped for this turn because it could not determine the current browser URL on Windows with enough confidence to enforce policy

原因是 **ChatGPT 浏览器扩展没装**，helper 判不出当前 URL 就不放行；注册表 `%LOCALAPPDATA%\OpenAI\Codex\chrome-native-hosts-v2.json` 的 `entries` 是空的。**非浏览器目标不受影响。**

**装法以手册为准**（*Browser extension → Set up your browser*）：在**桌面版里**走
**Settings > Computer Use → More browsers → 选中浏览器 → Install**，由它打开扩展商店页并引导装扩展；装完回到 Computer Use 确认该浏览器显示 **Manage**。**不要自己去找商店链接硬装**——商店页会上下线，而这个入口是官方支持的路径。支持 Chrome / Edge / Brave / Opera / Vivaldi（Opera 无侧边聊天）。

**③ UWP 应用不暴露可访问性树。** Win11 的现代记事本 `get_window_state` 返回的 `text` 是 `null`——只能靠截图判读。`type_text` 仍按「当前焦点」工作，不受影响。

**④ 窗口最小化时要先激活。** helper 会直接报 `window is minimized; call activate_window, refresh with get_window, then retry`。包装器已内置自动重试（只在撞上时才激活）。

**⑤ 审批是自动接受的（有官方替代方案）。** helper 对每个应用会要一次审批（`Allow Codex to use XXX?`）。standalone 没有 UI，包装器注入 `createElicitation` 直接返回 accept，并在 stderr 打一行 `[已自动批准] …`。**这意味着你（调用方）就是审批人**——所以第 4 节的红线必须自己守。用 `--no-approve` 可改成遇到审批就失败。

**官方其实提供了预授权配置**（在 `$CODEX_HOME/config.toml`，即 `~/.codex/config.toml`），用它比我们那个注入 hack 更正规：

```toml
[computer_use.windows]
always_allowed_app_ids = ["mspaint.exe"]
```

填**应用标识符**——桌面程序填 exe 名，打包应用填 AppUserModelID（比如 Win11 记事本是 `Microsoft.WindowsNotepad_8wekyb3d8bbwe!App`）。这直接影响 Codex 桌面版的行为，**要改先问用户**。

**⑥ 有明确的禁区。** 手册写明 Computer Use **不能自动化终端类应用和 ChatGPT 自身**（"automating them could bypass ChatGPT security policies"），也不能以管理员身份认证、不能替你批准系统权限弹窗。

## 4. 安全红线（这是真操作你的电脑）

这不是模拟、不是沙箱——**它真的会移动鼠标、敲键盘、点按钮**，作用在你正在使用的桌面上。

- **点击/输入前先跟用户确认**，尤其是：可能造成外部副作用的（发送、提交、购买、删除、改权限、上传）、涉及凭证密码支付信息的、以及用户没明确要求的目标窗口。
- **优先用 `--index` 而不是坐标**：索引来自刚读的 AX 树，比盲点坐标可靠得多；坐标点错可能误触别的按钮。
- **用户正在用的窗口不要去碰**。测试时挑你自己拉起来的、明确无关的目标（如新开的记事本、计算器）。
- 读（`apps`/`windows`/`state`）一般无害，但也**不会**替用户决定要不要把窗口提到前台——`state` 会抢前台焦点，用户在用别的东西时注意这点。

## 5. 与 Codex 桌面版的关系

| | 本技能（standalone） | Codex 桌面版的 computer-use 插件 |
|---|---|---|
| 需要桌面版进程 | 否 | 是 |
| 传输 | spawn `codex-computer-use.exe` + 换行分隔 JSON | 进程内命名管道 |
| 审批 | 我们自动接受 | 桌面版弹窗 |
| 浏览器策略 | 同样受限于扩展是否安装 | 同上 |

原理：`sky.js` 里若 `globalThis.nodeRepl.env.SKY_CUA_NATIVE_PIPE === "1"` 才走命名管道，否则自己 spawn helper。普通 node 脚本里 `globalThis.nodeRepl` 是 `undefined`，自然走 standalone。

**另**：`@oai/sky` 的 `import` 必须用 `file://` 绝对路径（包装器已处理）。包位置在
`%LOCALAPPDATA%\OpenAI\Codex\runtimes\cua_node\<hash>\bin\node_modules\@oai\sky`，**hash 目录随版本变化**，所以要 glob 找（包装器已处理）。

## 6. 复测清单

升级 Codex 后跑这三条确认没坏：

```bash
NODE="/c/Program Files/nodejs/node"; S="<WORKSPACE>/agentworkplace1/skills/sky-desktop/scripts/sky_run.mjs"
"$NODE" "$S" apps | head -5                    # 传输层是否活
"$NODE" "$S" windows | head -5                 # 枚举是否活
"$NODE" "$S" state --app <某个你开着的非浏览器程序> --shot /tmp/x.jpg   # 读+截图是否活
```
