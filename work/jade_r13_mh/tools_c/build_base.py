"""build_base.py -- blender -b --offline-mode -P build_base.py -- CFG.json OUT.blend
MakeHuman (MPFB2, CC0 assets) full body: macro + shaping targets baked, Mixamo rig + weights, eyes/teeth/tongue/lashes proxies,
MH expression unit targets loaded as shape keys (also transferred to lashes/teeth/tongue by surface binding).
Objects out: Body (helpers removed), Eyes, Teeth, Tongue, Lashes, Armature (Mixamo names + LeftEye/RightEye)."""
import bpy, bmesh, os, sys, json, glob, numpy as np, addon_utils
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from mathutils.geometry import barycentric_transform
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
MD = os.path.expanduser('~/.config/blender/4.5/extensions/user_default/mpfb/data')
U = os.path.expanduser('~/.config/blender/4.5/extensions/.user/user_default/mpfb/data')
a = sys.argv[sys.argv.index('--') + 1:]
CFG = json.load(open(a[0])); OUT = a[1]
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o)
mac = TargetService.get_default_macro_info_dict()
m = CFG.get('macro', {})
mac.update(gender=m.get('gender', 0.0), age=m.get('age', 0.45), weight=m.get('weight', 0.4), muscle=m.get('muscle', 0.4),
           proportions=m.get('proportions', 0.5), height=m.get('height', 0.45), cupsize=m.get('cupsize', 0.35), firmness=0.5,
           race=m.get('race', {"asian": 1.0, "caucasian": 0.0, "african": 0.0}))
base = HumanService.create_human(macro_detail_dict=mac, scale=0.1, feet_on_ground=True, mask_helpers=False)
for name, w in CFG.get('pre', {}).items():
    p = TargetService.target_full_path(name)
    if p is None: print('MISSING target', name); continue
    TargetService.load_target(base, p, weight=w, name=name)
TargetService.bake_targets(base)
# feet on ground again after shaping
bodyg = base.vertex_groups['body'].index
zmin = min(v.co.z for v in base.data.vertices if any(g.group == bodyg for g in v.groups))
for v in base.data.vertices: v.co.z -= zmin
prox = {}
for typ, f, nm in [('Eyes', 'eyes/high-poly/high-poly.mhclo', 'Eyes'), ('Teeth', 'teeth/teeth_base/teeth_base.mhclo', 'Teeth'),
               ('Tongue', 'tongue/tongue01/tongue01.mhclo', 'Tongue'), ('Eyelashes', 'eyelashes/eyelashes01/eyelashes01.mhclo', 'Lashes')]:
    before = set(bpy.data.objects)
    HumanService.add_mhclo_asset(os.path.join(U, f), base, asset_type=typ, subdiv_levels=0, material_type='MAKESKIN',
                                 set_up_rigging=False, interpolate_weights=False, import_weights=False)
    o = [x for x in bpy.data.objects if x not in before][0]; o.name = nm; o.data.name = nm; prox[nm] = o
arm = HumanService.add_builtin_rig(base, 'mixamo', import_weights=True)
arm.name = 'Armature'; arm.data.name = 'Armature'
print('BONES', [b.name for b in arm.data.bones])
# expression units as shape keys
edir = os.path.join(MD, 'targets/expression/units/asian')
if base.data.shape_keys is None: base.shape_key_add(name='Basis')
for f in sorted(glob.glob(edir + '/*.target.gz')):
    nm = 'u_' + os.path.basename(f).replace('.target.gz', '')
    TargetService.load_target(base, f, weight=0.0, name=nm)
for name in CFG.get('debug_targets', []):
    p = TargetService.target_full_path(name)
    if p is None: print('MISSING target', name); continue
    TargetService.load_target(base, p, weight=0.0, name='t_' + name)
kbs = base.data.shape_keys.key_blocks
n = len(base.data.vertices)
def co(kb):
    x = np.empty(n * 3, 'f'); kb.data.foreach_get('co', x); return x.reshape(-1, 3).astype('d')
B = co(kbs[0]); D = {kb.name: co(kb) - B for kb in kbs[1:]}
print('KEYS', {k: round(float(np.abs(v).max()), 4) for k, v in D.items()})
# bind proxies (not eyes) to the full base surface (helpers included) and give them the same keys
me = base.data; me.calc_loop_triangles()
tris = [tuple(t.vertices) for t in me.loop_triangles]
bvh = BVHTree.FromPolygons([tuple(v) for v in B], tris)
for nm in ('Teeth', 'Tongue', 'Lashes'):
    o = prox[nm]; pm = o.data; o.shape_key_add(name='Basis')
    bind = []
    for v in pm.vertices:
        loc, nor, idx, dist = bvh.find_nearest(v.co)
        i0, i1, i2 = tris[idx]
        p0, p1, p2 = Vector(B[i0]), Vector(B[i1]), Vector(B[i2])
        # barycentric weights
        v0 = p1 - p0; v1 = p2 - p0; v2 = loc - p0
        d00 = v0.dot(v0); d01 = v0.dot(v1); d11 = v1.dot(v1); d20 = v2.dot(v0); d21 = v2.dot(v1); den = d00 * d11 - d01 * d01 or 1e-12
        b1 = (d11 * d20 - d01 * d21) / den; b2 = (d00 * d21 - d01 * d20) / den
        bind.append((i0, i1, i2, 1 - b1 - b2, b1, b2))
    I = np.array([b[:3] for b in bind]); W = np.array([b[3:] for b in bind])
    P = np.array([list(v.co) for v in pm.vertices])
    for k, d in D.items():
        dd = (d[I] * W[:, :, None]).sum(1)
        if np.abs(dd).max() < 1e-5: continue
        kb = o.shape_key_add(name=k); kb.data.foreach_set('co', (P + dd).ravel())
    print('PROXY', nm, len(pm.vertices), 'keys', len(o.data.shape_keys.key_blocks) - 1)
# eye bones
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
pfx = 'mixamorig:' if 'mixamorig:Head' in eb else ''
E = prox['Eyes']; ev = np.array([list(v.co) for v in E.data.vertices])
eyes = {}
for side, sel in (('Left', ev[:, 0] > 0), ('Right', ev[:, 0] < 0)):
    c = (ev[sel].max(0) + ev[sel].min(0)) / 2; eyes[side] = c.tolist()
    e = eb.new(pfx + side + 'Eye'); e.head = c; e.tail = c + np.array([0, -0.03, 0]); e.parent = eb[pfx + 'Head']
bpy.ops.object.mode_set(mode='OBJECT')
for b in arm.data.bones:
    if b.name.startswith('mixamorig:'): b.name = b.name[10:]
for g in base.vertex_groups:
    if g.name.startswith('mixamorig:'): g.name = g.name[10:]
def rigid(o, bone_of):
    for md in list(o.modifiers):
        if md.type == 'ARMATURE': o.modifiers.remove(md)
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
    for v in o.data.vertices:
        bn = bone_of(v)
        g = o.vertex_groups.get(bn) or o.vertex_groups.new(name=bn); g.add([v.index], 1.0, 'REPLACE')
    o.parent = arm; md = o.modifiers.new('Armature', 'ARMATURE'); md.object = arm
rigid(prox['Eyes'], lambda v: 'LeftEye' if v.co.x > 0 else 'RightEye')
for nm in ('Teeth', 'Tongue', 'Lashes'): rigid(prox[nm], lambda v: 'Head')
joints = {}
for g in base.vertex_groups:
    if g.name.startswith('joint-'):
        pts = [list(v.co) for v in base.data.vertices if any(x.group == g.index for x in v.groups)]
        if pts: joints[g.name] = np.mean(pts, 0).tolist()
# delete helpers from body, keep vertex-index map
keep = np.array([any(g.group == bodyg for g in v.groups) for v in base.data.vertices])
np.save(os.path.splitext(OUT)[0] + '_keep.npy', keep)
bm = bmesh.new(); bm.from_mesh(base.data); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v, k in zip(bm.verts, keep) if not k], context='VERTS'); bm.to_mesh(base.data); bm.free()
for md in list(base.modifiers):
    if md.type == 'MASK': base.modifiers.remove(md)
base.name = 'Body'; base.data.name = 'Body'
info = dict(joints=joints, eyes=eyes, height=max(v.co.z for v in base.data.vertices), groups=[g.name for g in base.vertex_groups],
            bones={b.name: [list(b.head_local), list(b.tail_local)] for b in arm.data.bones})
for o in bpy.data.objects:
    if o.type == 'MESH': info[o.name] = dict(v=len(o.data.vertices), f=len(o.data.polygons), mats=[m.name for m in o.data.materials if m])
json.dump(info, open(os.path.splitext(OUT)[0] + '_info.json', 'w'), indent=1)
print('INFO height', info['height'], 'eyes', eyes)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED')
