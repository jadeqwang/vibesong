# blender -b r13/build/max_r13c.blend -P tools_d/wrap.py -- TAG [key=val ...]
# r13d: wrap the rigged MakeHuman head (all shape keys kept) onto the generated head G (d/g_h.npz, Hunyuan3D from the approved r2 turnaround).
#  1. depth-align G to the head; 2. landmark RBF pre-warp (r2 front-view landmarks: eye corners/lids, nose tip, mouth corners, chin);
#  3. iterative smoothed closest-point projection onto G's SKIN surface (hair-covered parts follow smoothly); 4. eyeballs fitted to G's eye spheres;
#  5. same displacement added to every shape key; lashes/teeth/tongue follow. Saves build/TAG.blend (+ d/TAG_wrap.npz for texture baking).
import bpy, sys, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
R = '/home/jade/Documents/vibesong/work/charlie_r1'
a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]; Q = dict(iters=14, lam0=6.0, lam1=0.6, maxd=0.03, rbf_sig=0.028, eye_margin=0.004, ear=1.0)
for x in a[1:]:
    if '=' in x: k, v = x.split('='); Q[k] = float(v)
K = 0.000430; UM, VE, ZE = 513.5, 408.0, 1.4788
def px(u, v): return np.array([(u - UM) * K, 0.0, ZE - (v - VE) * K])
def sstep(a_, b_, x): t = np.clip((x - a_) / (b_ - a_), 0, 1); return t * t * (3 - 2 * t)
g = np.load(f'{R}/d/g_h.npz'); GV = g['v'].astype(np.float64); GT = g['tri']; GC = g['col']
# G's lower face is a little longer than the r2 drawing (nose/mouth ~10 px, chin ~7 px low at K m/px): remap G's z below the eyes so its features sit on the r2 front-view landmarks
_v = VE + (ZE - GV[:, 2]) / K; _off = np.zeros_like(_v)   # Max: G's front features already sit within ~2 px of the drawing (mediapipe check), no lower-face remap
GV[:, 2] -= _off * K * sstep(175 * K, 120 * K, np.abs(GV[:, 0])) * sstep(0.03, -0.01, GV[:, 1] - 0.0318)
gskin = (GC[:, 0] > 0.5) & (GC[:, 1] > 0.28) & (GC[:, 0] - GC[:, 2] > 0.10) & (GC[:, 0] - GC[:, 1] > 0.04)
gskin &= (GC[:, 0] - GC[:, 1] > 1.27 * np.maximum(GC[:, 1] - GC[:, 2], 1/255)) & (GV[:, 2] > 1.35)
body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices)
kb = me.shape_keys.key_blocks; basis = kb[0]
P0 = np.zeros(n * 3); basis.data.foreach_get('co', P0); P0 = P0.reshape(-1, 3)
lm = json.load(open(f'{R}/base/source_lm.json')); chin = lm['chin']; ex, ez = lm['eye_x'], lm['eye_z']
# ---- topology helpers
mats = [s.material.name for s in body.material_slots]; pm = np.array([p.material_index for p in me.polygons]); polys = [tuple(p.vertices) for p in me.polygons]
def mverts(name):
    i = mats.index(name); s = set()
    for p, m_ in zip(polys, pm):
        if m_ == i: s.update(p)
    return s
vFace, vBag, vInner, vSkin = mverts('MH_Face'), mverts('MH_EyeBag'), mverts('MH_Inner'), mverts('MH_Skin')
rim = np.array(sorted((vFace | vSkin) & vBag)); lipc = np.array(sorted((vFace | vSkin) & vInner))
lipc = lipc[(np.abs(P0[lipc, 2] - lm['mouth_z']) < 0.008) & (np.abs(P0[lipc, 0]) < lm['mouth_hw'] + 0.004) & (P0[lipc, 1] < -0.08)]      # MH_Inner also lines the nostrils
nb = [[] for _ in range(n)]
for e in me.edges: i, j = e.vertices; nb[i].append(j); nb[j].append(i)
NB = np.full((n, max(len(x) for x in nb)), -1); 
for i, x in enumerate(nb): NB[i, :len(x)] = x
NBm = NB >= 0; NBc = np.maximum(NBm.sum(1), 1)
def nmean(D): return (D[np.maximum(NB, 0)] * NBm[..., None]).sum(1) / NBc[:, None]
head = sstep(chin - 0.075, chin - 0.03, P0[:, 2]) * sstep(0.16, 0.12, np.abs(P0[:, 0]))      # 1 on the head and upper neck, 0 on the body
# ---- 1. depth alignment: G front surface vs head front surface on forehead/cheek/chin-centre rays
bvh = BVHTree.FromPolygons([tuple(v) for v in GV], [tuple(t) for t in GT])
def ray_front(x, z):
    h = bvh.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)))
    return h
smp = [i for i in range(n) if i in vFace and abs(P0[i, 0]) < 0.05 and ez - 0.075 < P0[i, 2] < ez + 0.05 and P0[i, 1] < -0.06 and i not in vBag]
dys = []
for i in smp:
    h = ray_front(P0[i, 0], P0[i, 2])
    if h[0] is not None and gskin[GT[h[2]][0]]: dys.append(h[0].y - P0[i, 1])
dy = float(np.median(dys)); GV[:, 1] -= dy; print('WRAP depth offset', round(dy, 4), 'from', len(dys), 'rays')
bvh = BVHTree.FromPolygons([tuple(v) for v in GV], [tuple(t) for t in GT])
# ---- 2. landmark pre-warp (x,z from the r2 front view; y from G along the view ray)
P = P0.copy()
def side(idx, s): return idx[P0[idx, 0] * s > 0]
L = []      # (vertex index, target xyz or None for y)
L2 = []     # fine stage: whole lid contours
def tgt(u_dx, v, s):
    t = px(UM + s * u_dx, v); h = bvh.ray_cast(Vector((t[0], -0.6, t[2])), Vector((0, 1, 0))); t[1] = h[0].y if h[0] is not None else np.nan; return t
for s in (1, -1):
    r_ = side(rim, s)
    # whole lid contour: every rim vertex goes to the r2 eye outline at the same angle about the opening centre
    CT = np.array([(117,397),(105,387),(81,379),(59,383),(46,394),(42,406),(60,412),(79,415),(101,410),(112,403)], float); cc = np.array([79, 397])   # Max lash-line outline (hand-read at 4x, both eyes averaged)
    ta = np.arctan2(-(CT[:, 1] - cc[1]), CT[:, 0] - cc[0]); o_ = np.argsort(ta); ta = ta[o_]; CTs = CT[o_]
    hc = np.array([np.abs(P0[r_, 0]).mean(), P0[r_, 2].mean()]); ha = np.arctan2(P0[r_, 2] - hc[1], np.abs(P0[r_, 0]) - hc[0])
    tu = np.interp(ha, np.r_[ta[-1] - 2 * np.pi, ta, ta[0] + 2 * np.pi], np.r_[CTs[-1, 0], CTs[:, 0], CTs[0, 0]]); tv = np.interp(ha, np.r_[ta[-1] - 2 * np.pi, ta, ta[0] + 2 * np.pi], np.r_[CTs[-1, 1], CTs[:, 1], CTs[0, 1]])
    L2 += [(i_, tgt(u_, v_, s)) for i_, u_, v_ in zip(r_, tu, tv)]
    L += [(r_[np.argmax(np.abs(P0[r_, 0]))], tgt(117, 397, s)), (r_[np.argmin(np.abs(P0[r_, 0]))], tgt(42, 406, s)), (r_[np.argmax(P0[r_, 2])], tgt(81, 379, s)), (r_[np.argmin(P0[r_, 2])], tgt(79, 415, s))]
    NOSE_K = None      # (mouth corners: no landmark; the lip-line landmarks set the width, the corners settle on G)
mid = np.array([i for i in range(n) if abs(P0[i, 0]) < 0.004 and P0[i, 1] < -0.05 and ez - 0.16 < P0[i, 2] < ez + 0.2 and i in (vFace | vSkin)])
lo = mid[(P0[mid, 2] < ez - 0.01) & (P0[mid, 2] > lm['mouth_z'] + 0.005)]; nose = lo[np.argmin(P0[lo, 1])]; NOSE_K = len(L); L += [(nose, tgt(0, 490, 1))]
# lip line: r13c's lips meet where the mouth-open key starts moving. Upper lip's bottom edge and lower lip's top edge (front verts) go to the r2 lip line.
_c = np.zeros(n * 3); kb['u_mouth-open'].data.foreach_get('co', _c); _od = np.linalg.norm(_c.reshape(-1, 3) - P0, axis=1); xs_ = Q.get('mouth_xs', 0.93)
_gl = body.vertex_groups['lips'].index; _lipv = np.array([v.index for v in me.vertices if any(q.group == _gl and q.weight > 0.5 for q in v.groups) and v.index not in vInner])
_fr = _lipv[(P0[_lipv, 1] < -0.098) & (np.abs(P0[_lipv, 0]) < 0.022)]
for x0_ in (-0.018, -0.012, -0.006, 0.0, 0.006, 0.012, 0.018):
    c_ = _fr[np.abs(P0[_fr, 0] - x0_) < 0.0025]; u_ = c_[_od[c_] < 0.005]; l_ = c_[_od[c_] > 0.012]
    if len(u_) and len(l_):
        iu = u_[np.argmin(P0[u_, 2])]; il = l_[np.argmax(P0[l_, 2])]; vv = 557 - 2.5 * (abs(x0_) / 0.018) ** 2
        for i_, dv in ((iu, -0.4), (il, 0.4)): t_ = tgt(0, vv + dv, 1); t_[0] += P0[i_, 0] * xs_; L += [(i_, t_)]
        if x0_ == 0.0: print('WRAP lip line r13c upper/lower', np.round(P0[iu] * 1000, 1), np.round(P0[il] * 1000, 1))
fy = P0[mid, 1].min(); cm = mid[(P0[mid, 1] < fy + 0.045)]; cb = cm[np.argmin(P0[cm, 2])]; tc = px(UM, 652); L += [(cb, np.array([0.0, np.nan, tc[2]]))]
# ears: MakeHuman 'ears' group mapped box-to-box onto G's ear (skin verts beside the cheek, robust percentiles); used as targets in the projection loop
EARK = []; earT = {}
_gi = {x.name: x.index for x in body.vertex_groups}.get('ears', -1)
earv = np.array([v.index for v in me.vertices if any(q.group == _gi and q.weight > 0.3 for q in v.groups)], dtype=int)
for s_ in (1, -1):
    ge = GV[gskin & (GV[:, 0] * s_ > 0.074) & (GV[:, 2] > 1.40) & (GV[:, 2] < 1.52) & (GV[:, 1] > -0.012) & (GV[:, 1] < 0.05)]; he = earv[P0[earv, 0] * s_ > 0]
    if len(ge) < 50 or len(he) < 10: print('WRAP ear skipped', s_, len(ge), len(he)); continue
    g0, g1 = np.percentile(ge, 1.5, 0), np.percentile(ge, 98.5, 0); h0, h1 = P0[he].min(0), P0[he].max(0)
    if s_ > 0: g0[0] = 0.072
    else: g1[0] = -0.072
    for i_ in he: earT[int(i_)] = g0 + (P0[i_] - h0) / (h1 - h0) * (g1 - g0)
    print('WRAP ear', s_, 'G box', g0.round(3), g1.round(3), 'H box', h0.round(3), h1.round(3), len(he))
LI = np.array([i for i, _ in L]); LT = np.array([t for _, t in L]); LD = LT - P0[LI]
# landmark y: eye-rim and lip targets hit G's eyeball / lips; keep y free for the rim (projection + eyeball fit decide), use it for nose and mouth corners
ymask = np.zeros(len(L), bool); ymask[[NOSE_K] + EARK] = True; LD[~ymask, 1] = 0.0; LD[np.isnan(LD)] = 0.0

sig = Q['rbf_sig']
def kern(A, B): d = np.linalg.norm(A[:, None] - B[None], axis=2); return np.exp(-(d / sig) ** 2)
Wt = np.linalg.solve(kern(P0[LI], P0[LI]) + Q.get("reg", 1e-3) * np.eye(len(LI)), LD); print('WRAP rbf residual mm', round(float(np.abs(kern(P0[LI], P0[LI]) @ Wt - LD).max()) * 1000, 2), 'landmarks', len(LI))
hm = np.where(head > 0)[0]; D = np.zeros_like(P0); D[hm] = kern(P0[hm], P0[LI]) @ Wt; D *= head[:, None]; P = P0 + D
# fine stage (sigma 9 mm): lid contours onto the r2 eye outline, x,z only
LI2 = np.array([i for i, _ in L2]); LD2 = np.array([t for _, t in L2]) - P[LI2]; LD2[:, 1] = 0.0; LD2[np.isnan(LD2)] = 0.0; sig = 0.009
Wt2 = np.linalg.solve(kern(P0[LI2], P0[LI2]) + 3e-3 * np.eye(len(LI2)), LD2); print('WRAP rbf fine residual mm', round(float(np.abs(kern(P0[LI2], P0[LI2]) @ Wt2 - LD2).max()) * 1000, 2), 'max move mm', round(float(np.abs(LD2).max()) * 1000, 1))
D2 = np.zeros_like(P0); D2[hm] = kern(P0[hm], P0[LI2]) @ Wt2; P = P + D2 * head[:, None]
# ---- 3. projection onto G skin
me_n = np.zeros(n * 3)
excl = np.zeros(n, bool); excl[list(vBag | vInner)] = True
ec = np.array([[s * ex, lm.get('eye_y', -0.07), ez] for s in (1, -1)])
rimset = set(rim.tolist())
for i in range(n):
    if i in rimset: excl[i] = True
# a ring of skin around the eye opening follows the smoothed field only
kd = KDTree(len(rim)); [kd.insert(Vector(P[i]), k_) for k_, i in enumerate(rim)]; kd.balance()
near_rim = np.array([kd.find(Vector(P[i]))[2] for i in range(n)]); excl |= near_rim < Q['eye_margin']
# lips: the inner contour and LIPR rings of face verts around it keep their MakeHuman arrangement (G's mouth is one closed surface: projecting onto it everts the lips)
_nb = [[] for _ in range(n)]
for e_ in me.edges: a_, b_ = e_.vertices; _nb[a_].append(b_); _nb[b_].append(a_)
_z = set(lipc.tolist())
for _ in range(int(Q.get('lipr', 2))): _z |= {q for i_ in _z for q in _nb[i_]}
excl[list(_z)] = True; print('WRAP lip zone verts', len(_z))
ear = np.zeros(n, bool); ear[earv] = True
th_ = np.degrees(np.arctan2(np.abs(P0[:, 0]), -(P0[:, 1] + 0.02))); scalp = (P0[:, 2] > np.interp(th_, [0, 25, 45, 62, 74, 82, 95, 180], [1.575, 1.573, 1.562, 1.540, 1.505, 1.47, 1.445, 1.40]) - 0.004) & ~ear     # above/behind the hairline: no targets (G is hair there)
def vnormals(Pc):
    basis.data.foreach_set('co', Pc.ravel()); me.update(); nn = np.zeros(n * 3); me.vertices.foreach_get('normal', nn); return nn.reshape(-1, 3)
me.vertices.foreach_set('co', P.ravel())
for it in range(int(Q['iters'])):
    me.vertices.foreach_set('co', P.ravel()); me.update(); N = np.zeros(n * 3); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
    Tg = np.zeros_like(P); w = np.zeros(n)
    rs_ = dict(scalp=0, far=0, notskin=0, facing=0)
    for i in hm:
        if excl[i]: continue
        p = Vector(P[i]); h = bvh.find_nearest(p, Q['maxd'])
        if scalp[i]: rs_['scalp'] += 1; continue
        if h[0] is None: rs_['far'] += 1; continue
        if not gskin[GT[h[2]]].any(): rs_['notskin'] += 1; continue
        if h[1].dot(Vector(N[i])) < -0.2: rs_['facing'] += 1; continue          # facing the same way
        Tg[i] = np.array(h[0]) - P[i]; w[i] = 1.0
    for i_, t_ in earT.items(): Tg[i_] = t_ - P[i_]; w[i_] = 1.0
    w *= head
    lam = Q['lam0'] * (Q['lam1'] / Q['lam0']) ** (it / max(1, Q['iters'] - 1))
    Dd = Tg * w[:, None]
    for _ in range(40): Dd = (Tg * w[:, None] + lam * nmean(Dd)) / (w[:, None] + lam)
    P = P + Dd * head[:, None] * 0.7
    if it % 3 == 0 or it == int(Q['iters']) - 1: print('WRAP reasons', rs_, 'head verts', len(hm), 'excl', int(excl[hm].sum()))
    if it % 3 == 0 or it == int(Q['iters']) - 1: print('WRAP it', it, 'lam %.2f' % lam, 'targets', int((w > 0).sum()), 'rms mm %.2f' % (1000 * np.sqrt((Tg[w > 0] ** 2).sum(1).mean())))
_pr = []
for i in mid[np.argsort(-P[mid, 2])][::3]:
    h = bvh.ray_cast(Vector((0.0, -0.6, P[i, 2])), Vector((0, 1, 0))); _pr.append((round(float(P[i, 2]), 3), round(float(P[i, 1]) * 1000, 1), round(h[0].y * 1000, 1) if h[0] is not None else None))
print('WRAP midline z, y_head mm, y_G mm', _pr)
_gs = GV[gskin]; _hw = []
for z_ in np.arange(chin - 0.005, ez + 0.03, 0.012):
    mh_ = (np.abs(P[:, 2] - z_) < 0.004) & (head > 0.5) & ~ear & (P[:, 1] < 0.0); mg_ = (np.abs(_gs[:, 2] - z_) < 0.003) & (_gs[:, 1] < 0.0) & (np.abs(_gs[:, 0]) < 0.085)
    mo_ = (np.abs(P0[:, 2] - z_) < 0.004) & (head > 0.5) & ~ear & (P0[:, 1] < 0.0)
    _hw.append((round(float(z_), 3), round(float(np.abs(P0[mo_, 0]).max()) * 1000, 1), round(float(np.abs(P[mh_, 0]).max()) * 1000, 1), round(float(np.abs(_gs[mg_, 0]).max()) * 1000, 1) if mg_.any() else None))
print('WRAP half-width mm (z, r13c, wrapped, G skin)', _hw)
_d = np.array([bvh.find_nearest(Vector(P[i]))[3] for i in hm if not excl[i] and not scalp[i]]); print('WRAP dist to G mm pct 50/90/99/max', np.round(np.percentile(_d, [50, 90, 99, 100]) * 1000, 2))
# ---- 4. eyeballs: fit a sphere to G's eye surface inside each r2 eye opening
eyes = bpy.data.objects['Eyes']; ne = len(eyes.data.vertices); E0 = np.zeros(ne * 3); eyes.data.vertices.foreach_get('co', E0); E0 = E0.reshape(-1, 3); E = E0.copy(); fits = []
for s in (1, -1):
    c2 = px(UM + s * 79, 397); m = (np.abs(GV[:, 0] - c2[0]) < 36 * K) & (np.abs(GV[:, 2] - c2[2]) < 22 * K) & (GV[:, 1] < -0.04)
    pts = GV[m]; A = np.c_[2 * pts, np.ones(len(pts))]; sol = np.linalg.lstsq(A, (pts ** 2).sum(1), rcond=None)[0]; c = sol[:3]; r = float(np.sqrt(sol[3] + (c ** 2).sum()))
    ke = E0[:, 0] * s > 0; c0 = (E0[ke].max(0) + E0[ke].min(0)) / 2; r0 = float((E0[ke, 0].max() - E0[ke, 0].min()) / 2)
    # the sphere fit is unreliable (G's eye is a shallow cap, r2's opening is wider than a 17 mm ball): use a stylised large ball whose front touches G's eye surface at the r2 iris centre
    ci = px(UM + s * 76.25, 395); nr = (np.abs(GV[:, 0] - ci[0]) < 6 * K) & (np.abs(GV[:, 2] - ci[2]) < 6 * K) & (GV[:, 1] < -0.04); r = Q.get('eye_r', 0.022); c = np.array([ci[0], float(np.median(GV[nr, 1])) + r + Q.get('eye_in', 0.0), ci[2]])
    ok = True; fits.append(dict(side=s, centre=np.round(c, 4).tolist(), r=round(r, 4), r0=round(r0, 4), c0=np.round(c0, 4).tolist(), pts=int(m.sum()), ok=bool(ok)))
    if not ok: r = r0; front = pts[:, 1].min(); c = np.array([c2[0], front + r, c2[2]])
    E[ke] = c + (E0[ke] - c0) * (r / r0)
    # lids hug the ball: head verts inside the ball (plus a skin of 0.5 mm) are pushed out radially; rim verts sit on it
    d = P - c; dist = np.linalg.norm(d, axis=1); inside = (dist < r + 0.0006) & (P[:, 0] * s > 0) & (head > 0.5) & (P[:, 1] < c[1] + r * 0.3)
    P[inside] = c + d[inside] / dist[inside][:, None] * (r + 0.0006)
    rs = side(rim, s); d = P[rs] - c; dist = np.linalg.norm(d, axis=1); P[rs] = c + d / dist[:, None] * (r + 0.0006)
print('WRAP eyes', json.dumps(fits))
eyes.data.vertices.foreach_set('co', E.ravel()); eyes.data.update()
# relax the neighbourhood of the rim once so the push-out does not leave a step
# mouth bag: carried by the surrounding skin (inverse-distance blend of the 16 nearest skin verts' displacement), then shrunk a little about its centroid for clearance
bag = np.array(sorted(vInner - set(lipc.tolist()))); bag = bag[(P0[bag, 2] < lm['mouth_z'] + 0.012)]
skv = np.array([i for i in hm if i not in vInner and i not in vBag]); ks = KDTree(len(skv)); [ks.insert(Vector(P0[i]), k_) for k_, i in enumerate(skv)]; ks.balance()
def carried(c0, k=16):
    out_ = np.zeros_like(c0)
    for i_ in range(len(c0)):
        f = ks.find_n(Vector(c0[i_]), k); ws = np.array([1 / (x[2] ** 2 + 1e-6) for x in f]); out_[i_] = (np.array([P[skv[x[1]]] - P0[skv[x[1]]] for x in f]) * ws[:, None]).sum(0) / ws.sum()
    return out_
if len(bag):
    P[bag] = P0[bag] + carried(P0[bag]); kl = KDTree(len(lipc)); [kl.insert(Vector(P[i]), k_) for k_, i in enumerate(lipc)]; kl.balance()
    dl = np.array([kl.find(Vector(P[i]))[2] for i in bag]); cb_ = P[bag].mean(0); wb = sstep(0.004, 0.02, dl) * (1 - Q.get('bag_s', 0.85)); P[bag] += (cb_ - P[bag]) * wb[:, None]
# keep the bag inside the skin at rest and in the open / smile / pursing poses (the jaw is shorter than r13c's): push bag verts to BAGM under the skin
if len(bag) and Q.get('depen', 1):
    _sp = [p_ for p_, m_ in zip(polys, pm) if mats[m_] in ('MH_Face', 'MH_Skin') and all(head[q] > 0.5 for q in p_)]
    dlb = np.array([kl.find(Vector(P[i]))[2] for i in bag]); wd = sstep(0.003, 0.010, dlb); BAGM = Q.get('bag_m', 0.004); nfix = 0
    sb = BVHTree.FromPolygons([tuple(v) for v in P], _sp)
    for _pass in range(2):
        for j_, i in enumerate(bag):          # seen from the front, the bag must lie at least BAGM behind the first skin surface
            if wd[j_] <= 0: continue
            h = sb.ray_cast(Vector((P[i, 0], -1.0, P[i, 2])), Vector((0, 1, 0)), 2.0)
            if h[0] is None: continue
            lim = h[0].y + BAGM
            if P[i, 1] < lim: P[i, 1] += (lim - P[i, 1]) * wd[j_]; nfix += 1
    P[bag, 0] *= 1 - wd * (1 - Q.get('bag_x', 0.65))        # narrower so its side walls stay inside the cheeks when the corners pull back
    print('WRAP bag depenetration moves', nfix)
# ---- 5. apply to every key; followers
DT = P - P0
for k in kb:
    c = np.zeros(n * 3); k.data.foreach_get('co', c); c = c.reshape(-1, 3) + DT; k.data.foreach_set('co', c.ravel())
me.vertices.foreach_set('co', P.ravel()); me.update()
kd = KDTree(n); [kd.insert(Vector(P0[i]), i) for i in range(n) if head[i] > 0]; kd.balance()
def follow(name, rigid=False):
    o = bpy.data.objects.get(name)
    if o is None: return
    m2 = o.data; nn = len(m2.vertices); c0 = np.zeros(nn * 3); m2.vertices.foreach_get('co', c0); c0 = c0.reshape(-1, 3)
    dd = np.zeros_like(c0)
    for i in range(nn):
        f = kd.find_n(Vector(c0[i]), 4); ws = np.array([1 / (x[2] + 1e-4) for x in f]); dd[i] = (np.array([DT[x[1]] for x in f]) * ws[:, None]).sum(0) / ws.sum()
    if rigid: dd[:] = dd.mean(0)
    if m2.shape_keys:
        for k in m2.shape_keys.key_blocks:
            c = np.zeros(nn * 3); k.data.foreach_get('co', c); k.data.foreach_set('co', (c.reshape(-1, 3) + dd).ravel())
    m2.vertices.foreach_set('co', (c0 + dd).ravel()); m2.update()
follow('LashLine'); follow('Lashes')
for nm_ in ('Teeth', 'Tongue'):
    o_ = bpy.data.objects.get(nm_)
    if o_ is None: continue
    m2 = o_.data; nn = len(m2.vertices); c0 = np.zeros(nn * 3); m2.vertices.foreach_get('co', c0); c0 = c0.reshape(-1, 3); _gi2 = body.vertex_groups['lips'].index; _lv = np.array([v.index for v in me.vertices if any(q.group == _gi2 and q.weight > 0.5 for q in v.groups) and v.index not in vInner])
    d_up = DT[_lv[_od[_lv] < 0.005]].mean(0); d_lo = DT[_lv[_od[_lv] > 0.012]].mean(0); d_lo[1] = d_up[1] = DT[lipc].mean(0)[1]
    zt_ = np.median(c0[:, 2]); dd = np.where((c0[:, 2] > zt_)[:, None] & (nm_ == 'Teeth'), d_up[None], d_lo[None]); print('WRAP follow', nm_, 'up', np.round(d_up * 1000, 1), 'lo', np.round(d_lo * 1000, 1))
    for d_ in [m2.vertices] + ([k.data for k in m2.shape_keys.key_blocks] if m2.shape_keys else []):
        c = np.zeros(nn * 3); d_.foreach_get('co', c); d_.foreach_set('co', (c.reshape(-1, 3) + dd).ravel())
    m2.update()
for nm_ in ('Teeth', 'Tongue'):         # teeth and tongue sit a little deeper and narrower behind the smaller, fuller lips
    o_ = bpy.data.objects.get(nm_)
    if o_ is None: continue
    m2 = o_.data; nn = len(m2.vertices); cs_ = [m2.vertices] + ([k.data for k in m2.shape_keys.key_blocks] if m2.shape_keys else [])
    for d_ in cs_:
        c = np.zeros(nn * 3); d_.foreach_get('co', c); c = c.reshape(-1, 3); c[:, 0] *= Q.get('teeth_x', 0.94); c[:, 1] += Q.get('teeth_back', 0.004) + (Q.get('tongue_back', 0.012) if nm_ == 'Tongue' else 0.0); c[:, 2] -= (Q.get('tongue_down', -0.004) if nm_ == 'Tongue' else 0.0); d_.foreach_set('co', c.ravel())
    m2.update()
# real smooth normals for the film look (drop the sphere-blended toon normals)
if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
for p_ in me.polygons: p_.use_smooth = True
print('WRAP custom normals left:', 'custom_normal' in me.attributes)
np.savez_compressed(f'{R}/d/{TAG}_wrap.npz', P=P, P0=P0, dy=dy, head=head, GV=GV.astype(np.float32), eyes=json.dumps(fits))
bpy.ops.wm.save_as_mainfile(filepath=f'{R}/build/{TAG}.blend')
if 'noexport' not in a:
    if 'nohair' in a:
        for o in list(bpy.data.objects):
            if o.name.startswith('JadeHair'): bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type in ('MESH', 'ARMATURE'): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{R}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('WRAPPED', TAG)
