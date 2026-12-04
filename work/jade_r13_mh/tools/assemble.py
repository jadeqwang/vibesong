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
    nn = nr * (1 - w[:, None]) + sph * w[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
    me.normals_split_custom_set_from_vertices([tuple(x) for x in nn])
    print('SPHNORMALS', float(w.max()), int((w > 0.01).sum()))
# ---- hair (hair/hair.blend: objects JadeHair*, groups = Head + Spring_Hair*; hair/spring_bones.json like r12)
hf = f'{R}/hair/hair.blend'
if os.path.exists(hf) and 'nohair' not in args:
    with bpy.data.libraries.load(hf) as (src, dst): dst.objects = [n for n in src.objects if n.startswith('JadeHair')]
    sp = f'{R}/hair/spring_bones.json'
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
os.makedirs(f'{R}/build', exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{R}/build/{tag}.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in ('MESH', 'ARMATURE'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{R}/build/{tag}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
    export_morph=True, export_morph_normal=('nosph' in args), export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('EXPORTED', tag)
