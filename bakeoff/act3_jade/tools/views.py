"""views.py (Blender headless): contact-sheet renders of a glb or blend.
usage: blender -b --python views.py -- IN.glb OUTPREFIX [--crop zlo zhi] [--res W] [--eevee] [--hide name,..]
-> OUTPREFIX_{front,q34,side,back}.png ; with --crop only the band zlo..zhi (Blender z, metres) is framed."""
import bpy, sys, math, mathutils
a = sys.argv[sys.argv.index('--') + 1:]
src, outp = a[0], a[1]
crop = None; res = 640; eevee = False; hide = []
if '--crop' in a: i = a.index('--crop'); crop = (float(a[i + 1]), float(a[i + 2]))
if '--res' in a: res = int(a[a.index('--res') + 1])
if '--hide' in a: hide = a[a.index('--hide') + 1].split(',')
eevee = '--eevee' in a
if src.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
for o in sc.objects:
    if o.type == 'MESH' and any(h and h in o.name for h in hide): o.hide_render = True
meshes = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]
dg = bpy.context.evaluated_depsgraph_get()
mn = mathutils.Vector((1e9,) * 3); mx = -mn
for o in meshes:
    e = o.evaluated_get(dg); m = e.to_mesh()
    for v in m.vertices:
        w = o.matrix_world @ v.co
        if crop and not (crop[0] <= w.z <= crop[1]): continue
        mn = mathutils.Vector(map(min, mn, w)); mx = mathutils.Vector(map(max, mx, w))
    e.to_mesh_clear()
if crop: mn.z, mx.z = crop
c = (mn + mx) / 2; h = mx.z - mn.z
sc.render.engine = 'BLENDER_EEVEE_NEXT' if eevee else 'BLENDER_WORKBENCH'
if not eevee:
    sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'
    sc.display.shading.show_cavity = False
sc.render.resolution_x = res; sc.render.resolution_y = int(res * 1.0 if crop else res * 1.5)
sc.render.film_transparent = False
if sc.world is None: sc.world = bpy.data.worlds.new('w')
cam = bpy.data.objects.new('vcam', bpy.data.cameras.new('vcam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = h * 1.08 * (1.0 if crop else 1.0) * (1 if not crop else 1)
if eevee:
    sun = bpy.data.objects.new('vsun', bpy.data.lights.new('vsun', 'SUN')); sc.collection.objects.link(sun)
    sun.data.energy = 3; sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
for name, (dx, dy) in {'front': (0, -1), 'q34': (-0.7, -0.7), 'side': (-1, 0), 'back': (0, 1)}.items():
    d = mathutils.Vector((dx, dy, 0)).normalized()
    cam.location = c + d * 10; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{outp}_{name}.png'; bpy.ops.render.render(write_still=True)
