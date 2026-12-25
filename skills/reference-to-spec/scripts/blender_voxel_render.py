# -*- coding: utf-8 -*-
"""blender_voxel_render.py — 导入 voxel_shell.obj（cm→m），按 reference_spec 的三正交相机渲染透明图（供叠图）。
用法: blender -b -P blender_voxel_render.py -- <spec.json> <voxel_stats.json> <shell.obj> <render_dir>
"""
import bpy, sys, os, json, math
import bmesh

argv = sys.argv[sys.argv.index('--') + 1:]
spec_path, stats_path, obj_path, render_dir = argv[:4]
spec = json.load(open(spec_path, encoding='utf-8'))
st = json.load(open(stats_path, encoding='utf-8'))
pxcm = spec['px_per_cm']
os.makedirs(render_dir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.wm.obj_import(filepath=obj_path, global_scale=0.01, forward_axis='NEGATIVE_Y', up_axis='Z')
ob = bpy.context.selected_objects[0]
me = ob.data
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me); bm.free()
mat = bpy.data.materials.new('vox'); mat.diffuse_color = (0.85, 0.3, 0.2, 1)
me.materials.append(mat)
print('imported shell polys', len(me.polygons), 'verts', len(me.vertices))

sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'FLAT'; sh.color_type = 'MATERIAL'
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'

def cam(name, loc, rot, scale):
    cd = bpy.data.cameras.new(name); cd.type = 'ORTHO'; cd.ortho_scale = scale
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    co.location = loc; co.rotation_euler = rot
    return co

c = st['centers']
plans = [
    ('front', c['front'], wf := spec['view_px']['front']),
    ('back', c['back'], spec['view_px']['back']),
    ('side', c['side'], spec['view_px']['side']),
]
cams = {}
for name, col_c, v in plans:
    wpx, hpx, rbot = v['w'], v['h'], v['bottom']
    hm = hpx / pxcm / 100.0
    zc = (rbot + 0.5) / hpx * hm - hm / 2
    if name == 'front':
        co = cam('CAM_front', ((wpx / 2 - col_c) / pxcm / 100.0, -5, zc), (math.radians(90), 0, 0), hm)
    elif name == 'back':
        co = cam('CAM_back', ((col_c - wpx / 2) / pxcm / 100.0, 5, zc), (math.radians(90), 0, math.radians(180)), hm)
    else:
        co = cam('CAM_side', (5, (wpx / 2 - col_c) / pxcm / 100.0, zc), (math.radians(90), 0, math.radians(90)), hm)
    cams[name] = (co, wpx, hpx)

for name, (co, wpx, hpx) in cams.items():
    sc.camera = co
    sc.render.resolution_x = wpx; sc.render.resolution_y = hpx; sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(render_dir, f'block_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('rendered', sc.render.filepath, wpx, hpx)
print('done')
