# -*- coding: utf-8 -*-
"""make_overlay.py — 把体块透明渲染叠到参考视图裁图上，输出叠加对比图。
用法: python make_overlay.py <views_dir> <render_dir> <out_dir>
"""
import sys, os
from PIL import Image
views_dir, render_dir, out_dir = sys.argv[1:4]
os.makedirs(out_dir, exist_ok=True)
panels = []
for name in ('front', 'side', 'back'):
    ref = Image.open(os.path.join(views_dir, f'ref_{name}.png')).convert('RGBA')
    ren = Image.open(os.path.join(render_dir, f'block_{name}.png')).convert('RGBA')
    if ren.size != ref.size:
        ren = ren.resize(ref.size)
    r, g, b, a = ren.split()
    tint = Image.new('RGBA', ren.size, (255, 40, 40, 0))
    tint.putalpha(a.point(lambda v: int(v * 0.45)))
    out = Image.alpha_composite(ref, tint)
    out.convert('RGB').save(os.path.join(out_dir, f'overlay_{name}.png'))
    panels.append(out.convert('RGB'))
# 拼成一张
h = max(p.size[1] for p in panels)
w = sum(p.size[0] for p in panels) + 20 * (len(panels) - 1)
sheet = Image.new('RGB', (w, h), (255, 255, 255))
x = 0
for p in panels:
    sheet.paste(p, (x, 0)); x += p.size[0] + 20
sheet.save(os.path.join(out_dir, 'overlay_compare.png'))
print('overlay saved', os.path.join(out_dir, 'overlay_compare.png'), sheet.size)
