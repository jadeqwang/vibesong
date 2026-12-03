# EEVEE check renders for the bug proxies (Blender 4.5, --factory-startup; run under the GPU lock).
#   lineup:  blender -b --factory-startup --python render_check.py -- lineup OUTDIR          (five bugs + Jade, true scale; front + 3/4)
#   dance:   blender -b --factory-startup --python render_check.py -- dance GLB OUTDIR N    (N frames evenly over the clip, 3/4 view,
#            + feet.json: per-frame sole height / horizontal speed of both feet)
#   turn:    blender -b --factory-startup --python render_check.py -- turn GLB OUTDIR      (8-step turntable, rest pose)
import bpy, json, math, os, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
MODE = argv[0]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
REPO = os.path.abspath(os.path.join(ROOT, '../../..'))

def scene_base(res=(640, 640)):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    if os.environ.get('BUGS_CPU'):   # CPU preview (Cycles on CPU, no GPU use): iteration without the GPU lock
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('BUGS_SPP', '24')); sc.cycles.use_denoising = True
    else:
        for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
            try: sc.render.engine = eng; break
            except TypeError: pass
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.60, 0.58, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    # floor (light warm grey) + a faint grid for slide checks
    bpy.ops.mesh.primitive_plane_add(size=40); fl = bpy.context.object
    m = bpy.data.materials.new('floor'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.55, 0.52, 0.48, 1); b.inputs['Roughness'].default_value = 0.8; fl.data.materials.append(m)
    # key + fill
    k = bpy.data.lights.new('key', 'SUN'); k.energy = 3.2; k.angle = math.radians(8)
    ko = bpy.data.objects.new('key', k); sc.collection.objects.link(ko); ko.rotation_euler = (math.radians(50), 0, math.radians(-35))
    f = bpy.data.lights.new('fill', 'AREA'); f.energy = 250; f.size = 4; f.color = (0.75, 0.82, 1.0)
    fo = bpy.data.objects.new('fill', f); sc.collection.objects.link(fo); fo.location = (-3, -3, 2.5); fo.rotation_euler = (math.radians(60), 0, math.radians(-45))
    return sc

def camera(sc, loc, tgt, lens=50, ortho=None):
    c = bpy.data.cameras.new('cam'); c.lens = lens
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    co = bpy.data.objects.new('cam', c); sc.collection.objects.link(co); sc.camera = co
    co.location = Vector(loc); co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return co

def imp(path, x=0.0, yaw=0.0):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    for r in roots: r.location.x += x; r.rotation_mode = 'XYZ'; r.rotation_euler.z += yaw
    return new

def render(sc, fn):
    sc.render.filepath = fn; bpy.ops.render.render(write_still=True)

if MODE == 'lineup':
    out = argv[1]; os.makedirs(out, exist_ok=True)
    sc = scene_base((1600, 720))
    order = [('jade', os.path.join(REPO, 'bakeoff/common/characters/jade_down.glb')),
             ('ladybug', None), ('beetle', None), ('moth', None), ('caterpillar', None), ('firefly', None)]
    x = 0.0; xs = {}
    for nm, p in order:
        p = p or os.path.join(ROOT, nm + '.glb'); imp(p, x); xs[nm] = x
        if nm == 'caterpillar':
            for i in range(1, 5):   # followers trail behind (-Z glTF = +Y Blender)
                o = imp(os.path.join(ROOT, 'caterpillar_seg.glb'), x)
                for r in o:
                    if r.parent is None: r.location.y += 0.10 + 0.21 * i
        x += 0.78 if nm != 'jade' else 0.80
    # height ruler: 0.9 m and 0.7 m bars behind
    for h, col in ((0.9, (0.1, 0.1, 0.1, 1)), (0.7, (0.6, 0.1, 0.1, 1)), (1.6, (0.1, 0.1, 0.6, 1))):
        bpy.ops.mesh.primitive_cube_add(size=1); c = bpy.context.object; c.scale = (x + 0.8, 0.003, 0.003); c.location = (x / 2 - 0.3, 0.45, h)
        m = bpy.data.materials.new('r%.1f' % h); m.diffuse_color = col; m.use_nodes = True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = col; c.data.materials.append(m)
    cx = x / 2 - 0.3
    camera(sc, (cx, -9.0, 0.85), (cx, 0, 0.75), lens=50, ortho=None).data.lens = 62
    render(sc, os.path.join(out, 'lineup_front.png'))
    sc.camera.location = (cx + 3.5, -7.5, 1.6); sc.camera.rotation_euler = (Vector((cx, 0.3, 0.6)) - sc.camera.location).to_track_quat('-Z', 'Y').to_euler()
    render(sc, os.path.join(out, 'lineup_34.png'))
    json.dump(xs, open(os.path.join(out, 'lineup_x.json'), 'w'))

elif MODE == 'turn':
    glb, out = argv[1], argv[2]; os.makedirs(out, exist_ok=True)
    sc = scene_base((360, 480)); new = imp(glb)
    root = [o for o in new if o.parent is None][0]
    camera(sc, (0, -2.2, 0.55), (0, 0, 0.38), lens=55)
    root.rotation_mode = 'XYZ'
    for i in range(8):
        root.rotation_euler = (0, 0, math.radians(45 * i)); render(sc, os.path.join(out, 'turn_%d.png' % i))

elif MODE == 'dance':
    glb, out, N = argv[1], argv[2], int(argv[3]); os.makedirs(out, exist_ok=True)
    sc = scene_base((360, 480)); new = imp(glb)
    arm = [o for o in new if o.type == 'ARMATURE'][0]
    act = arm.animation_data.action; f0, f1 = [int(v) for v in act.frame_range]
    sc.frame_start, sc.frame_end = f0, f1
    pb = arm.pose.bones
    # feet trace over every frame
    tr = {'L': [], 'R': []}
    for fr in range(f0, f1 + 1):
        sc.frame_set(fr)
        for s, nm in (('L', 'LeftFoot'), ('R', 'RightFoot')):
            p = arm.matrix_world @ pb[nm].head; t = arm.matrix_world @ pb[nm.replace('Foot', 'ToeBase')].head
            tr[s].append([fr, p.x, p.y, p.z, t.z])
    fps = sc.render.fps / sc.render.fps_base
    json.dump({'fps': fps, 'frames': [f0, f1], 'trace': tr}, open(os.path.join(out, 'feet.json'), 'w'))
    # camera: 3/4 front, framing the hips path
    hx = [arm.matrix_world @ pb['Hips'].head for _ in [0]]
    sc.frame_set(f0); h0 = arm.matrix_world @ pb['Hips'].head
    cam = camera(sc, (h0.x + 1.4, h0.y - 2.6, 0.75), (h0.x, h0.y, 0.42), lens=45)
    picks = [int(round(f0 + (f1 - f0) * i / max(N - 1, 1))) for i in range(N)]
    fsum = Vector((0, 0, 0))            # mean facing over the clip (forward = left x up)
    for fr in range(f0, f1 + 1, 4):
        sc.frame_set(fr); l = (arm.matrix_world @ pb['LeftUpLeg'].head) - (arm.matrix_world @ pb['RightUpLeg'].head); l.z = 0
        fsum += l.normalized().cross(Vector((0, 0, 1)))
    fw = fsum.normalized(); side = fw.cross(Vector((0, 0, 1)))
    off = fw * 1.9 + side * (-0.9) + Vector((0, 0, 0.35))
    for i, fr in enumerate(picks):
        sc.frame_set(fr); h = arm.matrix_world @ pb['Hips'].head
        cam.location = Vector((h.x, h.y, 0.42)) + off; cam.rotation_euler = (Vector((h.x, h.y, 0.42)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        render(sc, os.path.join(out, 'd_%02d_f%04d.png' % (i, fr)))
