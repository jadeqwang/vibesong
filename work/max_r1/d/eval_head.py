# blender -b -P eval_head.py -- in.glb outdir : clay ortho views of OUR head at the r2 framing (K m/px, midline 513.5, eye row 408 = z 1.4788), 1024 px, plus the same for G (d/g_h.npz) once
import bpy, sys, math, os, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; src, out = a[0], a[1]; os.makedirs(out, exist_ok=True)
R = '/home/jade/Documents/vibesong/work/jade_r13_mh'; K = 0.000430
bpy.ops.wm.read_factory_settings(use_empty=True)
if src.endswith('.npz'):
    g = np.load(src); me = bpy.data.meshes.new('G'); me.from_pydata(g['v'].tolist(), [], g['tri'].tolist()); o = bpy.data.objects.new('G', me); bpy.context.scene.collection.objects.link(o)
    dy = float(a[2]) if len(a) > 2 else 0.0; o.location.y = -dy
    for p in me.polygons: p.use_smooth = True
else:
    bpy.ops.import_scene.gltf(filepath=src)
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH' and o.name.startswith('Jade') and not o.name.startswith('JadeHair'): bpy.data.objects.remove(o)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = sc.render.resolution_y = 1024
sc.display.shading.background_type = 'VIEWPORT'; sc.display.shading.background_color = (0.2, 0.2, 0.2)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1024 * K; cam.data.clip_end = 100
tz = 1.4788 - (512 - 408) * K; ctr = Vector((0, -0.02, tz))
views = dict(front=0, q34_l=40, q34_r=-40, profile_l=90, profile_r=-90, back=180)
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.8, 0.8, 0.8); sh.show_cavity = True
for n, az in views.items():
    if n in ('q34_r', 'profile_r', 'back'): continue
    t = math.radians(az); cam.location = ctr + Vector((math.sin(t) * 3, -math.cos(t) * 3, 0)); cam.rotation_euler = (math.radians(90), 0, t)
    sc.render.filepath = f'{out}/clay_{n}.png'; bpy.ops.render.render(write_still=True)
print('EVAL done', out)
