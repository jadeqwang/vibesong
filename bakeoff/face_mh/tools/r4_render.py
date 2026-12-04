"""r4_render.py -- blender -b WD/s06_baked.blend -P r4_render.py -- JOBS.json
One lock hold renders every r4 variant from the Faceit-baked head (never saved over; optional copy saved per variant):
JOBS = {"src_glb":..., "out": dir, "device": "GPU"|"CPU", "variants": [{"name": "A", "skin": png|null (null = keep r3),
"eye": png|null, "shade": "pbr"|"toon", "keys": npz of corrected shape keys (Head: sk_<name> world coords) or null,
"save": blend path or null, "shots": ["close","turn","expr","jaw"]}]}
close = alone + ctx (glb hair/body, old face cut away) at front / q34 / side; turn = ctx turntable; expr = expression sheet;
jaw = jawOpen 0/0.5/1 at front + side."""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
J = json.load(open(sys.argv[sys.argv.index('--') + 1])); OUT = J['out']; os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    if J.get('device', 'GPU') == 'GPU':
        pr.compute_device_type = 'OPTIX'; pr.get_devices()
        for d in pr.devices: d.use = d.type != 'CPU'
        sc.cycles.device = 'GPU'
    else: sc.cycles.device = 'CPU'
except Exception as e:
    print('INFO gpu fallback', e); sc.cycles.device = 'CPU'
print('INFO device', sc.cycles.device)
sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.42, 0.45, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
L = bpy.data.lights.new('key', 'SUN'); L.energy = 2.2; L.angle = 0.3; lo = bpy.data.objects.new('key', L); sc.collection.objects.link(lo)
lo.rotation_euler = (math.radians(55), 0, math.radians(-30))
F = bpy.data.lights.new('fill', 'SUN'); F.energy = 0.8; fo = bpy.data.objects.new('fill', F); sc.collection.objects.link(fo)
fo.rotation_euler = (math.radians(70), 0, math.radians(50))
KEYDIR = (lo.rotation_euler.to_matrix() @ V((0, 0, 1))).normalized()   # direction towards the key light (matrix_world is not updated yet)
print('INFO keydir', tuple(round(x, 3) for x in KEYDIR))
for o in bpy.data.objects:
    if o.type == 'ARMATURE' or o.name.startswith('facial_landmarks'): o.hide_render = True
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data.action = None
head = bpy.data.objects['Head']; eyes = [bpy.data.objects['Eye.L'], bpy.data.objects['Eye.R']]
mine = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('facial_landmarks')]
ec = sum((sum((e.matrix_world @ v.co for v in e.data.vertices), V()) / len(e.data.vertices) for e in eyes), V()) / 2
HC = ec + V((0, 0.06, -0.01))   # head centre for the toon sphere normals
cam = bpy.data.cameras.new('c'); cam.lens = 85; co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
def place(yaw, target, dist):
    co.location = (target[0] + dist * math.sin(yaw), target[1] - dist * math.cos(yaw), target[2]); co.rotation_euler = (math.pi / 2, 0, yaw)
HEADT = (ec.x, ec.y + 0.03, ec.z - 0.03)
# context: glb hair/body with the old face cut away
before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=J['src_glb']); glb = list(set(bpy.data.objects) - before)
for o in glb:
    if o.type == 'MESH': mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    else: o.hide_render = True
gmesh = [o for o in glb if o.type == 'MESH']; body = [o for o in gmesh if o.name == 'body'][0]
dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(head, dg)
cut = body.copy(); cut.data = body.data.copy(); sc.collection.objects.link(cut)
bm = bmesh.new(); bm.from_mesh(cut.data); kill = []
for v in bm.verts:
    loc, n, i, d = bvh.find_nearest(v.co)
    if loc is None: continue
    if d < 0.004 or ((v.co - loc).dot(n) < 0 and d < 0.05): kill.append(v)
bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(cut.data); bm.free()
ctx = [cut] + [o for o in gmesh if o is not body]
def show(objs):
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = o not in objs
# originals to restore between variants
orig_mats = {o.name: [s.material for s in o.material_slots] for o in mine}
orig_keys = {}
for o in mine:
    if o.data.shape_keys:
        orig_keys[o.name] = {k.name: np.array([d.co[:] for d in k.data]) for k in o.data.shape_keys.key_blocks}
def img(p):
    i = bpy.data.images.load(p, check_existing=False); return i
def mat_pbr(name, im, rough=0.55, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    if emit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m
def mat_toon(name, im, shadow=(0.86, 0.70, 0.72), sphere=0.55, soft=0.04, thr=0.18, lit=1.0, emit_only=False):
    """cel ramp on a fake key light (works in Cycles): colour = tex * mix(shadow tint, 1, step(N'.L)); N' = normal blended
    towards head-sphere normals (clean anime face shadows)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
    out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); Lk(em.outputs[0], out.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = im
    if emit_only:
        Lk(t.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = lit; return m
    g = N('ShaderNodeNewGeometry')
    sub = N('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; Lk(g.outputs['Position'], sub.inputs[0]); sub.inputs[1].default_value = HC
    nrm1 = N('ShaderNodeVectorMath'); nrm1.operation = 'NORMALIZE'; Lk(sub.outputs[0], nrm1.inputs[0])
    mix = N('ShaderNodeMix'); mix.data_type = 'VECTOR'; mix.inputs['Factor'].default_value = sphere
    Lk(g.outputs['Normal'], mix.inputs[4]); Lk(nrm1.outputs[0], mix.inputs[5])
    nrm2 = N('ShaderNodeVectorMath'); nrm2.operation = 'NORMALIZE'; Lk(mix.outputs[1], nrm2.inputs[0])
    dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; Lk(nrm2.outputs[0], dot.inputs[0]); dot.inputs[1].default_value = KEYDIR
    rp = N('ShaderNodeMapRange'); rp.inputs['From Min'].default_value = thr - soft; rp.inputs['From Max'].default_value = thr + soft
    Lk(dot.outputs['Value'], rp.inputs['Value'])
    mc = N('ShaderNodeMix'); mc.data_type = 'RGBA'; Lk(rp.outputs[0], mc.inputs['Factor'])
    mc.inputs[6].default_value = (*shadow, 1); mc.inputs[7].default_value = (1, 1, 1, 1)
    mul = N('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    Lk(t.outputs['Color'], mul.inputs[6]); Lk(mc.outputs[2], mul.inputs[7])
    Lk(mul.outputs[2], em.inputs['Color']); em.inputs['Strength'].default_value = lit
    return m
def setmat(o, m):
    for s in o.material_slots: s.material = m
SH = [('neutral', {}), ('blink', {'eyeBlinkLeft': 1, 'eyeBlinkRight': 1}), ('smile', {'mouthSmileLeft': 1, 'mouthSmileRight': 1}),
      ('jaw open', {'jawOpen': 1}), ('jaw open half', {'jawOpen': .5}), ('viseme A', {'aa_02': 1}), ('viseme E', {'ey_eh_uh_04': 1}),
      ('viseme O', {'ow_08': 1}), ('viseme M', {'p_b_m_21': 1}), ('viseme I', {'y_iy_ih_ix_06': 1}), ('viseme U', {'w_uw_07': 1}),
      ('brows up', {'browInnerUp': 1, 'browOuterUpLeft': 1, 'browOuterUpRight': 1}), ('look left', {'eyeLookOutLeft': 1, 'eyeLookInRight': 1}),
      ('jaw open 3-4', {'jawOpen': .8}), ('viseme A 3-4', {'aa_02': 1}), ('smile 3-4', {'mouthSmileLeft': 1, 'mouthSmileRight': 1})]
def setk(vals):
    for o in mine:
        if o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks[1:]: k.value = vals.get(k.name, 0.0)
def shot(path, yaw, target=HEADT, dist=0.75, res=640, samples=32):
    sc.render.resolution_x = sc.render.resolution_y = res; sc.cycles.samples = samples
    place(yaw, target, dist); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
VIEWS = {'front': 0.0, 'q34': math.radians(35), 'side': math.radians(90)}
for var in J['variants']:
    nm = var['name']; od = os.path.join(OUT, nm); os.makedirs(od, exist_ok=True)
    for o in mine:
        for s, m in zip(o.material_slots, orig_mats[o.name]): s.material = m
        if o.name in orig_keys:
            for k in o.data.shape_keys.key_blocks: k.data.foreach_set('co', orig_keys[o.name][k.name].ravel())
    if var.get('keys'):
        K = np.load(var['keys']); n_set = 0
        for o in mine:
            if not o.data.shape_keys: continue
            mwi = np.array(o.matrix_world.inverted())
            for k in o.data.shape_keys.key_blocks:
                kk = f'{o.name}|{k.name}'
                if kk in K:
                    W = K[kk]; loc = W @ mwi[:3, :3].T + mwi[:3, 3]; k.data.foreach_set('co', loc.astype(np.float32).ravel()); n_set += 1
        print('INFO keys replaced', n_set)
    shade = var.get('shade', 'pbr')
    if var.get('skin'):
        si = img(var['skin'])
        setmat(head, mat_toon('skin_' + nm, si, **var.get('toon', {})) if shade == 'toon' else mat_pbr('skin_' + nm, si))
    if var.get('eye'):
        ei = img(var['eye'])
        em = mat_toon('eye_' + nm, ei, emit_only=True, lit=var.get('eye_lit', 1.0)) if shade == 'toon' else mat_pbr('eye_' + nm, ei, rough=0.12, emit=0.15)
        for e in eyes: setmat(e, em)
    if shade == 'toon':
        for n_, rgb in (('Teeth.U', (0.80, 0.77, 0.75)), ('Teeth.L', (0.80, 0.77, 0.75)), ('Tongue', (0.78, 0.42, 0.45))):
            o = bpy.data.objects.get(n_)
            if o:
                m = bpy.data.materials.new('flat_' + n_); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
                e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (*rgb, 1); e_.inputs['Strength'].default_value = 0.9
                o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e_.outputs[0], o_.inputs[0]); setmat(o, m)
    if var.get('save'):
        bpy.ops.wm.save_as_mainfile(filepath=var['save'], copy=True)
    shots = var.get('shots', ['close'])
    setk({})
    if 'close' in shots:
        for vn, yaw in VIEWS.items():
            show(mine); shot(os.path.join(od, f'alone_{vn}.png'), yaw)
            show(mine + ctx); shot(os.path.join(od, f'ctx_{vn}.png'), yaw)
            show(mine + ctx); shot(os.path.join(od, f'eyes_{vn}.png'), yaw, (ec.x, ec.y, ec.z - 0.02), 0.40)
    if 'jaw' in shots:
        show(mine)
        for v_ in (0.0, 0.5, 1.0):
            setk({'jawOpen': v_})
            for vn in ('front', 'side'): shot(os.path.join(od, f'jaw{int(v_ * 100):03d}_{vn}.png'), VIEWS[vn], dist=0.62, res=420, samples=24)
        setk({})
    if 'expr' in shots:
        show(mine + ctx); ed = os.path.join(od, 'expr'); os.makedirs(ed, exist_ok=True)
        for i, (n_, vals) in enumerate(SH):
            setk(vals); shot(os.path.join(ed, f'{i:02d}_{n_.replace(" ", "_")}.png'), math.radians(35) if '3-4' in n_ else 0.0, dist=0.62, res=420, samples=24)
        setk({})
    if 'turn' in shots:
        show(mine + ctx); td = os.path.join(od, 'turn'); os.makedirs(td, exist_ok=True); NT = J.get('turn_frames', 48)
        for k in range(NT):
            shot(os.path.join(td, f'{k:03d}.png'), 2 * math.pi * k / NT, dist=0.86, res=480, samples=16)
    print('VARIANT done', nm, flush=True)
print('DONE')
