"""fit_body.py -- put the MakeHuman body (base/mh_b.blend) onto the r12 skeleton + outfit.
  blender -b ../jade_r12/build/jade_r12.blend -P tools/fit_body.py -- [out=base/fitted_b.blend] [notrim] [key=val ...]
The r12 blend is the BASE file (read only, saved under another name) so armature + outfit objects are byte-for-byte r12's.
Body: linear-blend skinning in numpy on every shape key, one affine per Mixamo bone (MH rest -> r12 rest).
Head: exactly stylize.SIM for every vertex with Head weight >= 0.99.  Then the body is trimmed to what the outfit shows."""
import bpy, bmesh, sys, os, json, numpy as np
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
import stylize
R = os.path.dirname(T)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = next((a for a in argv if a.endswith('.blend')), f'{R}/base/fitted_b.blend')
P = dict(
    hand_s=1.08,                 # uniform hand scale (MH hand 15.1 cm wrist->tip at 1.0; r12 15.2 cm)
    fore_c=1.04, arm_c=1.04,     # cross-section scale forearm / upper arm
    sh_c=1.0,
    neck_cx=0.90, neck_cy=0.86,  # neck cross-section (x lateral, y depth)
    sp2_cx=0.84, sp2_cy=1.0,     # upper chest (shoulder joints: MH 0.137 -> r12 0.108)
    sp1_cx=0.87, sp1_cy=0.95,
    sp_cx=0.87, sp_cy=0.95,
    hip_cx=0.95, hip_cy=1.0,
    leg_c=1.0,
    torso_dy=0.013,              # MH belly/back sit further forward of the spine joints than r12's body: whole torso moved back
    neck_dy=0.012,               # neck base moved back (MH neck leans forward; the r12 mock-neck is upright)
    clamp_margin=0.004, clamp_iters=5,   # keep covered skin this far inside the garments (radially), smoothed into the visible skin
    # trim (final space, same cuts as r12's JadeBodyTrim unless noted)
    z_leg=0.992, z_top0=1.118, z_neck=1.318, x_arm=0.465,   # x_arm: r12 0.495; 3 cm more forearm kept inside the cuff
)
for a in argv:
    if '=' in a:
        k, v = a.split('='); P[k] = float(v)
SIM = stylize.SIM
E3 = np.eye(3)
def unit(v): return v / np.linalg.norm(v)
def rmin(a, b):
    """minimal rotation taking unit a onto unit b"""
    a = unit(a); b = unit(b); v = np.cross(a, b); c = float(a @ b); s = np.linalg.norm(v)
    if s < 1e-9: return E3.copy()
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]) / s
    return E3 + s * K + (1 - c) * K @ K

# ------------------------------------------------------------------ scene: r12 base, append MH objects
arm = bpy.data.objects['Armature']
for n in ('Face', 'JadeBodyTrim', 'JadeHair'):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
with bpy.data.libraries.load(f'{R}/base/mh_b.blend') as (src, dst):
    dst.objects = ['Body', 'Eyes', 'Teeth', 'Tongue', 'Lashes', 'Armature']
mh = {}
for o in dst.objects:
    bpy.context.scene.collection.objects.link(o)
    mh['Armature' if o.type == 'ARMATURE' else o.name.split('.')[0]] = o
mharm = mh.pop('Armature')
for k, o in mh.items(): o.name = k; o.data.name = k
MB = {b.name: (np.array(b.head_local), np.array(b.tail_local)) for b in mharm.data.bones}
RB = {b.name: (np.array(b.head_local), np.array(b.tail_local)) for b in arm.data.bones}
mh_roll = {}
bpy.context.view_layer.objects.active = mharm; bpy.ops.object.mode_set(mode='EDIT')
for e in mharm.data.edit_bones: mh_roll[e.name] = e.roll
bpy.ops.object.mode_set(mode='OBJECT')
mh_h = lambda n: MB[n][0]; r_h = lambda n: RB[n][0]

# ------------------------------------------------------------------ per-bone affines  p -> A (p - o_m) + o_r
AFF = {}
def shear(b, child, cx, cy, anchor_tail=False, vm=None, vr=None, dy=0.0, dy_tail=None):
    """torso/neck: no rotation; child-joint vector maps exactly, horizontal sections scale (cx, cy)"""
    if vm is None: vm = mh_h(child) - mh_h(b); vr = r_h(child) - r_h(b)
    D = np.diag([cx, cy, 1.0]); e = np.array([0, 0, 1.0])
    A = D + np.outer(vr - D @ vm, e) / (e @ vm)
    if dy_tail is not None: vr = vr + np.array([0, dy_tail - dy, 0.0])
    A = D + np.outer(vr - D @ vm, e) / (e @ vm)
    o = np.array([0, dy, 0.0]); ot = np.array([0, dy if dy_tail is None else dy_tail, 0.0])
    AFF[b] = (A, mh_h(child), r_h(child) + ot) if anchor_tail else (A, mh_h(b), r_h(b) + o)
def limb(b, Rb, s_len, s_c, dm):
    dm = unit(dm); AFF[b] = (Rb @ (s_c * E3 + (s_len - s_c) * np.outer(dm, dm)), mh_h(b), r_h(b))
# Hips: anchored at the Spine joint; height ratio (hip joints -> spine joint)
ul_m = (mh_h('LeftUpLeg') + mh_h('RightUpLeg')) / 2; ul_r = (r_h('LeftUpLeg') + r_h('RightUpLeg')) / 2
TD, ND = P['torso_dy'], P['neck_dy']
shear('Hips', 'Spine', P['hip_cx'], P['hip_cy'], anchor_tail=True, vm=mh_h('Spine') - ul_m, vr=r_h('Spine') - ul_r, dy=TD)
shear('Spine', 'Spine1', P['sp_cx'], P['sp_cy'], dy=TD)
shear('Spine1', 'Spine2', P['sp1_cx'], P['sp1_cy'], dy=TD)
shear('Spine2', 'Neck', P['sp2_cx'], P['sp2_cy'], dy=TD, dy_tail=ND)
shear('Neck', 'Head', P['neck_cx'], P['neck_cy'], dy=ND, dy_tail=0.0)
AFF['Head'] = (stylize.S * E3, stylize.J_MH, stylize.J_FIN)
ROT = {}
for sd in ('Left', 'Right'):
    H, F, A_, S_ = sd + 'Hand', sd + 'ForeArm', sd + 'Arm', sd + 'Shoulder'
    def frame(h):
        x = unit(h(sd + 'HandMiddle1') - h(H)); y = h(sd + 'HandPinky1') - h(sd + 'HandIndex1'); y = unit(y - (y @ x) * x)
        return np.stack([x, y, np.cross(x, y)], 1)
    Rh = frame(r_h) @ frame(mh_h).T
    df_m = mh_h(H) - mh_h(F); df_r = r_h(H) - r_h(F)
    Rf = rmin(Rh @ unit(df_m), df_r) @ Rh
    da_m = mh_h(F) - mh_h(A_); da_r = r_h(F) - r_h(A_)
    Ra = rmin(Rf @ unit(da_m), da_r) @ Rf
    ds_m = mh_h(A_) - mh_h(S_); ds_r = r_h(A_) - r_h(S_)
    Rs = rmin(ds_m, ds_r)
    ROT[H] = Rh
    AFF[H] = (P['hand_s'] * Rh, mh_h(H), r_h(H))
    limb(F, Rf, np.linalg.norm(df_r) / np.linalg.norm(df_m), P['fore_c'], df_m)
    limb(A_, Ra, np.linalg.norm(da_r) / np.linalg.norm(da_m), P['arm_c'], da_m)
    limb(S_, Rs, np.linalg.norm(ds_r) / np.linalg.norm(ds_m), P['sh_c'], ds_m)
    U, L, Ft, To = sd + 'UpLeg', sd + 'Leg', sd + 'Foot', sd + 'ToeBase'
    du_m = mh_h(L) - mh_h(U); du_r = r_h(L) - r_h(U); Ru = rmin(du_m, du_r)
    dl_m = mh_h(Ft) - mh_h(L); dl_r = r_h(Ft) - r_h(L); Rl = rmin(Ru @ unit(dl_m), dl_r) @ Ru
    dt_m = mh_h(To) - mh_h(Ft); dt_r = r_h(To) - r_h(Ft); Rt = rmin(Rl @ unit(dt_m), dt_r) @ Rl
    limb(U, Ru, np.linalg.norm(du_r) / np.linalg.norm(du_m), P['leg_c'], du_m)
    limb(L, Rl, np.linalg.norm(dl_r) / np.linalg.norm(dl_m), P['leg_c'], dl_m)
    limb(Ft, Rt, np.linalg.norm(dt_r) / np.linalg.norm(dt_m), 1.0, dt_m)
    AFF[To] = (Rt * 1.0, mh_h(To), r_h(To))
def hand_xf(sd, p):
    A, om, orr = AFF[sd + 'Hand']; return (p - om) @ A.T + orr

# ------------------------------------------------------------------ Body: LBS on every key
body = mh['Body']; me = body.data; n = len(me.vertices)
gname = {g.index: g.name for g in body.vertex_groups}
bones = [b for b in AFF] + [g.name for g in body.vertex_groups if 'Hand' in g.name and g.name not in AFF and g.name in MB]
bi = {b: i for i, b in enumerate(bones)}
W = np.zeros((n, len(bones)))
for v in me.vertices:
    for g in v.groups:
        j = bi.get(gname[g.group])
        if j is not None: W[v.index, j] = g.weight
assert (W.sum(1) > 0.05).all(), 'unweighted verts'   # MH weights are not normalised (sums 0.2..1.5); the armature modifier normalises, so do we
W /= W.sum(1, keepdims=True)
hw = W[:, bi['Head']].copy()
LOCK = hw >= 0.99
# deformation weights: Head weight >= 0.99 -> exactly 1 (others rescaled), so those verts are pure SIM
h2 = np.clip(hw / 0.99, 0, 1); Wd = W.copy()
rest = 1 - hw; f = np.where(rest > 1e-9, (1 - h2) / np.maximum(rest, 1e-9), 0.0)
Wd *= f[:, None]; Wd[:, bi['Head']] = h2
assert np.allclose(Wd.sum(1), 1)
def aff_of(b):
    if b in AFF: return AFF[b]
    return AFF[('Left' if b.startswith('Left') else 'Right') + 'Hand']      # fingers ride the hand (rigid + uniform scale)
def lbs(p):
    out = np.zeros_like(p)
    for b, j in bi.items():
        w = Wd[:, j]; m = w > 0
        if not m.any(): continue
        A, om, orr = aff_of(b)
        out[m] += w[m, None] * ((p[m] - om) @ A.T + orr)
    out[LOCK] = SIM(p[LOCK])
    return out
def get_co(src, n):
    a = np.empty(n * 3, 'f'); src.foreach_get('co', a); return a.reshape(-1, 3).astype('d')
def each_key(o, fn):
    m_ = o.data; n_ = len(m_.vertices)
    blocks = list(m_.shape_keys.key_blocks) if m_.shape_keys else []
    for kb in blocks: kb.data.foreach_set('co', fn(get_co(kb.data, n_)).ravel().astype('f'))
    if blocks: a = get_co(blocks[0].data, n_)
    else: a = fn(get_co(m_.vertices, n_))
    m_.vertices.foreach_set('co', a.ravel().astype('f')); m_.update()
ORIG = get_co(me.vertices, n)
ia = me.attributes.new('mh_index', 'INT', 'POINT'); ia.data.foreach_set('value', np.arange(n, dtype='i'))
each_key(body, lbs)
FIT = get_co(me.vertices, n)
side_w = lambda sd: sum(W[:, j] for b, j in bi.items() if b.startswith(sd) and ('Arm' in b or 'Hand' in b or 'Shoulder' in b))
armw = side_w('Left') + side_w('Right')
legw = sum(W[:, j] for b, j in bi.items() if 'Leg' in b or 'Foot' in b or 'Toe' in b)
x, y, z = FIT.T
keep_head = (z > P['z_neck']) & (armw < 0.3) & ((np.abs(x) < 0.07) | (hw > 0.5))
keep_mid = (z > P['z_leg']) & (z < P['z_top0']) & (armw < 0.3) & (np.abs(x) < 0.25)
keep_hand = np.abs(x) > P['x_arm']
KEEP = keep_head | keep_mid | keep_hand
# ---- garment clamp: covered torso/neck skin stays clamp_margin inside the innermost garment surface (radial, horizontal rays
# from the body axis), the radial scale field is smoothed (min with neighbour mean) so there is no step at a hem; head-lock verts never move.
from mathutils.bvhtree import BVHTree
from mathutils import Vector
gv = []; gp = []
for gn in ('JadeTop', 'JadeJacket', 'JadePants'):
    gm = bpy.data.objects[gn].data; o0 = len(gv)
    gv += [tuple(v.co) for v in gm.vertices]; gp += [tuple(o0 + i for i in pl.vertices) for pl in gm.polygons]
gbvh = BVHTree.FromPolygons(gv, gp)
ZONES = (('midriff', 0.90, 1.22, -0.045), ('neck', 1.28, 1.40, 0.016))
yc = np.where(FIT[:, 2] < 1.25, ZONES[0][3], ZONES[1][3])
fsc = np.ones(n)
for nm_, z0, z1, _ in ZONES:
    for i in np.where((np.abs(FIT[:, 0]) < 0.25) & (FIT[:, 2] > z0) & (FIT[:, 2] < z1) & ~LOCK & KEEP)[0]:
        p_ = FIT[i]; d_ = np.array([p_[0], p_[1] - yc[i], 0.0]); r_ = np.linalg.norm(d_)
        if r_ < 1e-4: continue
        loc = gbvh.ray_cast(Vector((0, yc[i], p_[2])), Vector(d_ / r_), 0.4)[0]
        if loc is None: continue
        rg = np.hypot(loc[0], loc[1] - yc[i]) - P['clamp_margin']
        if rg < r_: fsc[i] = rg / r_
raw_min = fsc.min(); n_cl = int((fsc < 1).sum())
ed = np.empty(len(me.edges) * 2, 'i'); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
deg = np.bincount(ed.ravel(), minlength=n).astype('d')
for _ in range(int(P['clamp_iters'])):
    acc = np.zeros(n); np.add.at(acc, ed[:, 0], fsc[ed[:, 1]]); np.add.at(acc, ed[:, 1], fsc[ed[:, 0]])
    fsc = np.minimum(fsc, acc / np.maximum(deg, 1)); fsc[LOCK] = 1.0
DCL = np.zeros_like(FIT); DCL[:, 0] = FIT[:, 0] * (fsc - 1); DCL[:, 1] = (FIT[:, 1] - yc) * (fsc - 1)
print('FIT clamp: verts clamped %d, strongest radial scale %.3f, max move %.4f m' % (n_cl, raw_min, np.linalg.norm(DCL, axis=1).max()))
each_key(body, lambda p: p + DCL)
FIT = get_co(me.vertices, n)
err = np.abs(FIT[LOCK] - SIM(ORIG[LOCK])).max()
print('FIT head-lock verts', int(LOCK.sum()), 'basis max err vs SIM', err)
for nm in ('Eyes', 'Teeth', 'Tongue', 'Lashes'): each_key(mh[nm], SIM)

# ------------------------------------------------------------------ armature: fingers, eyes, drop hair springs
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones
for e in list(eb):
    if e.name.startswith('Spring_Hair'): eb.remove(e)
for e in eb:
    sd = 'Left' if e.name.startswith('Left') else 'Right'
    if 'Hand' in e.name and e.name not in (sd + 'Hand',) and e.name in MB:
        h = hand_xf(sd, MB[e.name][0][None])[0]; d = np.array(e.tail) - np.array(e.head); e.head = h; e.tail = h + d
for nm in ('LeftEye', 'RightEye'):
    e = eb.get(nm) or eb.new(nm)
    e.head = SIM(MB[nm][0][None])[0]; e.tail = SIM(MB[nm][1][None])[0]; e.roll = mh_roll[nm]; e.parent = eb['Head']; e.use_connect = False
assert 'HeadTop_End' in eb
bpy.ops.object.mode_set(mode='OBJECT')

# ------------------------------------------------------------------ bind
def bind(o):
    for m in list(o.modifiers):
        if m.type == 'ARMATURE': o.modifiers.remove(m)
    o.parent = arm; o.parent_type = 'OBJECT'; o.matrix_parent_inverse.identity()
    md = o.modifiers.new('Armature', 'ARMATURE'); md.object = arm
for o in mh.values(): bind(o)
ey = mh['Eyes']
for g in list(ey.vertex_groups): ey.vertex_groups.remove(g)
gl = ey.vertex_groups.new(name='LeftEye'); gr = ey.vertex_groups.new(name='RightEye')
ex = get_co(ey.data.vertices, len(ey.data.vertices))[:, 0]
gl.add([int(i) for i in np.where(ex > 0)[0]], 1.0, 'REPLACE'); gr.add([int(i) for i in np.where(ex <= 0)[0]], 1.0, 'REPLACE')
for nm in ('Teeth', 'Tongue', 'Lashes'):
    o = mh[nm]
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
    o.vertex_groups.new(name='Head').add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
bpy.data.objects.remove(mharm)

# ------------------------------------------------------------------ trim to what the outfit shows
if 'notrim' not in argv:
    bm = bmesh.new(); bm.from_mesh(me)
    kill = [f_ for f_ in bm.faces if not all(KEEP[v.index] for v in f_.verts)]
    nf = len(bm.faces)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free(); me.update()
    print('TRIM faces', nf, '->', len(me.polygons), 'verts', n, '->', len(me.vertices), 'keys', len(me.shape_keys.key_blocks))

# ------------------------------------------------------------------ clean up, pack, save
for o in list(bpy.data.objects):
    if o.type not in ('MESH', 'ARMATURE'): continue
for _ in range(4): bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
for im in bpy.data.images:
    if im.source == 'FILE' and not im.packed_file:
        p = bpy.path.abspath(im.filepath)
        if not os.path.exists(p) and im.filepath.startswith('//'): p = os.path.normpath(os.path.join(R, 'base', im.filepath[2:]))   # appended from base/mh_b.blend
        if os.path.exists(p):
            im.filepath = p
            try: im.pack()
            except Exception as ex_: print('pack fail', im.name, ex_)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), relative_remap=False)
json.dump(dict(params=P, lock_verts=int(LOCK.sum()), basis_err=float(err)), open(os.path.splitext(OUT)[0] + '_fit.json', 'w'), indent=1)
print('SAVED', OUT, [o.name for o in bpy.data.objects])
