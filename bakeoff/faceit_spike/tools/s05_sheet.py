"""s05_sheet.py -- blender -b out/s04_baked.blend -P tools/s05_sheet.py -- OUTDIR : CPU renders: landmark overlay + chosen ARKit shapes"""
import bpy, json, sys, math
from mathutils import Vector as V
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; head = bpy.data.objects['Head']
for o in bpy.data.objects:
    if o.type == 'ARMATURE' or o.name.startswith('facial_landmarks'): o.hide_render = True
eyes = [bpy.data.objects['Eye.L'], bpy.data.objects['Eye.R']]
ec = sum((e.matrix_world.translation + sum((v.co for v in e.data.vertices), V()) / len(e.data.vertices) for e in eyes), V()) / 2
cz = ec.z - 0.03
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 0.17
co = bpy.data.objects.new('Cam', cam); sc.collection.objects.link(co); sc.camera = co
def place(yaw):
    r = 1.0; co.location = (r * math.sin(yaw), -r * math.cos(yaw), cz); co.rotation_euler = (math.pi / 2, 0, yaw)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 16; sc.cycles.use_denoising = False
sc.render.resolution_x = sc.render.resolution_y = 360
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.5, 0.53, 1)
L = bpy.data.lights.new('k', 'SUN'); L.energy = 2.5; lo = bpy.data.objects.new('k', L); sc.collection.objects.link(lo); lo.rotation_euler = (1.1, 0, 0.4)
# landmark overlay spheres
lm = json.load(open(OUT + '/landmarks.json'))['world']
mat = bpy.data.materials.new('red'); mat.use_nodes = True; mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (1, 0, 0, 1)
mat.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, 0, 0, 1); mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3
dots = []
for p in lm:
    for sx in ((1, -1) if abs(p[0]) > 1e-4 else (1,)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0018, location=(p[0] * sx, p[1], p[2]), segments=8, ring_count=6)
        o = bpy.context.object; o.data.materials.append(mat); dots.append(o)
kb = head.data.shape_keys.key_blocks
for o in bpy.data.objects:  # Faceit leaves a test action keyed on the shape keys; it would override the values set below
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data.action = None
def zero():
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks[1:]: k.value = 0
def shot(name, yaw=0.0):
    place(yaw); sc.render.filepath = f'{OUT}/sheet/{name}.png'; bpy.ops.render.render(write_still=True)
zero(); shot('00_landmarks'); shot('00_landmarks_side', math.radians(70))
for d in dots: d.hide_render = True
shot('01_neutral')
SH = ['jawOpen', 'eyeBlinkLeft', 'eyeBlinkRight', 'mouthSmileLeft', 'mouthSmileRight', 'mouthFunnel', 'mouthPucker', 'browInnerUp',
      'browDownLeft', 'eyeWideLeft', 'cheekPuff', 'mouthFrownLeft', 'mouthLeft', 'mouthClose', 'mouthUpperUpLeft', 'mouthRollLower', 'noseSneerLeft', 'eyeSquintRight']
for i, n in enumerate(SH):
    zero()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.shape_keys and n in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks[n].value = 1
    if n == 'mouthClose':
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.data.shape_keys and 'jawOpen' in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks['jawOpen'].value = 1
    shot(f'{i+2:02d}_{n}', math.radians(25) if n in ('mouthFunnel', 'mouthPucker', 'cheekPuff', 'jawOpen') else 0.0)
