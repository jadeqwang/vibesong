"""s02_front.py -- blender -b [file.blend] -P s02_front.py -- MODE OUTDIR [GLB] [CX CZ ORTHO]
Front orthographic render for 2D face landmarks (MediaPipe). Camera looks along +Y (faces look -Y), 800 px.
MODE mh : open s01 blend; Head + Eyes rendered with a soft studio light (Cycles CPU). Framing from the eye centre.
MODE glb: import the character glb, show its 'body' mesh only, flat textured (Workbench), framing CX CZ ORTHO from args.
Writes OUTDIR/front_<MODE>.png and front_<MODE>_cam.json {cx, cz, ortho, res}."""
import bpy, json, sys, os, math
from mathutils import Vector as V
a = sys.argv[sys.argv.index('--') + 1:]
MODE, OUT = a[0], a[1]; os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; RES = 800
sc.render.resolution_x = sc.render.resolution_y = RES; sc.view_settings.view_transform = 'Standard'
if MODE == 'mh':
    h = bpy.data.objects['Head']; e = bpy.data.objects['Eyes']
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name not in ('Head', 'Eyes'): o.hide_render = True
    ec = sum((v.co for v in e.data.vertices), V()) / len(e.data.vertices)
    cx, cz, ortho = 0.0, ec.z - 0.035, 0.20
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = False
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.35, 0.35, 0.37, 1)
    L = bpy.data.lights.new('k', 'SUN'); L.energy = 2.5; lo = bpy.data.objects.new('k', L); sc.collection.objects.link(lo)
    lo.rotation_euler = (1.25, 0.0, 0.3)
else:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=a[2])
    for x in bpy.data.objects:
        if x.type == 'MESH' and x.name != 'body': x.hide_render = True
    cx, cz, ortho = float(a[3]), float(a[4]), float(a[5])
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'TEXTURE'
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = ortho
co = bpy.data.objects.new('FrontCam', cam); sc.collection.objects.link(co)
co.location = (cx, -1.0, cz); co.rotation_euler = (math.pi / 2, 0, 0); sc.camera = co
sc.render.filepath = os.path.join(OUT, 'front_%s.png' % MODE)
bpy.ops.render.render(write_still=True)
json.dump({'cx': cx, 'cz': cz, 'ortho': ortho, 'res': RES}, open(os.path.join(OUT, 'front_%s_cam.json' % MODE), 'w'))
