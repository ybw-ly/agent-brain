#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""备用 DeepSeek API key 的存放与接入脚本（第二条 key，不是译书正在用的那条）。

来历：这条 key 是 2026-08-17 那轮换 key 时用的（原记在 JOURNAL 2026-08-17 条目里）。
2026-09-15 译书切到「非推理」那条时它被换下，但**一直没有失效**——2026-09-27 实测仍是 HTTP 200。
用户决定不吊销、留作备用，于是把明文收进本脚本，并把 JOURNAL 里那处明文删掉。

和 `deepseek_key.py`（当前在用那条）的关系：两条 key 各自独立，谁在生效看 `data/settings.json`
的 `api_key` 字段。用 `--status` 一眼看出现在译书在用哪条。

用法:
    C:/py/python.exe scripts/deepseek_key_alt.py              # 打印备用 key
    C:/py/python.exe scripts/deepseek_key_alt.py --show       # 打印脱敏指纹
    C:/py/python.exe scripts/deepseek_key_alt.py --check      # 打 /v1/models 验活
    C:/py/python.exe scripts/deepseek_key_alt.py --status     # 看译书当前在用哪条 key
    C:/py/python.exe scripts/deepseek_key_alt.py --apply      # **把译书切到这条备用 key**
    C:/py/python.exe scripts/deepseek_key_alt.py --apply --dry # 只显示会改什么，不落盘

也可以当模块导入: from deepseek_key_alt import API_KEY
"""

import argparse
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# --------------------------------------------------------------------------
# 备用 key（勿外传；两个 skill 副本要同步）
# --------------------------------------------------------------------------
API_KEY = "<REDACTED_API_KEY>"

API_BASE = "https://api.deepseek.com/v1"
MODEL = "deepseek-v4-flash"
SETTINGS_PATH = r"<WORKSPACE>\agentworkplace2\epub-translator\data\settings.json"

# 这条 key 从没配过别的东西，--apply 时只动这几个字段
MANAGED = {
    "provider": "deepseek",
    "api_base": API_BASE,
    "model": MODEL,
    "reasoning_effort": "none",  # 推理模型必须关思考链，见 deepseek_key.py 的说明
}


def fingerprint(key: str) -> str:
    return f"len={len(key)} tail={key[-6:]}"


def _load_settings(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def do_print():
    print(API_KEY)


def do_show():
    print(fingerprint(API_KEY))


def do_status(path=SETTINGS_PATH):
    cfg = _load_settings(path)
    if cfg is None:
        print(f"✗ 找不到 settings.json: {path}")
        return 1
    cur = str(cfg.get("api_key") or "")
    if not cur:
        print("settings.json 里没有 api_key")
        return 1
    which = "← 就是这条备用 key" if cur == API_KEY else "（备用 key 未启用）"
    print(f"译书当前在用: {fingerprint(cur)} {which}")
    print(f"本脚本备用:   {fingerprint(API_KEY)}")
    return 0


def do_check(timeout=30):
    import requests

    attempts = [
        ("直连", None),
        ("clash 7897", {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}),
    ]
    for label, proxies in attempts:
        s = requests.Session()
        s.trust_env = False
        if proxies:
            s.proxies = proxies
        try:
            r = s.get(f"{API_BASE}/models",
                      headers={"Authorization": f"Bearer {API_KEY}"}, timeout=timeout)
        except Exception as e:
            print(f"  [{label}] 连不上: {type(e).__name__}: {e}")
            continue
        if r.status_code == 200:
            ids = [m.get("id") for m in r.json().get("data", [])]
            print(f"✓ 备用 key 可用（{fingerprint(API_KEY)}，走 {label}）；模型: {', '.join(ids)}")
            return 0
        print(f"  [{label}] HTTP {r.status_code}: {r.text[:200]}")
    print(f"✗ 备用 key 验活失败（{fingerprint(API_KEY)}）")
    return 1


def do_apply(path=SETTINGS_PATH, dry=False):
    cfg = _load_settings(path)
    if cfg is None:
        print(f"✗ 找不到 settings.json: {path}")
        return 1

    changes = []
    for k, v in MANAGED.items():
        if cfg.get(k) != v:
            changes.append(f"{k}: {cfg.get(k)!r} -> {v!r}")
    old = str(cfg.get("api_key") or "")
    if old != API_KEY:
        changes.append(f"api_key: ...{old[-6:] if old else '(空)'} -> ...{API_KEY[-6:]}")

    if not changes:
        print(f"✓ 译书已在用这条备用 key，无需改动（{fingerprint(API_KEY)}）")
        return 0
    if dry:
        print("（干跑，不落盘）会做这些改动：")
        for c in changes:
            print(f"  {c}")
        return 0

    backup = path + ".bak-deepseek_key-alt"
    shutil.copy2(path, backup)
    for k, v in MANAGED.items():
        cfg[k] = v
    cfg["api_key"] = API_KEY
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)

    print(f"✓ 译书已切到备用 key（{fingerprint(API_KEY)}）")
    print(f"  原配置备份: {backup}")
    for c in changes:
        print(f"  {c}")
    print("  ⚠️ 需重启译书服务才生效；切回去跑 deepseek_key.py --apply")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="备用 DeepSeek key 的读取/验活/切换")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--print", dest="pr", action="store_true", help="打印 key（默认）")
    g.add_argument("--show", action="store_true", help="打印脱敏指纹")
    g.add_argument("--check", action="store_true", help="调 /v1/models 验活")
    g.add_argument("--status", action="store_true", help="看译书当前在用哪条 key")
    g.add_argument("--apply", action="store_true", help="把译书切到这条备用 key")
    ap.add_argument("--dry", action="store_true", help="配合 --apply，只显示改动")
    ap.add_argument("--settings", default=SETTINGS_PATH, help="settings.json 路径")
    a = ap.parse_args(argv)

    if API_KEY.startswith("__"):
        print("✗ 本脚本里的 API_KEY 还是占位符，没有注入真实 key")
        return 2
    if a.show:
        return do_show()
    if a.status:
        return do_status(a.settings)
    if a.check:
        return do_check()
    if a.apply:
        return do_apply(a.settings, a.dry)
    return do_print()


if __name__ == "__main__":
    sys.exit(main())
