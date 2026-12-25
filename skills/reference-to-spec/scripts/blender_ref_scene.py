# -*- coding: utf-8 -*-
"""blender_ref_scene.py — 用 reference_spec.json 建标定场景：三视图参考背板 + 分带体块 + 三正交相机，并渲染体块透明图。
用法: blender -b -P blender_ref_scene.py -- <spec.json> <views_dir> <out.blend> <render_dir>
"""
import bpy, sys, os, json, math
import bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
spec_path, views_dir, out_blend, render_dir = argv[:4]
spec = json.load(open(spec_path, encoding='utf-8'))
H = spec['target_height_cm'] / 100.0
pxcm = spec['px_per_cm']

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

def import_view_image(name):
    tex = bpy.data.images.load(os.path.join(views_dir, f'ref_{name}.png'))
    return tex

def make_plane(name, img, width_m, height_m, loc, rot):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    bm = bmesh.new()
    v = [bm.verts.new((-width_m / 2, -height_m / 2, 0)), bm.verts.new((width_m / 2, -height_m / 2, 0)),
         bm.verts.new((width_m / 2, height_m / 2, 0)), bm.verts.new((-width_m / 2, height_m / 2, 0))]
    f = bm.faces.new(v)
    uv = bm.loops.layers.uv.new('UVMap')
    for loop, co in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        loop[uv].uv = co
    bm.to_mesh(mesh); bm.free()
    mat = bpy.data.materials.new(name + '_mat')
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 1.0
    obj.data.materials.append(mat)
    obj.location = loc; obj.rotation_euler = rot
    return obj

def view_geom(name):
    """返回该视图在场景里的宽/高/底边z（由像素换算米）。尺寸/前景行来自 spec['view_px']。"""
    v = spec['view_px'][name]
    wpx, hpx, rtop, rbot = v['w'], v['h'], v['top'], v['bottom']
    wm = wpx / pxcm / 100.0; hm = hpx / pxcm / 100.0
    return dict(wm=wm, hm=hm, wpx=wpx, hpx=hpx, rtop=rtop, rbot=rbot)

views = {}
# 正视图：XZ 平面，法线朝 -Y；图面左下角在(-w/2, z0)
g = view_geom('front'); views['front'] = g
# 把图片平面放在 y=+0.8（相机在 -Y 侧，平面在模型后面）
plane_f = make_plane('REF_front', import_view_image('front'), g['wm'], g['hm'],
                     (0, 0.8, 0), (math.radians(90), 0, 0))
# 让前景底行落在 z=0：平面本地中心对应图片中心；图片行 rbot 对应本地 y = hm/2 - (rbot+0.5)/hpx*hm
# 平面旋转后本地 +y -> 世界 +z，本地 x -> 世界 +x
local_y_of_foot = g['hm'] / 2 - (g['rbot'] + 0.5) / g['hpx'] * g['hm']
plane_f.location.z = -local_y_of_foot
plane_f.location.x = 0
g['plane_center_z'] = plane_f.location.z

g = view_geom('back'); views['back'] = g
plane_b = make_plane('REF_back', import_view_image('back'), g['wm'], g['hm'],
                     (0, -0.8, 0), (math.radians(90), 0, math.radians(180)))
local_y_of_foot = g['hm'] / 2 - (g['rbot'] + 0.5) / g['hpx'] * g['hm']
plane_b.location.z = -local_y_of_foot

g = view_geom('side'); views['side'] = g
# 侧视相机在 +X 看向 -X，平面放 x=-0.8；平面本地 y->世界 z
plane_s = make_plane('REF_side', import_view_image('side'), g['wm'], g['hm'],
                     (-0.8, 0, 0), (math.radians(90), 0, math.radians(-90)))
local_y_of_foot = g['hm'] / 2 - (g['rbot'] + 0.5) / g['hpx'] * g['hm']
plane_s.location.z = -local_y_of_foot

# ---- 分带体块（椭圆截面 loft）----
bpy.ops.mesh.primitive_cube_add(size=1)
block = bpy.context.active_object
block.name = 'BLOCKOUT_loft'
me = block.data
bm = bmesh.new()
bands = spec['bands']
band_h = H / len(bands)
for b in bands:
    rx = max(b['front_width_cm'] / 200.0, 0.005)
    ry = max(b['side_depth_cm'] / 200.0, 0.005)
    zc = b['t'] * H
    geom = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=1.0, radius2=1.0, depth=1.0)
    vs = geom['verts']
    bmesh.ops.scale(bm, vec=(rx, ry, band_h * 1.06), verts=vs)
    bmesh.ops.translate(bm, vec=(0, 0, zc), verts=vs)
bm.to_mesh(me); bm.free()
mat = bpy.data.materials.new('BLOCKOUT_mat')
mat.diffuse_color = (0.85, 0.35, 0.25, 1.0)
me.materials.append(mat)
# 去掉默认 cube 的 bmesh 残余
print('blockout built', len(bands), 'bands')

# ---- 三正交相机 ----
def add_cam(name, loc, rot, ortho_scale):
    cd = bpy.data.cameras.new(name)
    cd.type = 'ORTHO'
    cd.ortho_scale = ortho_scale
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    co.location = loc; co.rotation_euler = rot
    return co

# 用前视尺度：ortho_scale = 视图高（米）
cam_f = add_cam('CAM_front', (0, -5, plane_f.location.z), (math.radians(90), 0, 0), views['front']['hm'])
cam_b = add_cam('CAM_back', (0, 5, plane_b.location.z), (math.radians(90), 0, math.radians(180)), views['back']['hm'])
cam_s = add_cam('CAM_side', (5, 0, plane_s.location.z), (math.radians(90), 0, math.radians(90)), views['side']['hm'])
# 侧视相机中心 y 对齐到平面中心（图片水平中心 -> 相机 y）
cam_s.location.y = 0

# 存 .blend
os.makedirs(os.path.dirname(out_blend), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)

# ---- 渲染体块透明图（仅体块，平面隐藏）----
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'FLAT'
scene.display.shading.color_type = 'MATERIAL'
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
os.makedirs(render_dir, exist_ok=True)

for name, cam in (('front', cam_f), ('back', cam_b), ('side', cam_s)):
    for o in (plane_f, plane_b, plane_s):
        o.hide_render = True
    scene.camera = cam
    scene.render.resolution_x = views[name]['wpx']
    scene.render.resolution_y = views[name]['hpx']
    scene.render.resolution_percentage = 100
    scene.render.filepath = os.path.join(render_dir, f'block_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('rendered', scene.render.filepath, views[name]['wpx'], views[name]['hpx'], flush=True)
print('done')
