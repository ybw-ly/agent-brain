# -*- coding: utf-8 -*-
"""
weave2tencent — 织笔记(.weave.json) → 腾讯文档可导入产物 + 双机审(隐私/剧透)
产物: <note>_<mode>.md / .html(自包含) / .docx(腾讯文档"导入本地文件"主路径) / 审计_*.md
纪律: 对笔记库只读; 不联网; 不碰凭据; 内嵌图片默认拦截(--allow-assets 显式放行);
      docx 清除作者/修订者等元数据再落盘; 玩家版=板级配置剔除+干线卡剪枝+剧透卡剔除+残留嫌疑报告。
"""
import argparse, html as ihtml, json, os, re, sys, time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

VAULT = Path(os.environ.get("WEAVE_VAULT", "<WORKSPACE>/NoteVault")).resolve()
OUT_ROOT = Path("<WORKSPACE>/wor3/deliverables/weave-publish")
CFG_CANDIDATES = [
    Path(__file__).resolve().parent.parent / "players_filter.json",
    Path(__file__).resolve().parent / "players_filter.json",
]

PRIVACY_RULES = [
    ("本地路径泄露", re.compile(r"[A-Za-z]:[\\/][^\"'\s<>]{2,60}|file://|/Users/")),
    ("网络链接", re.compile(r"https?://[^\"'\s<>]{3,120}")),
    ("邮箱", re.compile(r"[A-Za-z0-9._+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]{2,}")),
    ("长数字串(手机/QQ号风险)", re.compile(r"\d{7,}")),
    ("凭据词", re.compile(r"api[_-]?key|apikey|sk-[A-Za-z0-9]|token|password|secret|口令", re.I)),
    ("现实联络词", re.compile(r"微信号|QQ号|支付宝|银行卡|身份证|手机号")),
]
SPOILER_RE = re.compile(
    "真相|其实是|实际上|内鬼|假身份|幕后|预埋|下回合|下次|预告|等玩家|玩家不知道|"
    "骗玩家|误导|骰|san ?检|理智|成功率|判定|结局|收尾|复盘"
)
DEFAULT_BOARD_EXCLUDE_RE = "主线|暗线|悬念|线索链|KP|下次查|预告"
TRUTH_SIGNAL_RE = re.compile(
    "真公爵|假公爵|伪装|终局|唯一血脉|杀死|主使|真实身份|卧底|身份是|其实是|取代|"
    "实际统治|制胜|抓捕|真凶"
)
NAME_TRUTH_RE = re.compile(r"真|假|内鬼|幕后")
ENT_TAG = {"person": "人物", "place": "地点", "org": "组织", "event": "事件", "concept": "概念"}


def sanitize(name, maxlen=40):
    name = re.sub(r'[\\/:*?"<>|\r\n]+', "_", name).strip(" ._")
    return name[:maxlen] or "note"


def html_lines(s):
    if not s:
        return []
    s = re.sub(r"</(?:div|p)>", "\n", s)
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"</?(b|strong)>", "**", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = ihtml.unescape(s).replace(u"\u00A0", " ")
    lines = [ln.strip() for ln in s.split("\n")]
    return [ln for ln in lines if ln]


def first_line(s, limit=30):
    ls = html_lines(s)
    t = ls[0] if ls else ""
    t = t.replace("**", "").replace("*", "")
    return (t[:limit].strip() or "(空卡)")


def load_cfg():
    for cand in CFG_CANDIDATES:
        if cand.exists():
            try:
                return json.load(open(cand, encoding="utf-8"))
            except Exception:
                pass
    return {}


def resolve_note(rel_path):
    p = (VAULT / rel_path).resolve()
    if not (str(p).startswith(str(VAULT)) and p.name.endswith(".weave.json")):
        raise SystemExit(f"[拒] 路径必须在笔记库内且以 .weave.json 结尾: {rel_path}")
    if ".." in Path(rel_path).parts or any(pp.startswith(".") for pp in Path(rel_path).parts):
        raise SystemExit(f"[拒] 非法相对路径: {rel_path}")
    if not p.exists():
        raise SystemExit(f"[拒] 笔记不存在: {p}")
    return p


def load_note(p):
    d = json.load(open(p, encoding="utf-8"))
    if d.get("version") != 3:
        raise SystemExit(f"[拒] 仅支持 version 3(该文件 {d.get('version')})")
    return d


def rel(p):
    return str(p).replace(str(VAULT), "", 1).lstrip("\\/").replace("\\", "/")


def collect_texts(d):
    out = []
    for b in d["boards"]:
        out.append((b.get("name", ""), "(板概要)", b.get("summary", "") or ""))
        for c in b.get("cards", []):
            if c.get("kind") == "text":
                out.append((b.get("name", ""), first_line(c.get("html", "")), c.get("html", "")))
        for ln in b.get("links", []):
            out.append((b.get("name", ""), "(连线)", f"连线标签: {ln.get('label', '')}"))
    for e in d["entities"]:
        out.append(("(实体表)", e.get("name", ""), e.get("name", "") + " " + " ".join(e.get("aliases", []))))
    return out


def privacy_hits(d):
    hits = []
    n_assets = len(d.get("assets", {}) or {})
    for where, title, text in collect_texts(d):
        for rule_name, rx in PRIVACY_RULES:
            for m in rx.finditer(text):
                hits.append((rule_name, where, title, m.group(0)[:60]))
    if n_assets:
        hits.append(("内嵌图片(dataURL)", "(全库)", f"共 {n_assets} 张，需逐张人工过目后 --allow-assets", "data:image ..."))
    return hits


def spoiler_flags(d):
    flagged = []
    for b in d["boards"]:
        for c in b.get("cards", []):
            if c.get("kind") != "text":
                continue
            raw = first_line(c.get("html", ""))
            body = ihtml.unescape(re.sub(r"<[^>]+>", " ", c.get("html", "")))
            ms = sorted({m.group(0) for m in SPOILER_RE.finditer(raw + " " + body)})
            if ms:
                flagged.append((b.get("name", ""), raw, ",".join(ms[:6])))
    return flagged


def filter_boards(d, mode, override_excludes, cfg):
    boards = d["boards"]
    if mode == "full":
        return list(boards), [], []
    excl_rx = DEFAULT_BOARD_EXCLUDE_RE
    per_note = cfg.get(d.get("id", ""), {})
    if per_note.get("exclude_board_regex"):
        excl_rx = per_note["exclude_board_regex"]
    named = set(per_note.get("exclude_boards", []))
    for extra in (override_excludes or "").split(","):
        e = extra.strip()
        if e:
            named.add(e)
    rx = re.compile(excl_rx) if excl_rx else None
    keep_ids = {d.get("rootId")}
    dropped = []
    for b in boards:
        if b["id"] == d.get("rootId"):
            continue
        nm = b.get("name", "")
        reason = None
        if nm in named:
            reason = "配置点名剔除"
        elif rx and rx.search(nm):
            reason = f"命中板级剔则 /{excl_rx}/"
        if reason:
            dropped.append((nm, reason))
        else:
            keep_ids.add(b["id"])
    kept, card_dropped = [], []
    dropped_names = {nm for nm, _ in dropped}
    for b in boards:
        if b["id"] not in keep_ids:
            continue
        is_root = b["id"] == d.get("rootId")
        keep_cards = []
        for c in b.get("cards", []):
            if c.get("kind") != "text":
                card_dropped.append((b.get("name", ""), "[图片卡]", "默认不导出，需人工核图后用 full 模式"))
                continue
            raw = first_line(c.get("html", ""))
            plain = ihtml.unescape(re.sub(r"<[^>]+>", " ", c.get("html", "")))
            if SPOILER_RE.search(raw) or SPOILER_RE.search(plain):
                card_dropped.append((b.get("name", ""), raw, "命中剧透标记"))
                continue
            if is_root:
                m = re.search(r"下钻[:：]\s*([^\n-]+)", plain)
                target = m.group(1).strip() if m else ""
                if target and any(target in dn or dn in target for dn in dropped_names):
                    card_dropped.append((b.get("name", ""), raw, "干线卡对应板已剔"))
                    continue
            keep_cards.append(c)
        nb = dict(b)
        nb["cards"] = keep_cards
        ids = {c["id"] for c in keep_cards}
        nb["links"] = [l for l in b.get("links", []) if l.get("from") in ids and l.get("to") in ids]
        kept.append(nb)
    return kept, dropped, card_dropped


def truth_signals(boards):
    hits = []
    for b in boards:
        for c in b.get("cards", []):
            if c.get("kind") != "text":
                continue
            body = ihtml.unescape(re.sub(r"<[^>]+>", " ", c.get("html", "")))
            ms = sorted({m.group(0) for m in TRUTH_SIGNAL_RE.finditer(body)})
            if ms:
                hits.append((b.get("name", ""), first_line(c.get("html", "")), ",".join(ms[:6])))
    return hits


def build_card_index(d, boards):
    ent = {e["id"]: e for e in d["entities"]}
    idx = {}
    for b in boards:
        for c in b.get("cards", []):
            eid = c.get("entityId")
            if eid and eid in ent:
                e = ent[eid]
                idx[c["id"]] = {"tag": ENT_TAG.get(e.get("type", ""), "概念"),
                                "title": e.get("name", ""), "body": c.get("html", "")}
            else:
                ls = html_lines(c.get("html", ""))
                t = ls[0].strip("*").strip() if ls else ""
                if not t:
                    t = first_line(c.get("html", ""))
                idx[c["id"]] = {"tag": "", "title": t[:40], "body": c.get("html", "")}
    return idx


def referenced_entities(d, boards):
    ids = set()
    for b in boards:
        for c in b.get("cards", []):
            if c.get("entityId"):
                ids.add(c["entityId"])
    return [e for e in d["entities"] if e["id"] in ids]


def render_md(note, boards, mode):
    players = (mode == "players")
    out = [f"# {note.get('name', '')}", ""]
    ents = sorted(referenced_entities(note, boards), key=lambda e: (ENT_TAG.get(e.get("type", ""), "概念"), e.get("name", "")))
    if players:
        ents = [e for e in ents if not NAME_TRUTH_RE.search(e.get("name", ""))]
    index_lines = []
    if ents:
        bytype = {}
        for e in ents:
            bytype.setdefault(ENT_TAG.get(e.get("type", ""), "概念"), []).append(e)
        order = ["人物", "地点", "组织", "事件", "概念"]
        index_lines.append("## 速查目录")
        index_lines.append("")
        for tag in [t for t in order if bytype.get(t)]:
            parts = []
            for e in bytype[tag]:
                nm = e.get("name", "")
                if not players and e.get("aliases"):
                    nm += f"（{'/'.join(e['aliases'])}）"
                parts.append(nm)
            index_lines.append(f"- 【{tag}】{'、'.join(parts)}")
    for b in boards:
        period = b.get("period") or {}
        hdr = b.get("name", "")
        lab = period.get("label", "")
        if lab and ("~" in lab or "->" in lab):
            hdr += f"（{lab}）"
        else:
            seg = " / ".join(x for x in (period.get("start"), period.get("end"), lab) if x)
            if seg:
                hdr += f"（{seg}）"
        out.append(f"## {hdr}")
        out.append("")
        idx = build_card_index(note, [b])
        for c in b.get("cards", []):
            info = idx[c["id"]]
            head = (f"【{info['tag']}】" if info["tag"] else "") + info["title"]
            out.append(f"### {head}")
            for ln in html_lines(info.get("body", "")):
                if ln.strip("*").strip() == info["title"]:
                    continue
                if ln.startswith("→") and "下钻" in ln:
                    continue
                if ln.startswith("·") or ln.startswith("- "):
                    out.append("- " + ln.lstrip("·- ").strip())
                else:
                    out.append(ln)
            out.append("")
        links = []
        for l in b.get("links", []):
            a, bt = idx.get(l.get("from")), idx.get(l.get("to"))
            if a and bt and a["title"] != bt["title"]:
                lab2 = f"（{l['label']}）" if l.get("label") else ""
                links.append(f"- {a['title']} →{lab2} {bt['title']}")
        if links:
            out.append(f"### 关系（{len(links)}）")
            out.extend(links)
            out.append("")
    if index_lines:
        out.append("")
        out.extend(index_lines)
    return "\n".join(out).rstrip() + "\n"


def render_html(note_name, md):
    body, in_li = [], False
    for ln in md.split("\n"):
        esc = ihtml.escape(ln)
        esc = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc)
        if ln.startswith("- "):
            if not in_li:
                body.append("<ul>")
                in_li = True
            body.append(f"<li>{esc[2:]}</li>")
            continue
        if in_li:
            body.append("</ul>")
            in_li = False
        if ln.startswith("# "):
            body.append(f"<h1>{esc[2:]}</h1>")
        elif ln.startswith("## "):
            body.append(f"<h2>{esc[3:]}</h2>")
        elif ln.startswith("### "):
            body.append(f"<h3>{esc[4:]}</h3>")
        elif ln.strip() == "":
            body.append("")
        else:
            body.append(f"<p>{esc}</p>")
    if in_li:
        body.append("</ul>")
    css = ("body{font-family:'Microsoft YaHei',system-ui,sans-serif;max-width:860px;margin:24px auto;"
           "padding:0 16px;color:#222;line-height:1.65}h1{border-bottom:2px solid #8b7cf6;padding-bottom:6px}"
           "h2{color:#5b4bc4;border-bottom:1px solid #ddd}ul{margin:4px 0;padding-left:22px}p{margin:4px 0}")
    return ("<!DOCTYPE html><html lang=zh><head><meta charset=utf-8>"
            "<meta http-equiv=Content-Security-Policy content=\"default-src 'none'; style-src 'unsafe-inline'\">"
            f"<title>{ihtml.escape(note_name)}</title><style>{css}</style></head><body>"
            + "\n".join(body) + "</body></html>")


def render_docx(note_name, md, path):
    import docx
    from docx.shared import Pt
    document = docx.Document()
    cp = document.core_properties
    cp.author = ""
    cp.last_modified_by = ""
    cp.title = note_name
    cp.comments = ""
    document.add_heading(note_name, level=0)
    for line in md.split("\n"):
        if line.startswith("# "):
            continue
        if line.startswith("## "):
            document.add_heading(line[3:], level=1)
        elif line.startswith("### "):
            document.add_heading(line[4:], level=2)
        elif line.startswith("**") and line.endswith("**") and len(line) > 4:
            p = document.add_paragraph()
            r = p.add_run(line.strip("*").strip())
            r.bold = True
        elif line.startswith("- "):
            p = document.add_paragraph(style="List Bullet")
            _add_inline(p, line[2:])
        elif line.strip() == "":
            continue
        else:
            p = document.add_paragraph()
            _add_inline(p, line)
    try:
        st = document.styles["Normal"]
        st.font.name = "Microsoft YaHei"
        st.font.size = Pt(10.5)
    except Exception:
        pass
    document.save(str(path))


def _add_inline(p, text):
    pos = 0
    for m in re.finditer(r"\*\*(.+?)\*\*", text):
        if m.start() > pos:
            p.add_run(text[pos:m.start()])
        r = p.add_run(m.group(1))
        r.bold = True
        pos = m.end()
    if pos < len(text):
        p.add_run(text[pos:])


MANUAL_STEPS = """1. 打开 docs.qq.com，左上角【新建】→【导入本地文件】→ 选择 .docx，等它转成在线文档。
2. 右上角【分享】→ 文档设置：
   · 获得链接的人 = 可查看（可评论）；编辑权限逐个邀请群成员，不要直接开全员可编辑。
   · 高级设置：勾选禁止复制 / 下载 / 打印；有效期 30 天；可加固定密码。
3. 复制链接发进群，同时提醒：链接不要转发出群。
4. 笔记更新后再推：重新生成 docx → 同一入口导入新文档；旧文档留档或继续共用（由群主自己提醒群友看新版）。"""


def write_audit(out_dir, note, mode, kept_n, total_n, dropped, card_dropped, priv_hits, files, signals):
    L = [f"# 推送审计报告：{note.get('name', '')}（{mode}）", ""]
    L.append(f"- 来源笔记 id：{note.get('id', '')}（本报告留在本地，不上传）")
    L.append(f"- 导出画布：{kept_n} / {total_n} 张；生成时点：{time.strftime('%Y-%m-%d %H:%M')}")
    L.append("")
    L.append("## 一、隐私机审")
    if priv_hits:
        L.append("| 类型 | 板 | 卡 | 片段 |")
        L.append("|---|---|---|---|")
        for rule, where, t, frag in priv_hits[:40]:
            L.append(f"| {rule} | {where[:14]} | {t[:14]} | {frag} |")
        L.append("")
        L.append("**结论：有隐私异常，禁止直接推送；处理完或确认误报后 --force 重出。**")
    else:
        L.append("未检出：本地路径 / URL / 邮箱 / 长数字串 / 凭据词 / 现实联络词 / 内嵌图片。")
    L.append("")
    L.append("## 二、剧透处理")
    if mode == "players":
        L.append("剔除板：")
        for nm, why in dropped:
            L.append(f"- {nm}（{why}）")
        L.append("")
        L.append(f"剔除卡：{len(card_dropped)} 张")
        for bname, title, why in card_dropped:
            L.append(f"- 【{bname}】{title}（{why}）")
        L.append("")
        L.append("## 三、残留真相嫌疑（机检建议层，发群前逐条人工裁决！）")
        if signals:
            for bname, title, sig in signals:
                L.append(f"- 【{bname}】{title} ← 命中：{sig}")
            L.append("")
            L.append("**命中≠一定剧透，但发群前要逐一判断；整体性提醒：该笔记若是 KP 全局导图（含主线分支结构），机械过滤不能当作免责，逐板过目；另外 kept 板里的关系箭头（如“同一保护伞”）本身可能就是谜底，同样逐条裁决。**")
        else:
            L.append("未检出（关键词层）——仍建议扫一遍全文。")
    else:
        L.append(f"全量模式：含 KP 视角，剧透不可回收。机检剧透标记卡 {len(card_dropped)}（提示，不拦截）：")
        for bname, title, why in card_dropped[:25]:
            L.append(f"- 【{bname}】{title}（{why}）")
    L.append("")
    L.append("## 四、推送步骤（手动 / 浏览器代建同此路径）")
    L.append(MANUAL_STEPS)
    L.append("")
    L.append("## 五、产物")
    for f in files:
        L.append(f"- {f}")
    L.append("")
    L.append("> 纪律：链接不发群外；不做内网穿透；不在任何自动化里保存 QQ/微信登录态；云端共创与 NoteVault 主库是两个版本，回流需人工合并。")
    p = out_dir / f"审计_{sanitize(note.get('name', ''))}_{mode}.md"
    p.write_text("\n".join(L), encoding="utf-8")
    return p


def do_push(note_rel, mode, title_override, exclude_boards, allow_assets, out_arg, force, split):
    p = resolve_note(note_rel)
    d = load_note(p)
    cfg = load_cfg()
    priv = privacy_hits(d)
    blocking = [h for h in priv if not h[0].startswith("内嵌图片")]
    if blocking and not force:
        print("[挡] 隐私机审未过：")
        for rule, where, t, frag in blocking[:20]:
            print(f"     {rule} @ {where} › {t} › {frag}")
        print("     处理后重跑；确属误报（如板块里引用了无关悬念词）可 --force。")
        return 2
    assets = len(d.get("assets", {}) or {})
    if assets and not allow_assets:
        print(f"[挡] 笔记含 {assets} 张内嵌图片，须逐张人工过目后加 --allow-assets（且 players 模式仍不导图）。")
        return 3
    title = title_override or d.get("name", "")
    kept, dropped, card_dropped = filter_boards(d, mode, exclude_boards, cfg)
    signals = truth_signals(kept) if mode == "players" else spoiler_flags(d)
    md = render_md({**d, "name": title}, kept, mode)
    ts = time.strftime("%Y%m%d-%H%M%S")
    out_dir = Path(out_arg) if out_arg else OUT_ROOT / f"{sanitize(title)}_{mode}_{ts}"
    out_dir.mkdir(parents=True, exist_ok=True)
    files = []
    fp_md = out_dir / f"{sanitize(title)}_{mode}.md"
    fp_md.write_text(md, encoding="utf-8")
    files.append(str(fp_md))
    fp_html = out_dir / f"{sanitize(title)}_{mode}.html"
    fp_html.write_text(render_html(title, md), encoding="utf-8")
    files.append(str(fp_html))
    try:
        fp_docx = out_dir / f"{sanitize(title)}_{mode}.docx"
        render_docx(title, md, fp_docx)
        files.append(str(fp_docx))
    except Exception as e:
        print(f"[警告] docx 生成失败（{e}）；腾讯导入没有 docx 时可改用 md 手动粘贴。")
    if split:
        for i, b in enumerate(kept, 1):
            b_md = render_md({**d, "name": title}, [b], mode)
            bname = sanitize(re.sub(r"\s+", "_", b.get("name", "")), 24) or f"board{i}"
            fp_b = out_dir / f"{i:02d}_{bname}_{mode}.docx"
            try:
                render_docx(f"{title} · {b.get('name', '')}", b_md, fp_b)
                files.append(str(fp_b))
            except Exception as e:
                print(f"[警告] 分画布 docx 失败：{b.get('name','')}（{e}）")
    audit = write_audit(out_dir, {**d, "name": title}, mode, len(kept), len(d["boards"]),
                        dropped, card_dropped, priv, files, signals)
    files.append(str(audit))
    print(f"[完成] 产物与审计 → {out_dir}")
    for f in files:
        print("       -", f)
    print()
    print("下步：发群前先过目 审计_*.md（隐私机审 + 剔除清单 + 残留真相嫌疑）。")
    print("      推送：说『推进跑团群』走会话内浏览器代建；或按审计报告的手动步骤自推。")
    return 0


def do_audit(note_rel, mode):
    p = resolve_note(note_rel)
    d = load_note(p)
    priv = privacy_hits(d)
    sp = spoiler_flags(d)
    cfg = load_cfg()
    kept, dropped, card_dropped = filter_boards(d, mode, "", cfg)
    sig = truth_signals(kept) if mode == "players" else []
    print(f"笔记：{d.get('name', '')}（{rel(p)}）")
    print(f"板/实体/卡：{len(d['boards'])} / {len(d['entities'])} / {sum(len(b.get('cards', [])) for b in d['boards'])}")
    print(f"隐私命中：{len(priv)}")
    for rule, where, t, frag in priv[:15]:
        print(f"  · {rule} @ {where} › {t} › {frag}")
    print(f"剧透标记卡（全量视角）：{len(sp)} 张")
    if mode == "players":
        print(f"玩家模式将保留 板{len(kept)}/{len(d['boards'])}、剔 {len(card_dropped)} 卡、残留嫌疑 {len(sig)} 处")
        for nm, why in dropped:
            print(f"  - 剔板：{nm}（{why}）")
        for bname, title, ms in sig[:10]:
            print(f"  ? 残留嫌疑：【{bname}】{title} ← {ms}")
    return 0


def do_list():
    for p in sorted(VAULT.rglob("*.weave.json")):
        if ".trash" in p.parts or "_docs" in p.parts:
            continue
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception as e:
            print(f"- [读失败] {p.name}: {e}")
            continue
        n_sp = len(spoiler_flags(d))
        n_pr = len(privacy_hits(d))
        upd = time.strftime("%m-%d %H:%M", time.localtime(d.get("updatedAt", 0) / 1000))
        flag = "⚠" if n_pr else "✓"
        n_cards = sum(len(b.get("cards", [])) for b in d["boards"])
        print(f"{flag} {rel(p)} | 板{len(d['boards'])} 实{len(d['entities'])} 卡{n_cards} | 剧透{n_sp} 隐私{n_pr} | {upd}")


def main():
    ap = argparse.ArgumentParser(prog="weave2tencent", description="织笔记 → 腾讯文档产物 + 机审")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    a = sub.add_parser("audit")
    a.add_argument("note")
    a.add_argument("--mode", choices=["full", "players"], default="players")
    pu = sub.add_parser("push")
    pu.add_argument("note")
    pu.add_argument("--mode", choices=["full", "players"], default="players")
    pu.add_argument("--title")
    pu.add_argument("--exclude-boards", default="")
    pu.add_argument("--allow-assets", action="store_true")
    pu.add_argument("--out")
    pu.add_argument("--split", action="store_true", help="每张画布单独出一份 docx")
    pu.add_argument("--force", action="store_true")
    args = ap.parse_args()
    if args.cmd == "list":
        sys.exit(do_list())
    if args.cmd == "audit":
        sys.exit(do_audit(args.note, args.mode))
    if args.cmd == "push":
        sys.exit(do_push(args.note, args.mode, args.title, args.exclude_boards, args.allow_assets, args.out, args.force, args.split))


if __name__ == "__main__":
    main()
