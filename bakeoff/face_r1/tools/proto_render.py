"""proto_render.py -- blender -b proto.blend -P proto_render.py -- out_prefix
CPU Cycles (no GPU) close-ups of the route-1 prototype: neutral front / 3/4 / side, then expression frames driven only by the
CC0 shape keys (blink, sing 'ah', 'oo', smile) to show the face can act. Same framing/lights as diag.py."""
import bpy, sys, math, mathutils, os
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', '24')); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3; sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get('RES', '640'))
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.55, 0.58, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
def light(name, rot, e):
    L = bpy.data.objects.new(name, bpy.data.lights.new(name, 'SUN')); L.data.energy = e; L.rotation_euler = rot; sc.collection.objects.link(L)
light('key', (math.radians(60), 0, math.radians(-35)), 3.0); light('rim', (math.radians(60), 0, math.radians(160)), 1.5)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
C = mathutils.Vector((0.0067, -0.06, float(os.environ.get('CZ', '1.425')))); cam.data.type = 'ORTHO'
cam.data.ortho_scale = float(os.environ.get('OS', '0.17')); cam.data.clip_end = 100
base = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys and 'x_mouth-open' in o.data.shape_keys.key_blocks][0]
K = base.data.shape_keys.key_blocks
def setk(**kw):
    for k in K:
        if k.name.startswith('x_'): k.value = 0.0
    for n, v in kw.items(): K['x_' + n.replace('_', '-')].value = v
def shoot(tag, views):
    for v, yaw in views:
        d = mathutils.Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
        cam.location = C + d * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f'{out}_{tag}_{v}.png'; bpy.ops.render.render(write_still=True)
setk(); shoot('neutral', [('front', 0), ('q34', -35), ('side', -90)])
F = [('front', 0)]
EXPR = {
    'blink': dict(eye_left_closure=1.0, eye_right_closure=1.0),
    'ah': dict(mouth_open=0.75, eyebrows_left_inner_up=0.5, eyebrows_right_inner_up=0.5),
    'oo': dict(mouth_pursing=0.8, mouth_open=0.3),
    'smile': dict(mouth_corner_puller=0.8, eye_left_slit=0.35, eye_right_slit=0.35, eyebrows_left_up=0.3, eyebrows_right_up=0.3),
}
for tag, kw in EXPR.items():
    setk(**kw); shoot(tag, F)
