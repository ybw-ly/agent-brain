# -*- coding: utf-8 -*-
"""check_blend.py — 无头 Blender 只读检查：拓扑/变换/UV/权重/命名/预算。
用法: blender -b file.blend --python check_blend.py -- [--json out.json] [--budget pc|mobile|vrchat|none]
"""
import bpy, bmesh, json, sys, math, re

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
json_out = None; budget = 'none'
for i, a in enumerate(argv):
    if a == '--json' and i + 1 < len(argv): json_out = argv[i + 1]
    if a == '--budget' and i + 1 < len(argv): budget = argv[i + 1].lower()

BUDGETS = {'none': None, 'pc': 50000, 'mobile': 5000, 'vrchat': 32000}

def analyze_mesh(obj):
    me = obj.data
    dg = bpy.context.evaluated_depsgraph_get()
    try:
        ev = obj.evaluated_get(dg)
        mm = ev.to_mesh()
    except Exception:
        mm = me
    bm = bmesh.new(); bm.from_mesh(mm)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    quads = sum(1 for f in bm.faces if len(f.verts) == 4)
    ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
    faces = len(bm.faces)
    nonmanifold = sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary)
    boundary = sum(1 for e in bm.edges if e.is_boundary)
    loose = sum(1 for v in bm.verts if not v.link_faces)
    zero = sum(1 for f in bm.faces if f.calc_area() < 1e-10)
    poles = {}
    for v in bm.verts:
        if not v.is_manifold and len(v.link_edges) == 0: continue
        if v.is_boundary: continue
        n = len(v.link_edges)
        if n != 4:
            poles[n] = poles.get(n, 0) + 1
    bm.free()
    try:
        if mm is not me: obj.evaluated_get(dg).to_mesh_clear()
    except Exception:
        pass
    uv_info = {}
    for i, uvl in enumerate(me.uv_layers):
        if i > 1: break
        us = [d.uv[0] for d in uvl.data]; vs = [d.uv[1] for d in uvl.data]
        if us:
            out = sum(1 for u, v in zip(us, vs) if u < -1e-4 or u > 1 + 1e-4 or v < -1e-4 or v > 1 + 1e-4)
            uv_info[f'uv{i}_out_of_0_1_pct'] = round(100.0 * out / len(us), 2)
        uv_info[f'uv{i}_name'] = uvl.name
    # 权重
    skin = {}
    if obj.type == 'MESH' and obj.vertex_groups and any(m.type == 'ARMATURE' for m in obj.modifiers):
        names = [g.name for g in obj.vertex_groups]
        maxinf = 0; unweighted = 0; badsum = 0
        for v in me.vertices:
            ws = [g.weight for g in v.groups if g.weight > 1e-5]
            if not ws: unweighted += 1
            if len(ws) > maxinf: maxinf = len(ws)
            if ws and abs(sum(ws) - 1.0) > 0.02: badsum += 1
        skin = dict(max_influences=maxinf, unweighted_verts=unweighted, weight_sum_off_verts=badsum, vertex_groups=len(names))
    sc = obj.scale; rot = obj.rotation_euler
    tr = dict(scale=[round(x, 4) for x in sc], rot_deg=[round(math.degrees(x), 2) for x in rot],
              loc=[round(x, 4) for x in obj.location],
              scale_applied=all(abs(x - 1) < 1e-4 for x in sc),
              rot_applied=all(abs(x) < 1e-4 for x in rot),
              negative_scale=any(x < 0 for x in sc))
    return dict(name=obj.name, type=obj.type, faces=faces, tris=int(tris), quads=quads, ngons=ngons,
                quad_ratio=round(quads / faces, 3) if faces else None,
                nonmanifold_edges=int(nonmanifold), boundary_edges=int(boundary), loose_verts=int(loose),
                zero_area_faces=int(zero), poles=poles,
                uv_layers=len(me.uv_layers), uv=uv_info,
                materials=len(obj.material_slots), modifiers=[m.type for m in obj.modifiers],
                dimensions=[round(x, 3) for x in obj.dimensions], transform=tr, skin=skin)

res = dict(file=bpy.data.filepath, budget=budget, meshes=[], armatures=[])
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        res['meshes'].append(analyze_mesh(obj))
    elif obj.type == 'ARMATURE':
        res['armatures'].append(dict(name=obj.name, bones=len(obj.data.bones)))

# 汇总
tot_tris = sum(m['tris'] for m in res['meshes'])
flags = []
for m in res['meshes']:
    if m['ngons'] > 0: flags.append(f"{m['name']}: N-gon {m['ngons']} 个")
    if m['nonmanifold_edges'] > 0: flags.append(f"{m['name']}: 非流形边 {m['nonmanifold_edges']}")
    if m['zero_area_faces'] > 0: flags.append(f"{m['name']}: 零面积面 {m['zero_area_faces']}")
    if m['faces'] and m['quad_ratio'] is not None and m['quad_ratio'] < 0.9 and m['tris'] > 200:
        flags.append(f"{m['name']}: quad 比例 {m['quad_ratio']} < 0.9")
    if not m['transform']['scale_applied'] or not m['transform']['rot_applied'] or m['transform']['negative_scale']:
        flags.append(f"{m['name']}: 变换未应用/负缩放 scale={m['transform']['scale']} rot={m['transform']['rot_deg']}")
    if m['uv_layers'] == 0: flags.append(f"{m['name']}: 无 UV")
    for k, v in m['uv'].items():
        if k.endswith('_pct') and v > 0: flags.append(f"{m['name']}: {k}={v}%（UV 出 0–1）")
    if m['skin']:
        if m['skin']['max_influences'] > 4: flags.append(f"{m['name']}: 每顶点影响 {m['skin']['max_influences']} > 4")
        if m['skin']['unweighted_verts'] > 0: flags.append(f"{m['name']}: 未加权顶点 {m['skin']['unweighted_verts']}")
        if m['skin']['weight_sum_off_verts'] > 0: flags.append(f"{m['name']}: 权重和偏离 1 的顶点 {m['skin']['weight_sum_off_verts']}")
    if not re.match(r'^[A-Za-z0-9_]+$', m['name']): flags.append(f"{m['name']}: 名称含非 ASCII/空格")
    b = BUDGETS.get(budget)
    if b and tot_tris > b: flags.append(f"总面 {tot_tris} 超 {budget} 预算 {b}")
res['total_tris'] = tot_tris
res['flags'] = flags

print("===== BLEND CHECK =====")
print("file:", res['file'], "| meshes:", len(res['meshes']), "| armatures:", res['armatures'], "| total_tris:", tot_tris, "| budget:", budget, BUDGETS.get(budget))
for m in res['meshes']:
    print(f"  - {m['name']}: tris={m['tris']} quads={m['quad_ratio']} ngons={m['ngons']} nm={m['nonmanifold_edges']} bnd={m['boundary_edges']} uv={m['uv_layers']} mats={m['materials']} dims={m['dimensions']} skin={m['skin']}")
if flags:
    print("FLAGS:")
    for f in flags: print("  *", f)
else:
    print("FLAGS: none")
if json_out:
    open(json_out, 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=1))
    print("json:", json_out)
