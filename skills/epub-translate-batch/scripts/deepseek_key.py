#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""译书（epub-translator）DeepSeek API key 的唯一存放处。

这个文件是**刻意**把 key 内嵌进来的：Cherry Studio 的 cherrystudio.sqlite
被安全策略挡住读不了，FACT.md 里也不再记 key，所以这里是唯一权威来源。

key 是用户提供的「非推理翻译用」那条（译书把它和 reasoning_effort="none"
搭配使用，deepseek-v4-flash 是推理模型，不关思考链成本会涨 87 倍）。

用法:
    C:/py/python.exe scripts/deepseek_key.py              # 打印 key（默认）
    C:/py/python.exe scripts/deepseek_key.py --apply      # 写回译书 settings.json
    C:/py/python.exe scripts/deepseek_key.py --check      # 打 /v1/models 验活
    C:/py/python.exe scripts/deepseek_key.py --show       # 打印脱敏指纹

也可以当模块导入: from deepseek_key import API_KEY
"""

import argparse
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# --------------------------------------------------------------------------
# key 本身（勿外传；改 key 只改这一行，两个 skill 副本要同步）
# --------------------------------------------------------------------------
API_KEY = "<REDACTED_API_KEY>"

API_BASE = "https://api.deepseek.com/v1"
MODEL = "deepseek-v4-flash"

# 译书工作台的配置文件
SETTINGS_PATH = r"<WORKSPACE>\agentworkplace2\epub-translator\data\settings.json"

# --apply 时会被写入/校正的字段（其余字段原样保留）
MANAGED = {
    "provider": "deepseek",
    "api_base": API_BASE,
    "model": MODEL,
    "reasoning_effort": "none",  # 必须保留，见文件头说明
}


def fingerprint(key=None):
    """脱敏指纹：长度 + 尾 6 位。用于在不泄露 key 的前提下核对是哪一条。"""
    key = key or API_KEY
    return f"len={len(key)} tail={key[-6:]}"


def do_print():
    print(API_KEY)


def do_show():
    print(fingerprint())


def do_apply(path=SETTINGS_PATH):
    if not os.path.exists(path):
        print(f"✗ 找不到 settings.json: {path}")
        print("  （译书工作台搬家了？改脚本里的 SETTINGS_PATH）")
        return 1

    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)

    changes = []
    for k, v in MANAGED.items():
        if cfg.get(k) != v:
            changes.append(f"{k}: {cfg.get(k)!r} -> {v!r}")
            cfg[k] = v
    if cfg.get("api_key") != API_KEY:
        changes.append(f"api_key: ...{str(cfg.get('api_key'))[-6:]} -> ...{API_KEY[-6:]}")
        cfg["api_key"] = API_KEY

    if not changes:
        print(f"✓ settings.json 无需改动（{fingerprint()}）")
        return 0

    backup = path + ".bak-deepseek_key"
    shutil.copy2(path, backup)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)

    print(f"✓ 已写入 {path}")
    print(f"  备份: {backup}")
    for c in changes:
        print(f"  {c}")
    print("  ⚠️ 译书服务需重启才生效（改 settings.json 不会热加载）")
    return 0


def do_check(key=None, timeout=30):
    """打 /v1/models 验活。先直连，失败再走 clash 7897。"""
    try:
        import requests
    except ImportError:
        print("✗ 需要 requests（用 C:/py/python.exe 跑本脚本）")
        return 1

    key = key or API_KEY
    attempts = [
        ("直连", False, None),
        ("clash 7897", False, {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}),
    ]
    last = None
    for label, trust_env, proxies in attempts:
        s = requests.Session()
        s.trust_env = trust_env
        if proxies:
            s.proxies = proxies
        try:
            r = s.get(
                f"{API_BASE}/models",
                headers={"Authorization": f"Bearer {key}"},
                timeout=timeout,
            )
        except Exception as e:
            print(f"  [{label}] 连不上: {type(e).__name__}: {e}")
            last = 1
            continue
        if r.status_code == 200:
            ids = [m.get("id") for m in r.json().get("data", [])]
            print(f"✓ key 可用（{fingerprint(key)}，走 {label}）；模型: {', '.join(ids)}")
            return 0
        print(f"  [{label}] HTTP {r.status_code}: {r.text[:200]}")
        last = 1
    print(f"✗ key 验活失败（{fingerprint(key)}）")
    return last or 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="译书 DeepSeek key 的读取/写回/验活")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--print", dest="do_print", action="store_true", help="打印 key（默认）")
    g.add_argument("--show", action="store_true", help="打印脱敏指纹")
    g.add_argument("--apply", action="store_true", help="写回译书 settings.json")
    g.add_argument("--check", action="store_true", help="调 /v1/models 验活")
    ap.add_argument("--settings", default=SETTINGS_PATH, help="settings.json 路径")
    args = ap.parse_args(argv)

    if API_KEY.startswith("__"):
        print("✗ 本脚本里的 API_KEY 还是占位符，没有注入真实 key")
        return 2

    if args.show:
        do_show()
        return 0
    if args.apply:
        return do_apply(args.settings)
    if args.check:
        return do_check()
    do_print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
