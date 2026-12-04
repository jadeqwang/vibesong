"""s05_review.py -- blender -b HEAD.blend -P s05_review.py -- CFG.json OUTDIR TAG [views]
Review stills (Cycles CPU): the new head in context (character's hair + body from the glb with the old face skin cut away)
and alone, the old glb head at the same cameras, and a wireframe (solid head + thin wire shell).
Views: front, q34 (35 deg), side (90 deg); plus close-ups (eyes, mouth) for the wireframe. Writes OUTDIR/<TAG>_<what>_<view>.png"""
import bpy, bmesh, sys, os, json, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
CFG = json.load(open(a[0])); OUT = a[1]; TAG = a[2]; WHAT = a[3].split(',') if len(a) > 3 else ['ctx', 'alone', 'old', 'wire']
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; RV = CFG.get('review', {})
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = RV.get('samples', 32); sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = RV.get('res', 640); sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.42, 0.45, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
L = bpy.data.lights.new('key', 'SUN'); L.energy = 2.2; L.angle = 0.3; lo = bpy.data.objects.new('key', L); sc.collection.objects.link(lo)
lo.rotation_euler = (math.radians(55), 0, math.radians(-30))
F = bpy.data.lights.new('fill', 'SUN'); F.energy = 0.8; fo = bpy.data.objects.new('fill', F); sc.collection.objects.link(fo)
fo.rotation_euler = (math.radians(70), 0, math.radians(50))
head = bpy.data.objects['Head']
eyes = [o for o in bpy.data.objects if o.name.startswith('Eye')]
ec = sum((sum((e.matrix_world @ v.co for v in e.data.vertices), V()) / len(e.data.vertices) for e in eyes), V()) / len(eyes)
cam = bpy.data.cameras.new('c'); cam.lens = 85; co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
CX = RV.get('cx', ec.x if abs(ec.x) < 0.02 else 0.0)
def place(yaw, target, dist):
    co.location = (CX + target[0] + dist * math.sin(yaw), target[1] - dist * math.cos(yaw), target[2])
    co.rotation_euler = (math.pi / 2, 0, yaw)
VIEWS = {'front': 0.0, 'q34': math.radians(35), 'side': math.radians(90)}
HEADT = (0, ec.y + 0.03, ec.z - 0.03); HEADD = RV.get('dist', 0.75)
mine = [o for o in bpy.data.objects if o.type == 'MESH']
def shots(name, views=VIEWS, target=HEADT, dist=HEADD):
    for vn, yaw in views.items():
        place(yaw, target, dist); sc.render.filepath = os.path.join(OUT, f'{TAG}_{name}_{vn}.png'); bpy.ops.render.render(write_still=True)
# character glb for context / comparison
before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=CFG['src_glb']); glb = [o for o in set(bpy.data.objects) - before]
for o in glb:
    if o.type == 'MESH': mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
gmesh = [o for o in glb if o.type == 'MESH']
for o in glb:
    if o.type != 'MESH': o.hide_render = True
body = [o for o in gmesh if o.name == 'body'][0]
def show(objs):
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = o not in objs
NT = RV.get('turn_frames', 48)
TURN = {f'{k:03d}': 2 * math.pi * k / NT for k in range(NT)}
def turn(name, objs):
    show(objs); r = (sc.render.resolution_x, sc.cycles.samples)
    sc.render.resolution_x = sc.render.resolution_y = RV.get('turn_res', 480); sc.cycles.samples = RV.get('turn_samples', 12)
    os.makedirs(os.path.join(OUT, 'turn_' + name), exist_ok=True)
    for vn, yaw in TURN.items():
        place(yaw, HEADT, HEADD * 1.15); sc.render.filepath = os.path.join(OUT, 'turn_' + name, vn + '.png'); bpy.ops.render.render(write_still=True)
    sc.render.resolution_x = sc.render.resolution_y = r[0]; sc.cycles.samples = r[1]
if 'old' in WHAT:
    show(gmesh); shots('old')
if 'turnold' in WHAT: turn('old', gmesh)
# cut the old face skin out of a copy of the body: verts within cut_d of the new head or inside it
if 'ctx' in WHAT or 'turnctx' in WHAT:
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(head, dg)
    cut = body.copy(); cut.data = body.data.copy(); sc.collection.objects.link(cut)
    bm = bmesh.new(); bm.from_mesh(cut.data); kill = []
    zcut = RV.get('neck_z', None)
    for v in bm.verts:
        p = v.co
        loc, n, i, d = bvh.find_nearest(p)
        if loc is None: continue
        inside = (p - loc).dot(n) < 0
        if (d < RV.get('cut_d', 0.004) or (inside and d < 0.05)) and (zcut is None or p.z > zcut): kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(cut.data); bm.free()
    show(mine + [cut] + [o for o in gmesh if o is not body]); shots('ctx')
    if 'turnctx' in WHAT: turn('ctx', mine + [cut] + [o for o in gmesh if o is not body])
if 'alone' in WHAT:
    show(mine); shots('alone')
if 'wire' in WHAT:
    grey = bpy.data.materials.new('grey'); grey.use_nodes = True
    grey.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.7, 0.7, 0.7, 1)
    blk = bpy.data.materials.new('blk'); blk.use_nodes = True
    blk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.02, 0.02, 0.05, 1)
    wire = head.copy(); wire.data = head.data.copy(); sc.collection.objects.link(wire)
    if wire.data.shape_keys: wire.shape_key_clear()
    wire.data.materials.clear(); wire.data.materials.append(blk)
    m = wire.modifiers.new('w', 'WIREFRAME'); m.thickness = RV.get('wire_t', 0.00035); m.use_relative_offset = False; m.offset = 1
    hs = head.copy(); hs.data = head.data.copy(); sc.collection.objects.link(hs); hs.data.materials.clear(); hs.data.materials.append(grey)
    show([wire, hs] + [e for e in eyes]); shots('wire')
    eyet = (0, ec.y, ec.z); shots('wireeyes', {'front': 0.0, 'q34': math.radians(30)}, eyet, 0.42)
    mz = ec.z - RV.get('mouth_dz', 0.058); shots('wiremouth', {'front': 0.0, 'q34': math.radians(30)}, (0, ec.y, mz), 0.36)
