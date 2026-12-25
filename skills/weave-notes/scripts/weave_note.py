#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""织 · 概念画布 —— 笔记库命令行（唯一实现）。

给所有 Agent 共用：优先走织启动器的本地 API（http://localhost:5179），
启动器没跑时直接读写 <WORKSPACE>\\NoteVault 下的 .weave.json。
结构与模板复用 weave_rebuild_lib（inspect_project / new_project）。

子命令：
    (库读写) status / list / info / read / save / new / delete / template / validate
    (模板与校验) init <主题/笔记名> --template blank|investigation [--force]
                 validate [路径...] [--strict] [--json]   # 不带路径=校验整个库

用法示例：
    C:\\py\\python.exe weave_note.py status
    C:\\py\\python.exe weave_note.py list --query 能源
    C:\\py\\python.exe weave_note.py info 政治经济/欧洲电力市场.weave.json
    C:\\py\\python.exe weave_note.py read 政治经济/欧洲电力市场.weave.json --out tmp.json
    C:\\py\\python.exe weave_note.py new 政治经济/新主题.weave.json --name 新主题
    C:\\py\\python.exe weave_note.py save 政治经济/新主题.weave.json --from tmp.json
    C:\\py\\python.exe weave_note.py init 主题/笔记名 --template blank
    C:\\py\\python.exe weave_note.py validate
    C:\\py\\python.exe weave_note.py validate 主题/笔记名.weave.json --strict
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

VAULT = Path(os.path.expandvars(os.environ.get("WEAVE_VAULT", r"<WORKSPACE>\NoteVault")))
API = os.environ.get("WEAVE_API", "http://localhost:5179").rstrip("/")

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# 技能目录里的部署副本通过回退路径找到 weave_rebuild_lib（两处为同一份文件）
_TOOLS_CANDIDATES = [
    Path(__file__).resolve().parent,
    Path(os.environ.get("WEAVE_TOOLS", r"<WORKSPACE>\agentworkplace3\tools")),
]
for _d in _TOOLS_CANDIDATES:
    if (_d / "weave_rebuild_lib.py").is_file() and str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

from weave_rebuild_lib import (  # noqa: E402
    TEMPLATES,
    inspect_project,
    new_project,
)


# ---------------- 基础 ----------------

def _fail(msg: str, code: int = 1):
    text = json.dumps({"ok": False, "error": str(msg)}, ensure_ascii=False) \
        if globals().get("_JSON_MODE") else f"错误：{msg}"
    print(text, file=sys.stderr)
    sys.exit(code)


_JSON_MODE = False


def _rel(raw: str, allow_add_suffix: bool = False) -> str:
    """校验并规范化笔记相对路径。"""
    raw = (raw or "").strip().replace("\\", "/")
    if allow_add_suffix and not raw.lower().endswith(".weave.json"):
        raw += ".weave.json"
    if not raw.lower().endswith(".weave.json"):
        _fail("文件名必须以 .weave.json 结尾")
    p = Path(raw)
    if p.is_absolute() or any(part == ".." for part in p.parts):
        _fail("只接受笔记库内的相对路径")
    for part in p.parts:
        if part in ("", "."):
            continue
        if part.startswith("."):
            _fail("目录/文件名不能以 . 开头（与织的 API 规则一致）")
        if any(ch in part for ch in ':*?"<>|'):
            _fail(f"路径含非法字符：{part}")
        if re.search(r"[<>]", part):
            _fail(f"路径含非法字符：{part}")
    return "/".join(part for part in p.parts if part not in ("", "."))


def _full(rel: str) -> Path:
    return (VAULT / rel).resolve()


def _in_vault(path: Path) -> bool:
    try:
        path.relative_to(VAULT.resolve())
        return True
    except ValueError:
        return False


def _api(method: str, path: str, payload=None, timeout=4.0):
    url = API + path
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8", "replace")
    return json.loads(body) if body.strip() else {}


def server_alive() -> bool:
    if API.strip().lower() in ("", "off", "0", "none", "false"):
        return False
    try:
        _api("GET", "/api/library/info", timeout=1.5)
        return True
    except Exception:
        return False


def _read_local(rel: str):
    p = _full(rel)
    if not _in_vault(p) or not p.is_file():
        _fail(f"笔记不存在：{p}")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _write_local(rel: str, project: dict, *, overwrite: bool = True) -> str:
    p = _full(rel)
    if not _in_vault(p):
        _fail("目标路径越出笔记库")
    if p.exists() and not overwrite:
        _fail(f"文件已存在：{p}；确认覆盖时才加 --force")
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + f".tmp-{os.getpid()}")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            json.dump(project, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, p)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass
    return str(p)


def load_note(rel: str):
    if server_alive():
        try:
            return _api("GET", "/api/library/file?file=" + urllib.parse.quote(rel))
        except Exception:
            pass
    return _read_local(rel)


def save_note(rel: str, project: dict) -> dict:
    if server_alive():
        try:
            return _api("POST", "/api/library/save", {"file": rel, "project": project})
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")
            _fail(f"API 拒绝保存：{detail}")
        except Exception:
            pass  # 服务半死时退回直接写
    path = _write_local(rel, project)
    return {"ok": True, "file": rel, "path": path, "via": "direct"}


def note_files(root: Path) -> list[Path]:
    return sorted(
        p for p in root.rglob("*.weave.json")
        if not any(part.startswith(".") for part in p.relative_to(root).parts)
    )


def scan_local():
    items = []
    if not VAULT.is_dir():
        return items
    for p in note_files(VAULT):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        rel = p.relative_to(VAULT).as_posix()
        items.append({
            "file": rel,
            "name": data.get("name") or p.name[:-len(".weave.json")],
            "id": data.get("id", ""),
            "boards": len(data.get("boards") or []),
            "entities": len(data.get("entities") or []),
            "updatedAt": data.get("updatedAt") or p.stat().st_mtime * 1000,
            "size": p.stat().st_size,
        })
    items.sort(key=lambda x: x["updatedAt"], reverse=True)
    return items


def emit(obj, as_json):
    if as_json:
        print(json.dumps(obj, ensure_ascii=False, indent=2))
    else:
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                print(f"{k}: {json.dumps(v, ensure_ascii=False)}")
            else:
                print(f"{k}: {v}")


# ---------------- 库读写子命令 ----------------

def cmd_status(args):
    alive = server_alive()
    items = []
    if alive:
        try:
            items = _api("GET", "/api/library").get("items", [])
        except Exception:
            alive = False
    if not alive:
        items = scan_local()
    emit({
        "server": alive,
        "api": API,
        "vault": str(VAULT),
        "vault_exists": VAULT.is_dir(),
        "count": len(items),
    }, args.json)


def cmd_list(args):
    alive = server_alive()
    items = []
    if alive:
        try:
            items = _api("GET", "/api/library").get("items", [])
        except Exception:
            alive = False
    if not alive:
        items = scan_local()
    if args.query:
        q = args.query.lower()
        items = [i for i in items
                 if q in i.get("file", "").lower() or q in i.get("name", "").lower()]
    emit({"server": alive, "vault": str(VAULT), "items": items}, args.json)


def cmd_info(args):
    rel = _rel(args.file)
    data = load_note(rel)
    boards = data.get("boards") or []
    entities = data.get("entities") or []
    cards = sum(len(b.get("cards") or []) for b in boards)
    links = sum(len(b.get("links") or []) for b in boards)
    story = data.get("story") or {}
    emit({
        "file": rel,
        "name": data.get("name"),
        "id": data.get("id"),
        "version": data.get("version"),
        "rootId": data.get("rootId"),
        "boards": len(boards),
        "board_list": [
            {"id": b.get("id"), "name": b.get("name"), "kind": b.get("kind"),
             "parentId": b.get("parentId"), "cards": len(b.get("cards") or []),
             "links": len(b.get("links") or [])}
            for b in boards
        ],
        "entities": len(entities),
        "entity_list": [{"id": e.get("id"), "name": e.get("name"), "type": e.get("type")}
                        for e in entities],
        "cards": cards,
        "links": links,
        "assets": len(data.get("assets") or {}),
        "story_notes": len(story.get("notes") or []),
        "updatedAt": data.get("updatedAt"),
    }, args.json)


def cmd_read(args):
    rel = _rel(args.file)
    data = load_note(rel)
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="\n")
        print(str(out))
    else:
        print(text)


def cmd_save(args):
    rel = _rel(args.file)
    if args.from_ == "-":
        text = sys.stdin.read()
    else:
        src = Path(args.from_)
        if not src.is_file():
            _fail(f"输入 JSON 不存在：{src}")
        text = src.read_text(encoding="utf-8")
    try:
        project = json.loads(text)
    except Exception as e:
        _fail(f"不是合法 JSON：{e}")
    errors, warnings = inspect_project(project, include_layout=True)
    if errors:
        _fail("项目结构不合格：\n  - " + "\n  - ".join(errors))
    project["updatedAt"] = int(time.time() * 1000)
    result = save_note(rel, project)
    out = {"ok": True, **result}
    if args.json:
        out["warnings"] = warnings
        emit(out, True)
    else:
        for w in warnings[:60]:
            print("  warning -", w, file=sys.stderr)
        if len(warnings) > 60:
            print(f"  ... 另有 {len(warnings) - 60} 个警告", file=sys.stderr)
        emit(out, False)


def _new_project_for(args, name: str) -> dict:
    template = getattr(args, "template", "blank") or "blank"
    if template not in TEMPLATES:
        _fail(f"未知模板 {template}，可选：{', '.join(TEMPLATES)}")
    return new_project(name, template)


def cmd_new(args):
    rel = _rel(args.file)
    name = args.name or rel.rsplit("/", 1)[-1][:-len(".weave.json")]
    if (_full(rel)).exists() and not getattr(args, "force", False):
        _fail(f"文件已存在：{rel}；确认覆盖时才加 --force")
    project = _new_project_for(args, name)
    errors, warnings = inspect_project(project, include_layout=True)
    if errors:
        _fail("模板生成的项目未通过校验：\n  - " + "\n  - ".join(errors))
    result = save_note(rel, project)
    emit({"ok": True, "file": rel, "name": name, **result}, args.json)


def cmd_init(args):
    rel = _rel(args.name, allow_add_suffix=True)
    if (_full(rel)).exists() and not args.force:
        _fail(f"文件已存在：{_full(rel)}；确认覆盖时才加 --force")
    name = rel.rsplit("/", 1)[-1][:-len(".weave.json")]
    project = _new_project_for(args, name)
    errors, warnings = inspect_project(project, include_layout=True)
    if errors:
        _fail("模板生成的项目未通过校验：\n  - " + "\n  - ".join(errors))
    save_note(rel, project)
    if args.json:
        emit({"ok": True, "file": rel, "template": args.template,
              "boards": len(project["boards"])}, True)
    else:
        print(f"模板：{args.template}；画布：{len(project['boards'])}")
        print(f"文件：{_full(rel)}")


def cmd_delete(args):
    rel = _rel(args.file)
    if server_alive():
        try:
            _api("POST", "/api/library/delete", {"file": rel})
            emit({"ok": True, "file": rel, "via": "api"}, args.json)
            return
        except Exception:
            pass
    p = _full(rel)
    if not _in_vault(p) or not p.is_file():
        _fail(f"笔记不存在：{p}")
    trash = VAULT / ".trash"
    trash.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    dest = trash / f"{stamp}-{p.name}"
    shutil.move(str(p), str(dest))
    emit({"ok": True, "file": rel, "trash": str(dest), "via": "direct"}, args.json)


def cmd_template(args):
    project = _new_project_for(args, args.name or "新笔记")
    print(json.dumps(project, ensure_ascii=False, indent=2))


def _collect_validate_targets(raw_paths: list[str]) -> list[Path]:
    if not raw_paths:
        return note_files(VAULT) if VAULT.is_dir() else []
    files: list[Path] = []
    for raw in raw_paths:
        path = Path(raw)
        if not path.is_absolute():
            candidate = VAULT / raw
            if not candidate.exists() and not raw.lower().endswith(".weave.json"):
                with_suffix = Path(str(candidate) + ".weave.json")
                if with_suffix.exists():
                    candidate = with_suffix
            path = candidate if candidate.exists() else Path(raw).resolve()
        if path.is_dir():
            files.extend(note_files(path))
        else:
            files.append(path)
    return sorted(set(files))


def cmd_validate(args):
    files = _collect_validate_targets(args.paths or [])
    total_errors = total_warnings = broken = 0
    results = []
    for path in files:
        try:
            project = json.loads(path.read_text(encoding="utf-8"))
            errors, warnings = inspect_project(project, include_layout=True)
        except (OSError, json.JSONDecodeError) as exc:
            errors, warnings = [f"读取失败：{exc}"], []
        total_errors += len(errors)
        total_warnings += len(warnings)
        if errors:
            broken += 1
        results.append({"file": str(path), "errors": errors, "warnings": warnings})
        if args.json:
            continue
        if errors or warnings:
            print(f"\n{path}")
        for error in errors[:20]:
            print("  error -", error)
        if len(errors) > 20:
            print(f"  ... 另有 {len(errors) - 20} 个错误")
        for warning in warnings[:20]:
            print("  warning -", warning)
        if len(warnings) > 20:
            print(f"  ... 另有 {len(warnings) - 20} 个警告")

    failed = total_errors or (args.strict and total_warnings)
    if args.json:
        emit({
            "ok": not failed,
            "files": len(files),
            "errors": total_errors,
            "warnings": total_warnings,
            "results": results,
        }, True)
    else:
        print(f"\n校验 {len(files)} 份笔记：{total_errors} 个结构错误，{total_warnings} 个布局/内容警告。")
    return 1 if failed else 0


# ---------------- 入口 ----------------

def main() -> int:
    global VAULT, API, _JSON_MODE
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="只输出 JSON")

    ap = argparse.ArgumentParser(description="织 · 概念画布 笔记库 CLI")
    ap.add_argument("--vault", type=Path, default=VAULT, help="笔记库根目录（默认 WEAVE_VAULT 或 <WORKSPACE>\\NoteVault）")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("status", help="检查启动器/笔记库", parents=[common])
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("list", help="列出笔记", parents=[common])
    p.add_argument("--query", help="按文件名/标题过滤")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("info", help="查看笔记概况", parents=[common])
    p.add_argument("file")
    p.set_defaults(func=cmd_info)

    p = sub.add_parser("read", help="输出笔记 JSON", parents=[common])
    p.add_argument("file")
    p.add_argument("--out")
    p.set_defaults(func=cmd_read)

    p = sub.add_parser("save", help="保存笔记（校验后写库）", parents=[common])
    p.add_argument("file")
    p.add_argument("--from", dest="from_", required=True, help="JSON 文件路径，- 表示 stdin")
    p.set_defaults(func=cmd_save)

    p = sub.add_parser("new", help="新建笔记（默认 blank 模板）", parents=[common])
    p.add_argument("file")
    p.add_argument("--name")
    p.add_argument("--template", choices=TEMPLATES, default="blank")
    p.add_argument("--force", action="store_true", help="覆盖已有文件")
    p.set_defaults(func=cmd_new)

    p = sub.add_parser("init", help="按推荐模板新建笔记", parents=[common])
    p.add_argument("name", help="库内相对路径，可省略 .weave.json")
    p.add_argument("--template", choices=TEMPLATES, default="blank")
    p.add_argument("--force", action="store_true", help="覆盖已有文件（仍会先校验新项目）")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("delete", help="删除笔记（移入 .trash）", parents=[common])
    p.add_argument("file")
    p.set_defaults(func=cmd_delete)

    p = sub.add_parser("validate", help="校验结构、引用、连线和卡片布局（不带路径=整库）", parents=[common])
    p.add_argument("paths", nargs="*", help="文件或目录；默认校验整个笔记库")
    p.add_argument("--strict", action="store_true", help="布局/内容警告也返回失败")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("template", help="打印模板骨架", parents=[common])
    p.add_argument("--name")
    p.add_argument("--template", choices=TEMPLATES, default="blank")
    p.set_defaults(func=cmd_template)

    args = ap.parse_args()
    VAULT = Path(os.path.expandvars(str(args.vault)))
    API = os.environ.get("WEAVE_API", "http://localhost:5179").rstrip("/")
    _JSON_MODE = bool(getattr(args, "json", False))
    try:
        return args.func(args) or 0
    except (OSError, ValueError, FileExistsError) as exc:
        _fail(exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
