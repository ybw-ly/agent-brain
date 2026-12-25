# -*- coding: utf-8 -*-
"""reference_measure.py — 从三视图参考图量出标定与轮廓，产出 reference_spec.json + 视图裁图。
用法: python reference_measure.py <ref.png> <out_dir> [target_height_cm=165]
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw

ref, out_dir = sys.argv[1], sys.argv[2]
H_CM = float(sys.argv[3]) if len(sys.argv) > 3 else 165.0
os.makedirs(out_dir, exist_ok=True)

im = Image.open(ref).convert("RGB")
W, H = im.size
a = np.asarray(im).astype(np.int16)
mx = a.max(2); mn = a.min(2)
fg = (mx < 190) | ((mx - mn) > 28)          # 排除白底与浅灰辅助线

# --- 连通域（2x 降采样上做 BFS，取最大三个全身人形）---
ds = 2
small = fg[::ds, ::ds]
sh, sw = small.shape
lab = np.zeros((sh, sw), dtype=np.int32)
cur = 0
comps = []
for y in range(sh):
    for x in range(sw):
        if small[y, x] and lab[y, x] == 0:
            cur += 1
            stack = [(y, x)]; lab[y, x] = cur
            minx = maxx = x; miny = maxy = y; area = 0
            while stack:
                cy, cx = stack.pop(); area += 1
                if cx < minx: minx = cx
                if cx > maxx: maxx = cx
                if cy < miny: miny = cy
                if cy > maxy: maxy = cy
                for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < sh and 0 <= nx < sw and small[ny, nx] and lab[ny, nx] == 0:
                        lab[ny, nx] = cur; stack.append((ny, nx))
            comps.append(dict(id=cur, area=area, x0=minx*ds, y0=miny*ds, x1=maxx*ds+ds-1, y1=maxy*ds+ds-1))
comps.sort(key=lambda c: -c['area'])
tall = [c for c in comps[:12] if (c['y1'] - c['y0']) > 0.6 * H]
tall = sorted(tall[:3], key=lambda c: c['x0'])
if len(tall) < 3:
    raise SystemExit(f"期望≥3 个全身人形连通域，只找到 {len(tall)}：{[ (c['x0'],c['y0'],c['x1'],c['y1']) for c in comps[:5]]}")

names = ["front", "side", "back"]
views = {}
for name, c in zip(names, tall):
    lab_full = (lab[c['y0']//ds:(c['y1']//ds)+1, c['x0']//ds:(c['x1']//ds)+1] == c['id'])
    # 该连通域在全分辨率上的包围盒
    x0, y0, x1, y1 = c['x0'], c['y0'], c['x1'], c['y1']
    pad = 8
    cx0 = max(0, x0 - pad); cy0 = max(0, y0 - pad); cx1 = min(W - 1, x1 + pad); cy1 = min(H - 1, y1 + pad)
    crop = im.crop((cx0, cy0, cx1 + 1, cy1 + 1))
    crop.save(os.path.join(out_dir, f"ref_{name}.png"))
    cw = cx1 - cx0 + 1; ch = cy1 - cy0 + 1
    m = np.zeros((ch, cw), dtype=bool)
    ys = np.arange(c['y0']//ds, c['y1']//ds + 1) * ds
    xs = np.arange(c['x0']//ds, c['x1']//ds + 1) * ds
    subm = fg[np.clip(ys, 0, H - 1)][:, np.clip(xs, 0, W - 1)]
    # 直接在裁图内取前景（连通域范围内不会有别人）
    m = fg[cy0:cy1 + 1, cx0:cx1 + 1].copy()
    # 裁掉孤立小噪点行
    left = np.full(ch, np.nan); right = np.full(ch, np.nan); width = np.full(ch, np.nan)
    for y in range(ch):
        xs_ = np.where(m[y])[0]
        if len(xs_) >= 2:
            left[y] = xs_.min(); right[y] = xs_.max(); width[y] = xs_.max() - xs_.min() + 1
    valid = ~np.isnan(width)
    r0, r1 = np.where(valid)[0][[0, -1]]
    views[name] = dict(x0=int(cx0), y0=int(cy0), x1=int(cx1), y1=int(cy1), w=int(cw), h=int(ch),
                       top=int(r0), bottom=int(r1), left=left, right=right, width=width, mask=m)

def runs(mask_row, min_gap=3):
    xs = np.where(mask_row)[0]
    if len(xs) == 0: return []
    out = []; s = xs[0]; p = xs[0]
    for x in xs[1:]:
        if x - p > min_gap:
            out.append((int(s), int(p))); s = x
        p = x
    out.append((int(s), int(p)))
    return out

front = views["front"]; side = views["side"]
fh = front["bottom"] - front["top"] + 1
px_per_cm = fh / H_CM

def band_val(v, t, half=3):
    yb = v["bottom"] - t * (v["bottom"] - v["top"])
    ys_ = [int(round(yb)) + d for d in range(-half, half + 1)]
    ys_ = [y for y in ys_ if 0 <= y < v["h"]]
    ws = [v["width"][y] for y in ys_ if not np.isnan(v["width"][y])]
    return float(np.mean(ws)) if ws else None

def frac_from_top(y): return (y - front["top"]) / fh
y_top = front["top"]; y_bot = front["bottom"]; wid = front["width"]

def minmax_width(f0, f1, mode):
    ys_ = np.arange(int(y_top + f0 * fh), int(y_top + f1 * fh))
    ys_ = [y for y in ys_ if 0 <= y < len(wid) and not np.isnan(wid[y])]
    vals = np.array([wid[y] for y in ys_])
    i = int(np.argmin(vals) if mode == "min" else np.argmax(vals))
    return int(ys_[i]), float(vals[i])

y_neck, w_neck = minmax_width(0.07, 0.17, "min")
# 肩：颈之后首次宽度超过颈宽 1.2 倍的行
y_sh = y_neck
for y in range(y_neck, int(y_top + 0.30 * fh)):
    if not np.isnan(wid[y]) and wid[y] >= 1.2 * w_neck:
        y_sh = y; break
# 腰/髋：本图手臂垂在两侧，外沿宽被手臂主导，改由先验给（标注 prior）
y_waist = int(y_top + 0.38 * fh)
y_hip = int(y_top + 0.50 * fh)
y_crotch = None
for y in range(int(y_top + 0.42 * fh), int(y_top + 0.75 * fh)):
    rr = [r for r in runs(front["mask"][y], 4) if r[1] - r[0] > 1]
    if len(rr) >= 2:
        ok = all(len([r for r in runs(front["mask"][yy], 4) if r[1] - r[0] > 1]) >= 2 for yy in range(y, min(y + 8, len(wid))))
        if ok: y_crotch = y; break
if y_crotch is None: y_crotch = int(y_top + 0.50 * fh)
y_knee, _ = minmax_width(0.58, 0.80, "min")
y_ankle, _ = minmax_width(0.84, 0.98, "min")

landmarks = [("head_top", y_top, False), ("neck", y_neck, False), ("shoulder", y_sh, False),
             ("waist", y_waist, True), ("hip", y_hip, True), ("crotch", y_crotch, False),
             ("knee", y_knee, False), ("ankle", y_ankle, False), ("foot_bottom", y_bot, False)]
lm_out = []
for n, y, prior in landmarks:
    lm_out.append(dict(name=n, y_px=int(y), frac_from_top=round(frac_from_top(y), 4),
                       height_from_foot_cm=round((front["bottom"] - y) / px_per_cm, 1),
                       frac_from_foot=round((front["bottom"] - y) / fh, 4), prior=prior))

bands = []
for k in range(20):
    t = (k + 0.5) / 20.0
    wf = band_val(front, t); ws_ = band_val(side, t)
    if wf is None or ws_ is None: continue
    bands.append(dict(t=round(t, 3), z_m=round(t * H_CM / 100.0, 4),
                      front_width_cm=round(wf / px_per_cm, 1),
                      side_depth_cm=round(ws_ / px_per_cm, 1)))

# --- 色板：右下角色卡块 ---
pal = []
try:
    y0r = int(H * 0.86); y1r = H
    x0r = int(W * 0.73); x1r = W
    region = a[y0r:y1r, x0r:x1r]
    m = (region.max(2) < 252) & ((255 * 3 - region.sum(2)) > 12)
    colr = m.sum(0)
    seg2 = []; ins = False
    for x in range(m.shape[1]):
        if colr[x] > 20 and not ins: ins = True; s = x
        elif colr[x] <= 20 and ins: ins = False; seg2.append((s, x - 1))
    if ins: seg2.append((s, m.shape[1] - 1))
    for (cx0, cx1) in seg2:
        if cx1 - cx0 < 20: continue
        sub = region[:, cx0:cx1 + 1]
        ys_ = np.where(m[:, cx0:cx1 + 1].sum(1) > (cx1 - cx0) * 0.5)[0]
        if len(ys_) < 10: continue
        med = np.median(sub[ys_[len(ys_)//4: 3*len(ys_)//4], :, :].reshape(-1, 3), axis=0).astype(int)
        pal.append("#%02x%02x%02x" % tuple(int(v) for v in med))
except Exception as e:
    pal = []

spec = dict(
    source=ref, image_size=[W, H], target_height_cm=H_CM,
    view_boxes={k: dict(x0=v["x0"], y0=v["y0"], x1=v["x1"], y1=v["y1"]) for k, v in views.items()},
    view_px={k: dict(w=v["w"], h=v["h"], top=v["top"], bottom=v["bottom"]) for k, v in views.items()},
    front_height_px=int(fh), px_per_cm=round(px_per_cm, 4),
    landmarks=lm_out, bands=bands, palette=pal,
    notes=[
        "视图按连通域取三个全身人形；front=最左，side=中间，back=右",
        "landmarks 由轮廓宽度启发式自动取（颈/腰=局部最窄，肩/髋=局部最宽，裆=双腿分离首行，膝/踝=腿段局部最窄），需人工复核",
        "bands 的正视宽=该高度最外沿（含手臂/发/裙），侧视深=侧视最外沿；blockout 用椭圆截面近似",
        "图含辅助线；已用 (max<190)|(max-min>28) 排除白底与浅灰线",
    ],
)
with open(os.path.join(out_dir, "reference_spec.json"), "w", encoding="utf-8") as f:
    json.dump(spec, f, ensure_ascii=False, indent=1)

ann = im.copy(); d = ImageDraw.Draw(ann)
colors = {"head_top": (255, 0, 0), "neck": (0, 150, 0), "shoulder": (0, 0, 255), "waist": (255, 140, 0),
          "hip": (160, 0, 200), "crotch": (0, 160, 160), "knee": (200, 0, 100), "ankle": (90, 90, 90), "foot_bottom": (255, 0, 0)}
for n, y, _prior in landmarks:
    yy = front["y0"] + y
    d.line([(front["x0"] - 10, yy), (front["x0"] + front["w"] + 10, yy)], fill=colors.get(n, (120, 120, 120)), width=2)
    d.text((front["x0"] - 10, yy - 12), n, fill=colors.get(n, (120, 120, 120)))
ann.save(os.path.join(out_dir, "reference_annotated.png"))
print(json.dumps({k: spec[k] for k in ("image_size", "front_height_px", "px_per_cm", "palette")}, ensure_ascii=False))
print("view_px:", spec["view_px"])
for l in lm_out: print(" ", l)
print("bands:", len(bands), "first:", bands[0], "last:", bands[-1])
