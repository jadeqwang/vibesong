# blender -b -P tools_d/check_frame.py -- d/g_h.glb OUTDIR [yaw_q34_l yaw_q34_r]
# renders a G already in the H frame at the turnaround framing (1024 px, ortho 1024*K, col 513.5 = x 0, row 408 = z 1.4788): no re-alignment.
import bpy, sys, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; src, out = a[0], a[1]; yl = float(a[2]) if len(a) > 2 else 25; yr = float(a[3]) if len(a) > 3 else 30
os.makedirs(out, exist_ok=True); K = 0.000430
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = sc.render.resolution_y = 1024
sc.world = bpy.data.worlds.new('w'); sc.world.color = (0.0, 0.6, 0.0)
sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'TEXTURE'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1024 * K; cam.data.clip_end = 100
ctr = Vector(((512 - 513.5) * K, 0, 1.4788 - (512 - 408) * K))
for n, az in dict(front=0, q34_l=yl, q34_r=-yr, profile_l=90, profile_r=-90).items():
    t = math.radians(az); cam.location = ctr + Vector((math.sin(t) * 3, -math.cos(t) * 3, 0)); cam.rotation_euler = (math.radians(90), 0, t)
    sc.render.filepath = f'{out}/fr_{n}.png'; bpy.ops.render.render(write_still=True)
