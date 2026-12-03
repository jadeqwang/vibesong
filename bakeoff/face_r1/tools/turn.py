"""turn.py -- blender -b [proto.blend] -P turn.py -- (in.glb|-) out_dir [frames]
Head 'turntable' for the face review: the camera swings +-55 deg round the face (CPU Cycles, no GPU). If the scene has eye_*/lid_*
objects (proto_eyes.py), the eyes follow the camera and blink once mid-swing; a plain glb just turns. Frames -> out_dir/f####.png."""
import bpy, sys, math, mathutils, os
a = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT = a[0], a[1]; N = int(a[2]) if len(a) > 2 else 72
V = mathutils.Vector
if SRC != '-':
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SRC)
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', '12')); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3; sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get('RES', '480'))
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.55, 0.58, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
def light(name, rot, en):
    Lo = bpy.data.objects.new(name, bpy.data.lights.new(name, 'SUN')); Lo.data.energy = en; Lo.rotation_euler = rot; sc.collection.objects.link(Lo)
light('key', (math.radians(60), 0, math.radians(-35)), 3.0); light('rim', (math.radians(60), 0, math.radians(160)), 1.5)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
C = V((0.0067, -0.02, float(os.environ.get('CZ', '1.43')))); cam.data.lens = 85; cam.data.clip_start = 0.01
DIST = float(os.environ.get('DIST', '0.62'))
eyes = sorted([o for o in bpy.data.objects if o.name.startswith('eye_')], key=lambda o: o.name)
lids = sorted([o for o in bpy.data.objects if o.name.startswith('lid_')], key=lambda o: o.name)
os.makedirs(OUT, exist_ok=True)
for f in range(N):
    t = f / N; yaw = 55 * math.sin(2 * math.pi * t)
    d = V((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0.12)).normalized()
    cam.location = C + d * DIST; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    for e in eyes:   # look at the camera (yaw about Z, pitch about X; clamped like a real eye)
        v = cam.location - e.location
        ez = math.atan2(v.x, -v.y); ex = -math.atan2(v.z, -v.y)   # +Z turns the gaze to +X, +X turns it down
        e.rotation_euler = (max(-0.26, min(0.26, ex)) * 0.6, 0, max(-0.5, min(0.5, ez)) * 0.8)
    blink = max(0.0, 1 - abs(f - N * 0.40) / 3.0)   # one blink, ~6 frames
    for l in lids:
        l.rotation_euler = (math.radians(l['open_deg'] + blink * (20 - l['open_deg'])), 0, 0)
    sc.render.filepath = os.path.join(OUT, f'f{f:04d}.png'); bpy.ops.render.render(write_still=True)
print('DONE', N)
