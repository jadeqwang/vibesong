# Replace a character's fused "mitten" hands with real hands (separate fingers) from the MakeHuman CC0 base mesh.
#   blender -b -P hand_graft.py -- <in.blend> <out.blend> <out.glb> [cfg.json]
# in.blend: the rig blend that exports the character (objects 'Armature' + 'body', Mixamo bone names, z-up). The source hand comes
# from _work/mh_hand/mh_body.blend (tools/mh_hand_src.py: MakeHuman system assets, CC0, via MPFB2; no network).
# Per side: (1) a similarity transform maps the MakeHuman hand landmarks (wrist, finger bases, thumb base) onto the character's
# Hand / finger bone joints; (2) each MakeHuman finger segment is turned (minimal arc) and moved so its joints land on the
# character's finger joints (linear-blend skinning with the MakeHuman weights, done here in numpy); (3) the character's own hand
# distal of the cuff (s > cut_s along the forearm axis from the wrist joint) is deleted, with its fill-cut 'patch' fans and any
# small loose shards near the hand; (4) the new hand (with a short wrist stump that tucks into the cuff, capped) is joined into the
# body mesh, weights renamed (hand_l -> LeftHand, index_01_l -> LeftHandIndex1, lowerarm_l -> LeftForeArm ...). Material 'hand_skin'
# (flat colour = median of the old hand's skin texels) + 'hand_nails'. The skeleton is NOT touched (same joints + inverse binds).
import bpy, bmesh, sys, os, json
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; SRC, OUTB, OUTG = A[0], A[1], A[2]
CFG = json.load(open(A[3])) if len(A) > 3 else {}
HERE = os.path.dirname(os.path.abspath(__file__)); MH = os.path.join(os.path.dirname(HERE), '_work/mh_hand/mh_body.blend')
cut_s = CFG.get('cut_s', -0.004)          # character hand deleted beyond this (m along forearm axis from the wrist joint)
stump = CFG.get('stump_m', 0.028)         # new hand keeps this much forearm proximal of its wrist (hidden in the cuff)
rad_max = CFG.get('rad_max', 0.075)
shard_max = CFG.get('shard_faces', 300)   # loose components below this many verts near a hand are deleted
log = {'src': SRC}
bpy.ops.wm.open_mainfile(filepath=SRC)
arm = bpy.data.objects['Armature']; body = bpy.data.objects['body']
assert arm.matrix_world.is_identity if hasattr(arm.matrix_world, 'is_identity') else True
with bpy.data.libraries.load(MH) as (src, dst): dst.objects = ['mh_body', 'mh_rig']
mhb, mhr = dst.objects
MW = mhb.matrix_world.copy()
mme = mhb.data; mvg = {g.index: g.name for g in mhb.vertex_groups}
MP = np.array([(MW @ v.co)[:] for v in mme.vertices])
mW = {}
for v in mme.vertices:
    for g in v.groups:
        if g.weight > 0: mW.setdefault(mvg[g.group], {})[v.index] = g.weight
def mgroup(n):
    w = np.zeros(len(MP))
    for i, x in mW.get(n, {}).items(): w[i] = x
    return w
mbody = mgroup('body') > 0.5; nails = mgroup('fingernails') > 0.5
RW = mhr.matrix_world
def mb(n): b = mhr.data.bones[n]; return np.array((RW @ b.head_local)[:]), np.array((RW @ b.tail_local)[:])
jb = arm.data.bones
def jbone(n): b = jb[n]; return np.array(b.head_local[:]), np.array(b.tail_local[:])
FING = [('Thumb', 'thumb'), ('Index', 'index'), ('Middle', 'middle'), ('Ring', 'ring'), ('Pinky', 'pinky')]

def umeyama(X, Y):   # similarity Y ~ s R X + t
    mx, my = X.mean(0), Y.mean(0); Xc, Yc = X - mx, Y - my
    U, S, Vt = np.linalg.svd(Yc.T @ Xc / len(X)); D = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0: D[2, 2] = -1
    R = U @ D @ Vt; s = np.trace(np.diag(S) @ D) / Xc.var(0).sum(); return s, R, my - s * R @ mx

def rot_between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = a.dot(b)
    if np.linalg.norm(v) < 1e-9: return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)

# character body data
me = body.data; vg = {g.index: g.name for g in body.vertex_groups}
P = np.array([v.co[:] for v in me.vertices])
bw = {}
for v in me.vertices:
    for g in v.groups:
        if g.weight > 0: bw.setdefault(vg[g.group], {})[v.index] = g.weight
def cgroup(n):
    w = np.zeros(len(P))
    for i, x in bw.get(n, {}).items(): w[i] = x
    return w
img = [n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE'][0]
IW, IH = img.size; PX = np.array(img.pixels[:]).reshape(IH, IW, 4)
uvl = me.uv_layers.active.data; vuv = np.zeros((len(P), 2))
for l in me.loops: vuv[l.vertex_index] = uvl[l.index].uv
COL = PX[np.clip((vuv[:, 1] * IH).astype(int), 0, IH - 1), np.clip((vuv[:, 0] * IW).astype(int), 0, IW - 1), :3]
# fill-cut 'patch' faces carry no texture UVs: give their verts a neutral grey (never 'pants navy' / 'skin')
ipatch = me.materials.find('patch'); tex_v = np.zeros(len(P), bool)
for p_ in me.polygons:
    if p_.material_index != ipatch: tex_v[list(p_.vertices)] = True
COL[~tex_v] = 0.5; log['patch_only_verts'] = int((~tex_v).sum())

SCALE = {}
if CFG.get('common_scale', True):    # one hand size for both sides (mean of the two fits)
    ss = []
    for side, sx in (('Left', 'l'), ('Right', 'r')):
        Xm = [mb('hand_' + sx)[0]] + [mb(f'{f}_01_{sx}')[0] for F, f in FING] + [mb(f'thumb_02_{sx}')[0]]
        Yj = [jbone(side + 'Hand')[0]] + [jbone(f'{side}Hand{F}1')[0] for F, f in FING] + [jbone(f'{side}HandThumb2')[0]]
        ss.append(umeyama(np.array(Xm), np.array(Yj))[0])
    SCALE['common'] = float(np.mean(ss)) * CFG.get('scale_mul', 1.0); log['scale_fits'] = [round(float(x), 4) for x in ss]
PANTS_FIX = []; PLANES = []
new_parts = []; delete = np.zeros(len(P), bool); skin_cols = []; nail_cols = []
ADJ = [[] for _ in range(len(P))]
for e in me.edges: ADJ[e.vertices[0]].append(e.vertices[1]); ADJ[e.vertices[1]].append(e.vertices[0])
for side, sx in (('Left', 'l'), ('Right', 'r')):
    # ---- landmarks
    Wj = jbone(side + 'Hand')[0]; Ej = jbone(side + 'ForeArm')[0]
    Xm = [mb('hand_' + sx)[0]]; Yj = [Wj]
    for F, f in FING:
        Xm.append(mb(f'{f}_01_{sx}')[0]); Yj.append(jbone(f'{side}Hand{F}1')[0])
    Xm.append(mb(f'thumb_02_{sx}')[0]); Yj.append(jbone(f'{side}HandThumb2')[0])
    s, R, t = umeyama(np.array(Xm), np.array(Yj))
    if CFG.get('scale') or SCALE.get('common'):   # same hand size both sides (refit R, t at the given scale)
        s = float(CFG.get('scale') or SCALE['common']); Xa, Ya = np.array(Xm), np.array(Yj); t = Ya.mean(0) - s * R @ Xa.mean(0)
    S = lambda X: (s * (R @ np.asarray(X).T)).T + t
    log[side] = {'scale': round(float(s), 4), 'fit_rms_mm': round(float(np.sqrt(((S(np.array(Xm)) - np.array(Yj)) ** 2).sum(1).mean()) * 1000), 2)}
    # ---- per-bone transforms (after S): hand + forearm = S; finger segments re-aimed onto the character's joints
    T = {}   # mh bone name -> (3x3, 3) acting on S-mapped points
    T['hand_' + sx] = (np.eye(3), np.zeros(3)); T['lowerarm_' + sx] = (np.eye(3), np.zeros(3))
    for F, f in FING:
        Rp = np.eye(3); tp = np.zeros(3)    # accumulated transform of the parent segment
        for j in (1, 2, 3):
            mh0, mh1 = mb(f'{f}_0{j}_{sx}'); mh0, mh1 = S(mh0), S(mh1)
            c0, c1 = jbone(f'{side}Hand{F}{j}')
            h = Rp @ mh0 + tp; tl = Rp @ mh1 + tp          # where the parent's motion has carried this segment
            Rr = rot_between(tl - h, c1 - c0)
            Rn = Rr @ Rp; tn = c0 - Rr @ h + Rr @ tp        # x -> Rr (Rp x + tp - h) + c0
            T[f'{f}_0{j}_{sx}'] = (Rn, tn); Rp, tp = Rn, tn
    names = list(T.keys())
    Wt = np.stack([mgroup(n) for n in names], 1)
    # keep: body verts of this hand + wrist stump
    hand_w = Wt[:, [i for i, n in enumerate(names) if not n.startswith('lowerarm')]].sum(1)
    Ps = S(MP); ax = (Wj - Ej) / np.linalg.norm(Wj - Ej); sv = (Ps - Wj) @ ax
    rad = np.linalg.norm((Ps - Wj) - np.outer(sv, ax), axis=1)
    keep = mbody & (Wt.sum(1) > 0.5) & (sv > -stump) & (rad < rad_max) & ((hand_w > 0.0) | (sv > -stump))
    Wk = Wt[keep]; Wk = Wk / np.maximum(Wk.sum(1, keepdims=True), 1e-9)
    Pk = Ps[keep]; out = np.zeros_like(Pk)
    for i, n in enumerate(names):
        Rn, tn = T[n]; out += Wk[:, i:i + 1] * ((Rn @ Pk.T).T + tn)
    idx = np.where(keep)[0]; remap = -np.ones(len(MP), int); remap[idx] = np.arange(len(idx))
    faces = []; fnail = []
    for p in mme.polygons:
        vs = remap[list(p.vertices)]
        if (vs >= 0).all(): faces.append(vs.tolist()); fnail.append(bool(nails[list(p.vertices)].all()))
    jn = {'hand_' + sx: side + 'Hand', 'lowerarm_' + sx: side + 'ForeArm'}
    for F, f in FING:
        for j in (1, 2, 3): jn[f'{f}_0{j}_{sx}'] = f'{side}Hand{F}{j}'
    new_parts.append((side, out, faces, fnail, Wk, [jn[n] for n in names]))
    # ---- character's own hand beyond the cuff
    sc = (P - Wj) @ ax; rc = np.linalg.norm((P - Wj) - np.outer(sc, ax), axis=1)
    armw = sum(cgroup(n) for n in bw if n.startswith(side + 'Hand') or n == side + 'ForeArm')
    # region-grow the old hand's SKIN from sure hand verts, stopping at sleeve-coloured texels (the cuff stays whole); plus any old
    # finger remnants fused into the pocket (inside a capsule round the old finger bones, not pants-navy), whatever their weights
    r_, g_, b_ = COL[:, 0], COL[:, 1], COL[:, 2]; lum = (r_ + g_ + b_) / 3
    sleeve = (r_ - b_ < CFG.get('sleeve_rb', 0.075)) & (lum > 0.42)
    navy = (b_ - r_ > CFG.get('navy_br', 0.06)) & (lum < 0.35)
    segs = [jbone(side + 'Hand')] + [jbone(f'{side}Hand{F}{j}') for F, _ in FING for j in (1, 2, 3)]
    def capd(X, a0, a1):
        d = a1 - a0; u = np.clip(((X - a0) @ d) / d.dot(d), 0, 1); return np.linalg.norm(X - (a0 + np.outer(u, d)), axis=1)
    cap = np.min([capd(P, a0, a1) for a0, a1 in segs], 0)
    # the cuff HEM = densest ring of arm verts across the forearm axis near the wrist; everything distal of it (wrist skin, hand,
    # fill-cut fans, fused shards) goes, except pants fabric fused to the old hand, which is re-weighted to the leg below
    # the cuff HEM: where the arm's texels turn to skin along the forearm axis (first 5 mm slice from the wrist joint - 1 cm with
    # > 30 % skin texels); everything distal of it (wrist skin, hand, fill-cut fans, fused shards) goes. Pants fabric fused to the
    # old hand: verts touching non-pants texels are deleted (the bridge), the rest re-weighted to the nearest leg-only vertex.
    # the cuff band is a smooth low-poly tube; the wrist skin beyond its hem is dense -> hem = first 2.5 mm slice past the wrist
    # joint - 1 cm holding >= hem_n arm verts; the cut goes hem_back (3 mm) back into the band so it crosses band faces only
    near = (rc < rad_max) & (armw > 0.3)
    s_cut = None
    for lo in np.arange(-0.01, 0.035, 0.0025):
        if (near & (sc >= lo) & (sc < lo + 0.0025)).sum() >= CFG.get('hem_n', 30): s_cut = float(lo); break
    s_cut = (s_cut if s_cut is not None else 0.0) - CFG.get('hem_back', 0.003) + CFG.get('hem_off', 0.0)
    log[side]['s_cut_cm'] = round(s_cut * 100, 2)
    PLANES.append((Wj + ax * s_cut, ax, (rc < rad_max) & (armw > 0.3) & ~navy & (sc > s_cut - 0.1) & (sc < s_cut + 0.1)))
    dmask = (sc > s_cut) & (rc < rad_max) & (armw > 0.3) & ~navy
    hw_ = sum(cgroup(n) for n in bw if n.startswith(side + 'Hand'))
    nv = navy & (armw > 0.02) & (sc > s_cut - 0.02) & (rc < rad_max)
    bridge = np.array([nv[i] and any(not navy[j] for j in ADJ[i]) for i in range(len(P))])
    dmask |= bridge; pf = nv & ~bridge
    PANTS_FIX.append((side, np.where(pf)[0])); log[side].update({'pants_reweighted': int(pf.sum()), 'bridge_deleted': int(bridge.sum())})
    rem = (cap < CFG.get('remnant_r', 0.012)) & ~navy & ~sleeve & (sc > 0.0)
    log[side]['remnant_verts'] = int((rem & ~dmask).sum()); dmask |= rem
    delete |= dmask
    tips = np.array([jbone(f'{side}Hand{F}3')[1] for F, _ in FING])
    nail_cols.append(COL[(np.min(np.linalg.norm(P[:, None] - tips[None], axis=2), 1) < 0.008) & (hw_ > 0.5)])
    hw = sum(cgroup(n) for n in bw if n.startswith(side + 'Hand'))
    skin_cols.append(COL[(hw > 0.8) & (sc > 0.02)])
    log[side].update({'new_verts': int(len(out)), 'new_faces': len(faces), 'deleted_verts': int(dmask.sum())})

# ---- reweight boxes (cfg "reweight_boxes": [{"bones": [...], "to": "Head", "box": [x0, x1, y0, y1, z0, z1], "abs_x": true}]):
# e.g. the face-side hair-lock springs reached the outer eye corners / brows (dark texels matched the lock mask) -> the eyes drifted
# and the lids poked when the locks swung. Their weight moves to `to` inside the box.
for rb in CFG.get('reweight_boxes', []):
    x0, x1, y0, y1, z0, z1 = rb['box']; X = np.abs(P[:, 0]) if rb.get('abs_x') else P[:, 0]
    inb = (X >= x0) & (X <= x1) & (P[:, 1] >= y0) & (P[:, 1] <= y1) & (P[:, 2] >= z0) & (P[:, 2] <= z1)
    gto = body.vertex_groups.get(rb['to']); n = 0
    for bn in rb['bones']:
        g = body.vertex_groups.get(bn)
        if g is None: continue
        for i in np.where(inb)[0]:
            vi = me.vertices[int(i)]
            if not any(x.group == g.index for x in vi.groups): continue
            w = g.weight(int(i))
            g.remove([int(i)]); gto.add([int(i)], w, 'ADD'); n += 1
    log.setdefault('reweighted_box_verts', []).append(n)
# ---- pants reweight (before deleting: indices are still the original ones)
from mathutils.kdtree import KDTree
allarm = np.zeros(len(P))
for n in bw:
    if n.startswith(('LeftHand', 'RightHand', 'LeftForeArm', 'RightForeArm', 'LeftArm', 'RightArm')): allarm += cgroup(n)
src = np.where((allarm < 1e-4) & ~delete)[0]; kd = KDTree(len(src))
for k, i in enumerate(src): kd.insert(P[i], k)
kd.balance()
for side, ids in PANTS_FIX:
    for i in ids:
        if delete[i]: continue
        _, k, _ = kd.find(P[i]); j = int(src[k]); v = me.vertices[int(i)]
        for g in list(v.groups): body.vertex_groups[g.group].remove([int(i)])
        for g in me.vertices[j].groups: body.vertex_groups[g.group].add([int(i)], g.weight, 'REPLACE')
# ---- delete old hands, then small loose shards near the hands
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
oid = bm.verts.layers.int.new('oid')
for v in bm.verts: v[oid] = v.index
# a clean straight hem: bisect the cuff faces on the cut plane (weights + UVs interpolated) and clear the hand side
for co, no, reg in PLANES:
    bm.faces.ensure_lookup_table()
    fs = [f for f in bm.faces if all(v[oid] >= 0 and reg[v[oid]] for v in f.verts)]
    es = list({e for f in fs for e in f.edges}); vs = list({v for f in fs for v in f.verts})
    r = bmesh.ops.bisect_plane(bm, geom=fs + es + vs, plane_co=Vector(co), plane_no=Vector(no), clear_outer=True)
    for g in r['geom_cut']:
        if isinstance(g, bmesh.types.BMVert): g[oid] = -1     # new cut verts (custom data was interpolated from an end vertex)
    log.setdefault('bisect_cut_verts', []).append(sum(isinstance(g, bmesh.types.BMVert) for g in r['geom_cut']))
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[oid] >= 0 and delete[v[oid]] and v.is_valid], context='VERTS')
# faces bridging an arm-dominant and a leg-dominant vertex can never be right (fused contact leftovers): delete
dl = bm.verts.layers.deform.active
ARMB = {i for i, n in vg.items() if n.startswith(('LeftHand', 'RightHand', 'LeftForeArm', 'RightForeArm', 'LeftArm', 'RightArm'))}
LEGB = {i for i, n in vg.items() if n.startswith(('LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg'))}
def domset(v):
    d = v[dl]; a = sum(w for g, w in d.items() if g in ARMB); l = sum(w for g, w in d.items() if g in LEGB); return a, l
bf = [f for f in bm.faces if any(domset(v)[0] > 0.5 for v in f.verts) and any(domset(v)[1] > 0.5 for v in f.verts)]
log['arm_leg_bridge_faces'] = len(bf); bmesh.ops.delete(bm, geom=bf, context='FACES_ONLY')
# fill-cut 'patch' fans: flip their inner edges to the better-shaped triangles (no new verts: weights / UVs unchanged)
ip = me.materials.find('patch')
if ip >= 0 and CFG.get('beautify_patches', True):
    pf_ = [f for f in bm.faces if f.material_index == ip and len(f.verts) == 3]
    pe_ = [e for e in {e for f in pf_ for e in f.edges} if len(e.link_faces) == 2 and all(lf.material_index == ip for lf in e.link_faces)]
    r_ = bmesh.ops.beautify_fill(bm, faces=pf_, edges=pe_); log['patch_edges_beautified'] = len(r_['geom'])
bm.verts.ensure_lookup_table(); bm.verts.index_update()
hands = [jbone(s_ + 'Hand')[0] for s_ in ('Left', 'Right')]
seen = set(); shards = []
for v in bm.verts:
    if v.index in seen: continue
    comp = [v]; seen.add(v.index); st = [v]
    while st:
        u = st.pop()
        for e in u.link_edges:
            w = e.other_vert(u)
            if w.index not in seen: seen.add(w.index); comp.append(w); st.append(w)
    if len(comp) < shard_max:
        c = np.mean([x.co[:] for x in comp], 0)
        if min(np.linalg.norm(c - h) for h in hands) < 0.14: shards.append(comp)
bmesh.ops.delete(bm, geom=[v for c in shards for v in c], context='VERTS')
bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
log['shards_deleted'] = len(shards)
bm.to_mesh(me); bm.free(); me.update()
# the sleeve left on the forearm follows the FOREARM, not the hand (cuff verts weighted to the old hand stretched into sheets when the
# wrist flexed): every remaining (old) vertex's Hand/finger weight moves to its ForeArm
nmoved = 0
for side in ('Left', 'Right'):
    gF = body.vertex_groups.get(side + 'ForeArm')
    hg = [g for g in body.vertex_groups if g.name.startswith(side + 'Hand')]
    hidx = {g.index for g in hg}
    for v in me.vertices:
        w = sum(g.weight for g in v.groups if g.group in hidx)
        if w <= 0: continue
        for g in hg:
            try: g.remove([v.index])
            except RuntimeError: pass
        gF.add([v.index], w, 'ADD'); nmoved += 1
log['sleeve_verts_hand_to_forearm'] = nmoved

# ---- materials
sk = np.median(np.concatenate(skin_cols), 0); sk = np.where(sk <= 0.04045, sk / 12.92, ((sk + 0.055) / 1.055) ** 2.4)   # texels are sRGB; log['skin_rgb_linear'] = [round(float(x), 4) for x in sk]
def mat(name, rgb, rough):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    return m
m_skin = mat('hand_skin', [float(x) for x in sk], 0.62)
nc = np.median(np.concatenate(nail_cols), 0) if sum(len(x) for x in nail_cols) else np.array([0.2, 0.2, 0.22])
nc = np.where(nc <= 0.04045, nc / 12.92, ((nc + 0.055) / 1.055) ** 2.4); log['nail_rgb_linear'] = [round(float(x), 4) for x in nc]
m_nail = mat('hand_nails', [float(x) for x in nc], 0.3)
for m in (m_skin, m_nail):
    if me.materials.find(m.name) < 0: me.materials.append(m)
iskin, inail = me.materials.find('hand_skin'), me.materials.find('hand_nails')

# ---- build + cap + join the new hands
for side, Pn, faces, fnail, Wk, bnames in new_parts:
    nm = bpy.data.meshes.new('hand_' + side); nm.from_pydata([tuple(p) for p in Pn], [], faces); nm.update()
    o = bpy.data.objects.new('hand_' + side, nm); bpy.context.scene.collection.objects.link(o)
    for i, b in enumerate(bnames):
        g = o.vertex_groups.get(b) or o.vertex_groups.new(name=b)
        nz = np.where(Wk[:, i] > 1e-4)[0]
        for k in nz: g.add([int(k)], float(Wk[k, i]), 'ADD')
    bm = bmesh.new(); bm.from_mesh(nm)
    bnd = [e for e in bm.edges if e.is_boundary]
    if bnd:
        r = bmesh.ops.holes_fill(bm, edges=bnd, sides=0); log[side]['capped_faces'] = len(r['faces'])
    bm.to_mesh(nm); bm.free()
    for p, isn in zip(nm.polygons, fnail + [False] * (len(nm.polygons) - len(fnail))): p.material_index = 0
    nm.materials.append(m_skin); nm.materials.append(m_nail)
    for p, isn in zip(nm.polygons, fnail): p.material_index = 1 if isn else 0
    for p in nm.polygons: p.use_smooth = True
    nm.uv_layers.new(name=me.uv_layers.active.name)
    o.matrix_world = body.matrix_world
    for x in bpy.context.scene.objects: x.select_set(False)
    o.select_set(True); body.select_set(True); bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
# fix material indices after join (join maps slots by material)
bpy.data.objects.remove(mhb, do_unlink=True); bpy.data.objects.remove(mhr, do_unlink=True)
# ---- smooth boxes (cfg "smooth_boxes": [{"box": [x0,x1,y0,y1,z0,z1], "abs_x": true, "iters": 12, "feather": 0.004}]): Taubin
# smoothing of the REST geometry inside a box (texture untouched), e.g. the scan's jagged eyelash / eyelid shards that glint and
# flicker over the painted eyes. Feathered to zero at the box edge so the surface stays continuous.
for sb in CFG.get('smooth_boxes', []):
    Q = np.array([v.co[:] for v in me.vertices]); n = len(Q)
    x0, x1, y0, y1, z0, z1 = sb['box']; X = np.abs(Q[:, 0]) if sb.get('abs_x') else Q[:, 0]; f = sb.get('feather', 0.004)
    wgt = np.clip(np.minimum.reduce([X - x0, x1 - X, Q[:, 1] - y0, y1 - Q[:, 1], Q[:, 2] - z0, z1 - Q[:, 2]]) / f, 0, 1)
    Ed = np.array([e.vertices[:] for e in me.edges]); cnt = np.zeros(n); np.add.at(cnt, Ed[:, 0], 1); np.add.at(cnt, Ed[:, 1], 1); cnt = np.maximum(cnt, 1)
    for it in range(int(sb.get('iters', 12))):
        for lam in (0.5, -0.53):
            Sm = np.zeros((n, 3)); np.add.at(Sm, Ed[:, 0], Q[Ed[:, 1]]); np.add.at(Sm, Ed[:, 1], Q[Ed[:, 0]])
            Q = Q + (lam * wgt)[:, None] * (Sm / cnt[:, None] - Q)
    me.vertices.foreach_set('co', Q.ravel()); me.update()
    log.setdefault('smoothed_box_verts', []).append(int((wgt > 0).sum()))
# ---- texture padding (cfg "pad_texture_px"): the scan atlas has no padding round its islands -> seam bleeding under mipmaps
if CFG.get('pad_texture_px'):
    import subprocess, tempfile
    tmpd = os.path.join(os.path.dirname(OUTB), '_texpad'); os.makedirs(tmpd, exist_ok=True)
    timg = [n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE'][0]
    uvd = me.uv_layers.active.data; tris = []
    i0 = me.materials.find(me.materials[0].name)
    for p_ in me.polygons:
        if p_.material_index != 0: continue
        L = [uvd[li].uv[:] for li in p_.loop_indices]
        for k in range(1, len(L) - 1): tris.append([L[0], L[k], L[k + 1]])
    np.save(f'{tmpd}/uv.npy', np.array(tris, np.float32))
    fin = f'{tmpd}/in.png'; fout = f'{tmpd}/out.png'
    timg.save_render(fin) if timg.source != 'FILE' or not timg.filepath else None
    if not os.path.exists(fin) or os.path.getmtime(fin) < 1: pass
    timg.filepath_raw = fin; timg.file_format = 'PNG'; timg.save()
    r = subprocess.run([CFG.get('python', '/home/jade/Documents/vibesong/.venv/bin/python'), os.path.join(HERE, 'tex_pad.py'), fin, f'{tmpd}/uv.npy', fout,
                        str(CFG['pad_texture_px'])], capture_output=True, text=True)
    log['texpad'] = r.stdout.strip()[-200:] + r.stderr.strip()[-300:]
    nimg = bpy.data.images.load(fout); timg.pixels = nimg.pixels[:]; timg.pack(); bpy.data.images.remove(nimg)
log['body_verts'] = len(me.vertices)
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
keep = [o for o in bpy.context.scene.objects if o.type in ('ARMATURE',) or (o.type == 'MESH' and o.parent == arm)]
for o in bpy.context.scene.objects: o.select_set(o in keep)
log['export_objects'] = [o.name for o in keep]
bpy.ops.export_scene.gltf(filepath=OUTG, export_format='GLB', use_selection=True, export_animations=False, export_skins=True,
                          export_yup=True, export_apply=False, export_image_format='AUTO', export_jpeg_quality=92,
                          export_extras=bool(CFG.get('export_extras', False)))
json.dump(log, open(OUTB[:-6] + '_handgraft_log.json', 'w'), indent=1)
print('HANDGRAFT', json.dumps(log))
