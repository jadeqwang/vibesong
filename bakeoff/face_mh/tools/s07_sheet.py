"""s07_sheet.py -- blender -b WD/s06_baked.blend -P s07_sheet.py -- CFG.json OUTDIR
Expression / viseme sheet on the Faceit-baked head (Cycles CPU, textured, head alone): neutral, blink, smile, jaw open, visemes
A E I O U M F (Faceit PHONEMES set), plus a few ARKit checks. Writes OUTDIR/xx_<name>.png; tile with tile.py."""
import bpy, sys, os, json, math
from mathutils import Vector as V
a = sys.argv[sys.argv.index('--') + 1:]
CFG = json.load(open(a[0])); OUT = a[1]; os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == 'ARMATURE' or o.name.startswith('facial_landmarks'): o.hide_render = True
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data.action = None
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 420; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.42, 0.45, 1)
L = bpy.data.lights.new('k', 'SUN'); L.energy = 2.2; lo = bpy.data.objects.new('k', L); sc.collection.objects.link(lo); lo.rotation_euler = (math.radians(55), 0, math.radians(-30))
eyes = [bpy.data.objects['Eye.L'], bpy.data.objects['Eye.R']]
ec = sum((sum((e.matrix_world @ v.co for v in e.data.vertices), V()) / len(e.data.vertices) for e in eyes), V()) / 2
cam = bpy.data.cameras.new('c'); cam.lens = 85; co = bpy.data.objects.new('Cam', cam); sc.collection.objects.link(co); sc.camera = co
def place(yaw, d=0.62):
    t = V((ec.x, ec.y + 0.03, ec.z - 0.035)); co.location = (t.x + d * math.sin(yaw), t.y - d * math.cos(yaw), t.z); co.rotation_euler = (math.pi / 2, 0, yaw)
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]
def setk(vals):
    for o in meshes:
        for k in o.data.shape_keys.key_blocks[1:]: k.value = vals.get(k.name, 0.0)
SH = [('neutral', {}), ('blink', {'eyeBlinkLeft': 1, 'eyeBlinkRight': 1}), ('half blink', {'eyeBlinkLeft': .5, 'eyeBlinkRight': .5}),
      ('smile', {'mouthSmileLeft': 1, 'mouthSmileRight': 1}), ('jaw open', {'jawOpen': 1}), ('jaw open 0.5', {'jawOpen': .5}),
      ('viseme A', {'aa_02': 1}), ('viseme E', {'ey_eh_uh_04': 1}), ('viseme I', {'y_iy_ih_ix_06': 1}), ('viseme O', {'ow_08': 1}),
      ('viseme U', {'w_uw_07': 1}), ('viseme M', {'p_b_m_21': 1}), ('viseme F', {'f_v_18': 1}),
      ('brows up', {'browInnerUp': 1, 'browOuterUpLeft': 1, 'browOuterUpRight': 1}), ('look left', {'eyeLookOutLeft': 1, 'eyeLookInRight': 1}),
      ('jaw open 3/4', {'jawOpen': .7})]
have = set(k.name for o in meshes for k in o.data.shape_keys.key_blocks)
rep = []
for i, (n, vals) in enumerate(SH):
    miss = [k for k in vals if k not in have]
    setk(vals); place(math.radians(35) if '3/4' in n else 0.0)
    sc.render.filepath = os.path.join(OUT, f'{i:02d}_{n.replace(" ", "_").replace("/", "-")}.png'); bpy.ops.render.render(write_still=True)
    rep.append({'name': n, 'missing': miss})
json.dump(rep, open(os.path.join(OUT, 'sheet.json'), 'w'), indent=1); print('SHEET', rep)
