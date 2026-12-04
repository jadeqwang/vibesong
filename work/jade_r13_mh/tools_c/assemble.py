"""assemble.py -- blender -b BASE.blend -P assemble.py -- TAG [dev] [nostyle] [nohair] [nooutfit]
dev: BASE is base/mh*.blend in MakeHuman space; whole figure gets the head similarity (uniform) so the head is in final space.
Otherwise BASE is the fitted blend (body on r12 skeleton, head already in final space)."""
import bpy, sys, os, json, numpy as np, importlib
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
import stylize, facemat
R = os.path.dirname(T)
args = sys.argv[sys.argv.index('--') + 1:]; tag = args[0]
arm = bpy.data.objects['Armature']
MESH = [o for o in bpy.data.objects if o.type == 'MESH']
def each_key(o, fn):
    me = o.data; n = len(me.vertices)
    blocks = list(me.shape_keys.key_blocks) if me.shape_keys else []
    for kb in blocks:
        a = np.empty(n * 3, 'f'); kb.data.foreach_get('co', a); kb.data.foreach_set('co', fn(a.reshape(-1, 3).astype('d')).ravel().astype('f'))
    a = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', a)
    if blocks: blocks[0].data.foreach_get('co', a)
    else: a = fn(a.reshape(-1, 3).astype('d')).ravel().astype('f')
    me.vertices.foreach_set('co', a); me.update()
def bones(fn, only=None):
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for e in arm.data.edit_bones:
        if only and e.name not in only: continue
        h = fn(np.array([list(e.head)]))[0]; t = fn(np.array([list(e.tail)]))[0]; e.head = h; e.tail = t
    bpy.ops.object.mode_set(mode='OBJECT')
if 'dev' in args:
    for o in MESH: each_key(o, stylize.SIM)
    bones(stylize.SIM)
if 'nostyle' not in args:
    stylize.apply(bpy, arm, each_key, bones)
if 'Lashes' in bpy.data.objects and 'lashes' not in args: bpy.data.objects.remove(bpy.data.objects['Lashes'])
facemat.setup(bpy, R, args, tag)
SPH_K = 0.6
import lashes; lashes.build(bpy, arm)
if 'nosph' not in args:
    # anime-style face normals: blend the head's shading normals toward a sphere so the soft ramp shows one clean form, not every MH lump;
    # morph normals are not exported, so expressions do not crease the shading either.
    import numpy as np
    body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices)
    co = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    nr = np.empty(n * 3, 'f'); me.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3)
    q = stylize.P; c = np.array([0.0, 0.0, q['eye_z'] - q['feat_down'] - 0.01])
    sph = co - c; sph /= np.linalg.norm(sph, axis=1)[:, None] + 1e-9
    w = stylize.sstep(q['chin'] - 0.02, q['chin'] + 0.03, co[:, 2]) * stylize.sstep(0.03, -0.02, co[:, 1]) * SPH_K
    inner = np.zeros(n); vg = body.vertex_groups.get('inner'); 
    if vg:
        for v in me.vertices:
            for g in v.groups:
                if g.group == vg.index and g.weight > 0.5: inner[v.index] = 1
    w *= (1 - inner)
    nc = np.array(q['nose_c']); w *= 1 - 0.75 * np.exp(-(((co[:, 0] - nc[0]) / 0.016) ** 2 + ((co[:, 2] - nc[2] + 0.004) / 0.016) ** 2)) * (co[:, 1] < nc[1] + 0.03)
    nn = nr * (1 - w[:, None]) + sph * w[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
    me.normals_split_custom_set_from_vertices([tuple(x) for x in nn])
    print('SPHNORMALS', float(w.max()), int((w > 0.01).sum()))
# ---- hair (hair/hair.blend: objects JadeHair*, groups = Head + Spring_Hair*; hair/spring_bones.json like r12)
HD = next((d for d in ('hair_c', 'hair_b', 'hair') if os.path.exists(f'{R}/{d}/hair.blend')), 'hair')
hf = f'{R}/{HD}/hair.blend'
if os.path.exists(hf) and 'nohair' not in args:
    with bpy.data.libraries.load(hf) as (src, dst): dst.objects = [n for n in src.objects if n.startswith('JadeHair')]
    sp = f'{R}/{HD}/spring_bones.json'
    if os.path.exists(sp):
        spec = json.load(open(sp)); spec = spec.get('bones', spec) if isinstance(spec, dict) else spec
        if isinstance(spec, dict): spec = [dict(v, name=k) for k, v in spec.items()]
        bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones
        for b in spec:
            if b['name'] in eb: continue
            e = eb.new(b['name']); e.head = b['head']; e.tail = b['tail']
        for b in spec: eb[b['name']].parent = eb[b['parent']]
        bpy.ops.object.mode_set(mode='OBJECT')
    for o in dst.objects:
        if o is None: continue
        bpy.context.scene.collection.objects.link(o)
        for m in list(o.modifiers):
            if m.type == 'ARMATURE': o.modifiers.remove(m)
        o.parent = arm; md = o.modifiers.new('Armature', 'ARMATURE'); md.object = arm
if 'nooutfit' in args:
    for o in list(bpy.data.objects):
        if o.name.startswith('Jade') and not o.name.startswith('JadeHair'): bpy.data.objects.remove(o)
os.makedirs(f'{R}/build', exist_ok=True)
try:
    body = bpy.data.objects['Body']; co = np.array([list(v.co) for v in body.data.vertices])
    E = bpy.data.objects['Eyes']; ev = np.array([list(v.co) for v in E.data.vertices]); er = ev[ev[:, 0] > 0]
    ex = float((er[:, 0].max() + er[:, 0].min()) / 2); ez = float((er[:, 2].max() + er[:, 2].min()) / 2)
    mid = co[(np.abs(co[:, 0]) < 0.006) & (co[:, 2] > ez - 0.16) & (co[:, 2] < ez + 0.2)]
    fy = mid[:, 1].min(); chin = float(mid[mid[:, 1] < fy + 0.045][:, 2].min())
    lo = mid[(mid[:, 2] < ez - 0.01)]; nose = lo[np.argmin(lo[:, 1])]
    g = {x.name: x.index for x in body.vertex_groups}.get('lips')
    lv = np.array([list(v.co) for v in body.data.vertices if any(q.group == g and q.weight > 0.3 for q in v.groups)])
    def hw(z, face=True):
        m = (np.abs(co[:, 2] - z) < 0.004) & ((co[:, 1] < -0.005) if face else (co[:, 1] < 0.08))
        return float(np.abs(co[m, 0]).max()) if m.any() else 0.0
    iod = 2 * ex; mz = float((lv[:, 2].min() + lv[:, 2].max()) / 2)
    lm = dict(eye_x=ex, eye_z=ez, iod=iod, eye_r=float((er[:, 0].max() - er[:, 0].min()) / 2), chin=chin, crown=float(co[:, 2].max()), nose_z=float(nose[2]), mouth_z=mz, mouth_hw=float(np.abs(lv[:, 0]).max()),
        r_face_eye=2 * hw(ez) / iod, r_all_eye=2 * hw(ez, False) / iod, r_eye_chin=(ez - chin) / iod, r_eye_nose=(ez - nose[2]) / iod, r_eye_mouth=(ez - mz) / iod,
        r_jaw_mouth=2 * hw(mz) / iod, r_jaw_low=2 * hw(mz - 0.5 * (mz - chin)) / iod, r_neck=2 * hw(chin - 0.02, False) / iod, r_mouth_w=2 * float(np.abs(lv[:, 0]).max()) / iod, r_ear=2 * hw(ez - 0.035, False) / iod)
    json.dump(lm, open(f'{R}/build/{tag}_lm.json', 'w'), indent=1)
    print('LM', {k: round(v, 3) for k, v in lm.items()})
except Exception as ex_: print('LM_FAIL', ex_)
bpy.ops.wm.save_as_mainfile(filepath=f'{R}/build/{tag}.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in ('MESH', 'ARMATURE'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{R}/build/{tag}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
    export_morph=True, export_morph_normal=('nosph' in args), export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('EXPORTED', tag)
