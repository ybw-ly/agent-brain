# -*- coding: utf-8 -*-
"""voxel_shell.py — 三视图剪影体素雕刻（visual hull）：voxel 中心投影到正/侧/背三张剪影，全在内则保留。
输出 occupied→boundary 的四边形网格 OBJ。
用法: python voxel_shell.py <views_dir> <out_dir> [voxel_cm=2.0]
"""
import sys, os, json
import numpy as np
from PIL import Image

views_dir, out_dir = sys.argv[1], sys.argv[2]
VS = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
os.makedirs(out_dir, exist_ok=True)
spec = json.load(open(os.path.join(views_dir, 'reference_spec.json'), encoding='utf-8'))
pxcm = spec['px_per_cm']

def load_mask(name):
    im = Image.open(os.path.join(views_dir, f'ref_{name}.png')).convert('RGB')
    a = np.asarray(im).astype(np.int16)
    mx = a.max(2); mn = a.min(2)
    m = (mx < 190) | ((mx - mn) > 28)
    v = spec['view_px'][name]
    return m, v['w'], v['h'], v['bottom']

mf, wf, hf, bf = load_mask('front')
ms, ws, hs, bs = load_mask('side')
mb, wb, hb, bb = load_mask('back')

def axis_center(mask):
    cs = []
    for y in range(mask.shape[0]):
        xs = np.where(mask[y])[0]
        if len(xs) > 2: cs.append((xs.min() + xs.max()) / 2)
    return float(np.median(cs)) if cs else mask.shape[1] / 2

cf = axis_center(mf); cs_ = axis_center(ms); cb = axis_center(mb)

# 世界范围（cm）：x/y/z 覆盖三视剪影；z 0..172
Zmax = 172.0
X0, X1 = -42.0, 42.0
Y0, Y1 = -26.0, 26.0
nx = int(round((X1 - X0) / VS)); ny = int(round((Y1 - Y0) / VS)); nz = int(round(Zmax / VS))
xs = X0 + (np.arange(nx) + 0.5) * VS
ys = Y0 + (np.arange(ny) + 0.5) * VS
zs = (np.arange(nz) + 0.5) * VS

def sample(mask, col, row):
    ok = (col >= 0) & (col < mask.shape[1]) & (row >= 0) & (row < mask.shape[0])
    out = np.zeros(col.shape, dtype=bool)
    if ok.any():
        out[ok] = mask[row[ok], col[ok]]
    return out

# 3D 网格索引：occ[k, j, i] = z, y, x
Z, Y, X = np.meshgrid(zs, ys, xs, indexing='ij')
rf = np.round(bf - Z * pxcm).astype(int); cc = np.round(cf + X * pxcm).astype(int)
rs = np.round(bs - Z * pxcm).astype(int); cy = np.round(cs_ + Y * pxcm).astype(int)
rb = np.round(bb - Z * pxcm).astype(int); ccb = np.round(cb - X * pxcm).astype(int)
occ = sample(mf, cc, rf) & sample(ms, cy, rs) & sample(mb, ccb, rb)
print('grid', occ.shape, 'voxels occupied', int(occ.sum()))

# 边界提取 → 四边面
pad = np.zeros((nz + 2, ny + 2, nx + 2), dtype=bool)
pad[1:-1, 1:-1, 1:-1] = occ

def add_face(faces, vmap, p1, p2, p3, p4):
    # 顶点用 (i,j,k) 网格角点坐标 tuple 做键
    idx = []
    for p in (p1, p2, p3, p4):
        if p not in vmap:
            vmap[p] = len(vmap)
            faces['verts'].append((X0 + p[2] * VS, Y0 + p[1] * VS, p[0] * VS))
        idx.append(vmap[p] + 1)
    faces['quads'].append(idx)

verts = []; quads = []; vmap = {}
for k in range(nz):
    for j in range(ny):
        for i in range(nx):
            if not occ[k, j, i]: continue
            # 六向检查（padded）
            if not pad[k + 1, j + 1, i]:      quads.append((0, (i, j, k), (i, j + 1, k), (i, j + 1, k + 1), (i, j, k + 1)))
            if not pad[k + 1, j + 1, i + 2]:  quads.append((0, (i + 1, j, k), (i + 1, j + 1, k), (i + 1, j + 1, k + 1), (i + 1, j, k + 1)))
            if not pad[k + 1, j, i + 1]:      quads.append((0, (i, j, k), (i + 1, j, k), (i + 1, j, k + 1), (i, j, k + 1)))
            if not pad[k + 1, j + 2, i + 1]:  quads.append((0, (i, j + 1, k), (i + 1, j + 1, k), (i + 1, j + 1, k + 1), (i, j + 1, k + 1)))
            if not pad[k, j + 1, i + 1]:      quads.append((0, (i, j, k), (i + 1, j, k), (i + 1, j + 1, k), (i, j + 1, k)))
            if not pad[k + 2, j + 1, i + 1]:  quads.append((0, (i, j, k + 1), (i + 1, j, k + 1), (i + 1, j + 1, k + 1), (i, j + 1, k + 1)))

# 去重顶点并写出 OBJ
vlist = []; vidx = {}
outq = []
for _, a, b, c, d in quads:
    ids = []
    for p in (a, b, c, d):
        if p not in vidx:
            vidx[p] = len(vlist) + 1
            vlist.append((X0 + p[0] * VS, Y0 + p[1] * VS, p[2] * VS))
        ids.append(vidx[p])
    outq.append(ids)

obj = os.path.join(out_dir, 'voxel_shell.obj')
with open(obj, 'w', encoding='utf-8') as f:
    f.write('# voxel visual hull, voxel size %.2f cm, unit = cm (Blender import scale x0.01)\n' % VS)
    for v in vlist: f.write('v %.2f %.2f %.2f\n' % v)
    for q in outq: f.write('f %d %d %d %d\n' % tuple(q))
stats = dict(voxel_cm=VS, grid=[int(nz), int(ny), int(nx)], occupied=int(occ.sum()),
             quads=len(outq), verts=len(vlist), centers=dict(front=cf, side=cs_, back=cb))
open(os.path.join(out_dir, 'voxel_stats.json'), 'w', encoding='utf-8').write(json.dumps(stats, ensure_ascii=False, indent=1))
print(json.dumps(stats, ensure_ascii=False))
