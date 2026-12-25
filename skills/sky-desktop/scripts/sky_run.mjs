#!/usr/bin/env node
// sky_run.mjs —— 用 @oai/sky 独立驱动 Windows 桌面（不依赖 Codex 桌面版）
//
// 本机实测结论（改动前请复测）：
//   * sky 的传输层是 spawn codex-computer-use.exe + 换行分隔 JSON，不是命名管道；
//     命名管道只在 globalThis.nodeRepl.env.SKY_CUA_NATIVE_PIPE === "1" 时走
//   * 必须设 CODEX_CLI_PATH —— helper 会自己拉起 `codex app-server` 取登录态
//   * 必须用 file:// 绝对路径 import，否则包内的 package_bin 找不到 helper
//   * 审批（elicitation）钩子由 transport options 传入，我们自己构造 transport 即可满足
//   * get_window_state 的 include_screenshot 默认 true、include_text 默认 false
//   * 截图字段是 shots[0].url（data:image/jpeg;base64,...），不是文档写的 data_url
//   * 浏览器类目标会被 URL 策略拦住（需装 ChatGPT 浏览器扩展），非浏览器正常

import { spawnSync } from "node:child_process";
import * as fs from "node:fs";
import * as os from "node:os";
import * as path from "node:path";

// ---------- 定位 sky 包与 codex.exe ----------

function findSkyDir() {
  const local = process.env.LOCALAPPDATA || "";
  const base = path.join(local, "OpenAI", "Codex", "runtimes", "cua_node");
  if (!fs.existsSync(base)) {
    throw new Error(`找不到 cua_node 目录：${base}（Codex 桌面版是否已安装？）`);
  }
  // hash 目录会随版本变化，取最新改动的那个
  const cands = fs.readdirSync(base)
    .map((d) => path.join(base, d, "bin", "node_modules", "@oai", "sky"))
    .filter((p) => fs.existsSync(path.join(p, "package.json")));
  if (!cands.length) throw new Error("在 cua_node 下找不到 @oai/sky");
  cands.sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs);
  return cands[0];
}

function findCodexExe() {
  if (process.env.CODEX_CLI_PATH && fs.existsSync(process.env.CODEX_CLI_PATH)) {
    return process.env.CODEX_CLI_PATH;
  }
  const local = process.env.LOCALAPPDATA || "";
  const binDir = path.join(local, "OpenAI", "Codex", "bin");
  if (fs.existsSync(binDir)) {
    const hits = fs.readdirSync(binDir)
      .map((d) => path.join(binDir, d, "codex.exe"))
      .filter((p) => fs.existsSync(p));
    if (hits.length) {
      hits.sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs);
      return hits[0];
    }
  }
  const w = spawnSync("where", ["codex.exe"], { encoding: "utf8" });
  if (w.status === 0 && w.stdout.trim()) return w.stdout.trim().split(/\r?\n/)[0];
  throw new Error("找不到 codex.exe —— 请设 CODEX_CLI_PATH，或确认 Codex 已安装");
}

// ---------- 参数解析 ----------

const argv = process.argv.slice(2);
const cmd = argv[0];
const opt = {};
for (let i = 1; i < argv.length; i++) {
  const a = argv[i];
  if (a.startsWith("--")) {
    const key = a.slice(2);
    const next = argv[i + 1];
    if (next === undefined || next.startsWith("--")) opt[key] = true;
    else { opt[key] = next; i++; }
  }
}
const num = (v) => (v === undefined ? undefined : Number(v));

function usage() {
  console.error(`用法: node sky_run.mjs <命令> [选项]

命令:
  apps                              列出可启动应用
  windows [--filter RE]             列出窗口
  state   --app NAME [--text] [--shot FILE] [--no-shot] [--no-activate]
                                    默认先激活窗口再截图（否则遮挡时会抓错）
  click   --app NAME (--index N | --x N --y N) [--count N] [--button left|right|middle]
  type    --app NAME --text STR
  key     --app NAME --key CHORD      例如 Control_L+a / Return / Tab
  scroll  --app NAME --x N --y N [--dx N] [--dy N]
  setvalue --app NAME --index N --value STR
  drag    --app NAME --from-x N --from-y N --to-x N --to-y N
  action  --app NAME --index N --action LABEL   例如 Raise / Expand / Collapse
  activate --app NAME
  launch  --app NAME                  例如 notepad / 某个 .exe 路径

通用选项:
  --window N     同名窗口取第 N 个（默认 0）
  --no-approve   不自动接受审批（默认自动接受，并在 stderr 记录）
  --timeout MS   helper 超时，默认 20000`);
}

if (!cmd || cmd === "help" || opt.help) { usage(); process.exit(cmd ? 0 : 2); }

// ---------- 建立客户端 ----------

const skyDir = findSkyDir();
const helperExe = path.join(skyDir, "bin", "windows", "codex-computer-use.exe");
const srcDir = path.join(skyDir, "dist", "project", "cua", "sky_js", "src");
const toUrl = (p) => "file:///" + p.replace(/\\/g, "/");

process.env.CODEX_CLI_PATH = findCodexExe();

const { WindowsHelperTransport } = await import(toUrl(path.join(srcDir, "targets/windows/internal/helper_transport.js")));
const { WindowsComputerUseClient } = await import(toUrl(path.join(srcDir, "targets/windows/internal/computer_use_client.js")));

const timeoutMs = num(opt.timeout) ?? 20000;
const autoApprove = opt["no-approve"] !== true;
const approved = new Set();

const inner = new WindowsHelperTransport({ helperArgs: [], helperCommand: helperExe, timeoutMs });
const client = new WindowsComputerUseClient({
  transport: {
    close: () => inner.close(),
    request: (method, params, opts) =>
      inner.request(method, params, {
        ...(opts || {}),
        createElicitation: async (req) => {
          if (!autoApprove) throw new Error(`需要审批但已禁用自动接受：${req && req.message}`);
          approved.add((req && req.message) || "unknown");
          console.error(`[已自动批准] ${(req && req.message) || "unknown"}`);
          return { action: "accept" };
        },
      }),
  },
});

// ---------- 窗口解析 ----------

async function resolveWindow(name, index = 0) {
  const q = String(name).toLowerCase();
  let hits = [];
  const ws = await client.list_windows();
  hits = ws.filter(
    (w) =>
      String(w.title || "").toLowerCase().includes(q) ||
      String(w.app || "").toLowerCase().includes(q)
  );
  if (!hits.length) {
    // 退路：按 list_apps 的 displayName 找
    const apps = await client.list_apps();
    const a = apps.find(
      (x) =>
        String(x.displayName || "").toLowerCase().includes(q) ||
        String(x.id || "").toLowerCase().includes(q)
    );
    if (a && Array.isArray(a.windows) && a.windows.length) hits = a.windows;
  }
  if (!hits.length) throw new Error(`找不到匹配 "${name}" 的窗口。先用 windows 命令看看有哪些。`);
  return hits[index] ?? hits[0];
}

// 窗口最小化时 helper 会拒绝操作，要求先 activate_window 再用 get_window 刷新。
// 只在真的撞上时才对窗口做激活（激活会把窗口提到前台，是有可见副作用的动作）。
async function withWindow(win, op) {
  try {
    return await op(win);
  } catch (e) {
    const msg = String(e && e.message ? e.message : e);
    if (!/minimized/i.test(msg)) throw e;
    console.error("[窗口最小化 → 激活后重试]");
    await client.activate_window({ window: win });
    const fresh = await client.get_window({ id: win.id, app: win.app });
    return await op(fresh);
  }
}

const out = (o) => { console.log(JSON.stringify(o, null, 1)); };

// ---------- 命令分发 ----------

try {
  if (cmd === "apps") {
    const apps = await client.list_apps();
    out({ count: apps.length, apps });

  } else if (cmd === "windows") {
    let ws = await client.list_windows();
    if (typeof opt.filter === "string") {
      const re = new RegExp(opt.filter, "i");
      ws = ws.filter((w) => re.test(String(w.title || "")) || re.test(String(w.app || "")));
    }
    out({ count: ws.length, windows: ws });

  } else if (cmd === "state") {
    let win = await resolveWindow(opt.app, num(opt.window) ?? 0);
    // 关键：窗口不在前台时，截图拿到的是「该矩形处的桌面内容」而不是目标窗口本身，
    // 会静默给出错误结果。所以默认先激活。用 --no-activate 可关掉（会牺牲截图正确性）。
    if (opt["no-activate"] !== true) {
      try {
        await client.activate_window({ window: win });
        win = await client.get_window({ id: win.id, app: win.app });
        await new Promise((r) => setTimeout(r, 350));
      } catch (e) {
        console.error(`[激活失败，继续] ${e && e.message ? e.message : e}`);
      }
    }
    const st = await withWindow(win, (w) => client.get_window_state({
      window: w,
      include_text: opt.text === true || opt["no-shot"] === true,
      include_screenshot: opt["no-shot"] !== true,
    }));
    const res = { window: win, text: null, screenshot: null };
    if (st.accessibility) {
      res.text = typeof st.accessibility === "string" ? st.accessibility : st.accessibility.tree ?? st.accessibility;
    }
    const shot = (st.screenshots || [])[0];
    if (shot && shot.url) {
      const meta = { id: shot.id, width: shot.width, height: shot.height, originX: shot.originX, originY: shot.originY };
      if (typeof opt.shot === "string") {
        const buf = Buffer.from(String(shot.url).split(",")[1] || "", "base64");
        fs.mkdirSync(path.dirname(path.resolve(opt.shot)), { recursive: true });
        fs.writeFileSync(opt.shot, buf);
        meta.savedTo = opt.shot;
        meta.bytes = buf.length;
      }
      res.screenshot = meta;
    }
    out(res);

  } else if (cmd === "click") {
    const win = await resolveWindow(opt.app, num(opt.window) ?? 0);
    const input = { window: win };
    if (opt.index !== undefined) input.element_index = num(opt.index);
    if (opt.x !== undefined) input.x = num(opt.x);
    if (opt.y !== undefined) input.y = num(opt.y);
    if (opt.count !== undefined) input.click_count = num(opt.count);
    if (opt.button !== undefined) input.mouse_button = opt.button;
    if (input.element_index === undefined && (input.x === undefined || input.y === undefined)) {
      throw new Error("click 需要 --index，或者 --x 与 --y 都给出");
    }
    await withWindow(win, (w) => client.click({ ...input, window: w }));
    out({ ok: true, action: "click", window: win, input: { ...input, window: undefined } });

  } else if (cmd === "type") {
    if (typeof opt.text !== "string") throw new Error("type 需要 --text");
    const win = await resolveWindow(opt.app, num(opt.window) ?? 0);
    await withWindow(win, (w) => client.type_text({ window: w, text: opt.text }));
    out({ ok: true, action: "type", window: win, chars: opt.text.length });

  } else if (cmd === "key") {
    if (typeof opt.key !== "string") throw new Error("key 需要 --key");
    const win = await resolveWindow(opt.app, num(opt.window) ?? 0);
    await withWindow(win, (w) => client.press_key({ window: w, key: opt.key }));
    out({ ok: true, action: "press_key", window: win, key: opt.key });

  } else if (cmd === "scroll") {
    const win = await resolveWindow(opt.app, num(opt.window) ?? 0);
    if (opt.x === undefined || opt.y === undefined) throw new Error("scroll 的 --x 与 --y 是必填");
    const input = { window: win, x: num(opt.x), y: num(opt.y), scrollX: num(opt.dx) ?? 0, scrollY: num(opt.dy) ?? 0 };
    if (opt.screenshotid !== undefined) input.screenshotId = opt.screenshotid;
    await withWindow(win, (w) => client.scroll({ ...input, window: w }));
    out({ ok: true, action: "scroll", window: win, input: { ...input, window: undefined } });

  } else if (cmd === "setvalue") {
    const win = await resolveWindow(opt.app, num(opt.window) ?? 0);
    if (opt.index === undefined) throw new Error("setvalue 需要 --index");
    if (typeof opt.value !== "string") throw new Error("setvalue 需要 --value");
    await withWindow(win, (w) => client.set_value({ window: w, element_index: num(opt.index), value: opt.value }));
    out({ ok: true, action: "set_value", window: win, element_index: num(opt.index) });

  } else if (cmd === "drag") {
    const win = await resolveWindow(opt.app, num(opt.window) ?? 0);
    const input = {
      window: win,
      from_x: num(opt["from-x"]), from_y: num(opt["from-y"]),
      to_x: num(opt["to-x"]), to_y: num(opt["to-y"]),
    };
    if (Object.values(input).some((v) => v === undefined || Number.isNaN(v))) {
      throw new Error("drag 需要 --from-x --from-y --to-x --to-y");
    }
    await withWindow(win, (w) => client.drag({ ...input, window: w }));
    out({ ok: true, action: "drag", window: win });

  } else if (cmd === "action") {
    const win = await resolveWindow(opt.app, num(opt.window) ?? 0);
    if (opt.index === undefined || typeof opt.action !== "string") throw new Error("action 需要 --index 与 --action");
    await withWindow(win, (w) => client.perform_secondary_action({ window: w, element_index: num(opt.index), action: opt.action }));
    out({ ok: true, action: "perform_secondary_action", window: win, label: opt.action });

  } else if (cmd === "activate") {
    const win = await resolveWindow(opt.app, num(opt.window) ?? 0);
    await client.activate_window({ window: win });
    out({ ok: true, action: "activate_window", window: win });

  } else if (cmd === "launch") {
    if (typeof opt.app !== "string") throw new Error("launch 需要 --app");
    await client.launch_app({ app: opt.app });
    out({ ok: true, action: "launch_app", app: opt.app });

  } else {
    usage();
    process.exit(2);
  }
} catch (e) {
  console.error("[sky_run] 失败:", String(e && e.message ? e.message : e));
  process.exitCode = 1;
} finally {
  await client.close().catch(() => {});
}
