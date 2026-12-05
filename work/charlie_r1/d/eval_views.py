# blender -b -P eval_views.py -- in.glb outdir [yaw0_deg]
# renders 6 ortho views (front, q34_l, q34_r, profile_l, profile_r, back) textured (flat) and clay, framed on the bbox
import bpy, sys, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; src, out = a[0], a[1]; yaw0 = float(a[2]) if len(a) > 2 else 0.0
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3); nt = 0
for o in obs:
    nt += len(o.data.polygons)
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        for i in range(3): mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
c = (mn + mx) / 2; size = max(mx - mn)
print('BBOX', [round(x, 4) for x in mn], [round(x, 4) for x in mx], 'polys', nt, 'objs', len(obs))
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = sc.render.resolution_y = 768; sc.render.film_transparent = False
sc.world = bpy.data.worlds.new('w'); sc.world.color = (0.0, 0.6, 0.0); sc.display.shading.background_type = 'VIEWPORT'; sc.display.shading.background_color = (0.0, 0.6, 0.0)   # charlie: chroma green so dark curls never read as background in the silhouette IoU
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = size * 1.05; cam.data.clip_end = 100
# name -> camera azimuth (deg) about +Z, 0 = camera on -Y looking +Y (front). _l = nose points image-left = camera sees her LEFT side
# Charlie: q34 yaws unknown (Jade ~22, Max +27.5/-30.8) -> render a sweep; ov.py picks the best-overlap yaw per view
views = dict(front=0, profile_l=90, profile_r=-90, back=180)
for a_ in range(15, 50, 5): views[f'q34_l@{a_}'] = a_; views[f'q34_r@{a_}'] = -a_
for mode in ('tex', 'clay'):
    sh = sc.display.shading
    if mode == 'tex': sh.light = 'FLAT'; sh.color_type = 'TEXTURE'
    else: sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.8, 0.8, 0.8); sh.show_cavity = True; sh.show_shadows = False
    for n, az in views.items():
        t = math.radians(az + yaw0); d = size * 3
        cam.location = c + Vector((math.sin(t) * d, -math.cos(t) * d, 0)); cam.rotation_euler = (math.radians(90), 0, t)
        sc.render.filepath = f'{out}/{mode}_{n}.png'; bpy.ops.render.render(write_still=True)
