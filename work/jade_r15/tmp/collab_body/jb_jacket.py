# cropped white jacket from MakeHuman "toigo_fisherman_sweater" (CC0, MRT) fitted by MPFB: slab-fit to the drawn jacket silhouette
# (front widths; profile FRONT edge only - the hair hides the drawn back), cropped hem, open zip front, stand collar, pushed outside body/top.
# usage: jb_jacket.py RIG.npz RIGBODY.json BODY.npz OUT.npz [k=v]
import sys, os, json, numpy as np, trimesh
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import cam, seg, silfit as sf, garm
RIG, RB, BODY, OUT = sys.argv[1:5]
P = dict(depth=0.005, idx=4, hem=0.983, cuff=0.795, row0=200, row1=505, open0=212, open1=265, col_h=0.032, col_in=0.010, clear=0.012, back_add=0.012,
         under='')
for kv in sys.argv[5:]:
    k, v = kv.split('='); P[k] = v if k == 'under' else float(v)
R = np.load(RIG); rb = json.load(open(RB)); V, F, UV, W = garm.placed(R, int(P['idx']), rb)
UV = UV if UV.ndim == 3 else UV[F]; names = [str(n) for n in R['names']]
V, F, UV, W = garm.subdivide(V, F, UV, W); V = garm.laplace(V, F, 4, 0.5, mu=-0.53)
arm = np.zeros(len(V))
for i, n in enumerate(names):
    if any(t in n for t in ('Arm', 'Hand')): arm += W[:, i]
sleeve = arm > 0.5
B = np.load(BODY)
# --- slab fit (before cropping, so slabs see the whole garment)
M = seg.seg()['jacket']; rows = np.arange(int(P['row0']), int(P['row1']))
zf = np.array([cam.y_of_row(r, 'front') for r in rows]); zp = np.array([cam.y_of_row(r, 'profile') for r in rows])
x_lo, x_hi = sf.row_edges(M, 'front', rows, (20, 370)); y_lo, _ = sf.row_edges(M, 'profile', rows, (790, 1100))
x_lo, x_hi, y_lo = (sf.clean(a, 15, 3) for a in (x_lo, x_hi, y_lo)); o = np.argsort(zf); oz = np.argsort(zp)
V2 = V.copy()   # torso x: library (MPFB-fitted) width + clearance; the drawn front extents include the sleeves, so no x slab fit
# --- sleeves: radial model around the arm polyline (shoulder -> elbow -> wrist joints): roomy blouson sleeve (drawn 9-12 cm wide from
# the elbow to the forearm), gathered into a snug ribbed cuff at the wrist (drawn 6.5 cm), blending into the library cap at the shoulder
RBJ = json.load(open(RB))['joints']
def polyline(side):
    m = np.array([side, 1, 1]); return [np.array(RBJ[n]) * m for n in ('LeftArm', 'LeftForeArm', 'LeftHand')]
SL = dict(r_up=P.get('r_up', 0.046), r_mid=P.get('r_mid', 0.056), r_cuff=P.get('r_cuff', 0.031), cuff_len=0.045, s_end_back=0.012)
sinfo = np.zeros((len(V2), 2))      # (s along arm, total length) for sleeve verts
for side in (1, -1):
    A, E, H = polyline(side); L1 = np.linalg.norm(E - A); L2 = np.linalg.norm(H - E); Lt = L1 + L2
    sel = sleeve & (np.sign(V2[:, 0]) == side); X = V2[sel]
    best = None
    for (p0, p1, s0, ln) in ((A, E, 0.0, L1), (E, H, L1, L2)):
        d = (p1 - p0) / ln; t = np.clip((X - p0) @ d, 0, ln); cp = p0 + t[:, None] * d; dist = np.linalg.norm(X - cp, axis=1)
        cand = (dist, cp, s0 + t)
        best = cand if best is None else tuple(np.where((cand[0] < best[0])[:, None] if k == 1 else cand[0] < best[0], cand[k], best[k]) for k in range(3))
    dist, cp, sv = best; rdir = (X - cp) / np.maximum(dist[:, None], 1e-6)
    s_cuff = Lt - SL['s_end_back']                                    # cuff end just above the wrist joint (drawn cuff end z ~0.80)
    Rr = np.interp(sv, [0.0, 0.06, 0.16, s_cuff - SL['cuff_len'] - 0.02, s_cuff - SL['cuff_len'], s_cuff], [0, SL['r_up'], SL['r_mid'], SL['r_mid'], SL['r_cuff'], SL['r_cuff']])
    w = np.clip((sv - 0.02) / 0.06, 0, 1)                             # shoulder cap: library shape
    newX = cp + rdir * np.maximum(Rr, dist)[:, None]
    V2[sel] = X + w[:, None] * (newX - X); sinfo[sel, 0] = sv; sinfo[sel, 1] = s_cuff
# profile: front edge from the drawing; back edge = model back + back_add (hair hides the drawn back)
z = V2[:, 2]; zb = np.linspace(z.min(), z.max(), 60); mlo = np.full(60, np.nan); mhi = np.full(60, np.nan)
tors = ~sleeve
for i, zz in enumerate(zb):
    m = tors & (np.abs(z - zz) < 0.01)
    if m.sum() > 2: mlo[i] = V2[m, 1].min(); mhi[i] = V2[m, 1].max()
mlo, mhi = sf.clean(mlo, 5, 1.5), sf.clean(mhi, 5, 1.5)
ml = np.interp(z, zb, mlo); mh = np.interp(z, zb, mhi); tl = np.interp(z, zp[oz], y_lo[oz]); th = mh + P['back_add']
u = (V2[:, 1] - ml) / np.maximum(mh - ml, 1e-4); ynew = tl + u * (th - tl)
V2[tors, 1] = ynew[tors]
V2 = garm.laplace(V2, F, 3, 0.4, mu=-0.43)
# --- crop: torso hem, sleeve cuff, open front
c = V2[F].mean(1); cs = sleeve[F].mean(1) > 0.5
xo0, xo1 = sf.px2world_h(P['open0'], 'front'), sf.px2world_h(P['open1'], 'front')
sc = sinfo[F].mean(1); keep = np.where(cs, sc[:, 0] < sc[:, 1], c[:, 2] > P['hem'])
keep &= ~((~cs) & (c[:, 1] < 0) & (c[:, 0] > xo0) & (c[:, 0] < xo1))
V2, F, UV, used = garm.crop(V2, F, UV, keep); W = W[used]; sleeve = sleeve[used]
# drop small disconnected islands
from scipy.sparse.csgraph import connected_components
key = garm.weld_key(V2, 1e-5); nc, lab = connected_components(garm.adjacency(key[F], key.max() + 1))
big = np.argmax(np.bincount(lab)); kf = lab[key[F[:, 0]]] == big
V2, F, UV, used = garm.crop(V2, F, UV, kf); W = W[used]; sleeve = sleeve[used]
# --- straight cut edges: boundary verts of the open front snap to the cut line, hem/cuff boundary verts to their height
key = garm.weld_key(V2, 1e-5); bev = np.unique(garm.boundary_edges(key[F])); onb = np.isin(key, bev)
fr = ~sleeve & (V2[:, 1] < 0) & (((V2[:, 0] > xo0) & (V2[:, 0] < xo1)) | (onb & (np.minimum(np.abs(V2[:, 0] - xo0), np.abs(V2[:, 0] - xo1)) < 0.03)))   # every front vert inside the opening + boundary verts near it
V2[fr, 0] = np.where(np.abs(V2[fr, 0] - xo0) < np.abs(V2[fr, 0] - xo1), xo0, xo1)
hm = onb & ~sleeve & ~fr & (np.abs(V2[:, 2] - P['hem']) < 0.03); V2[hm, 2] = P['hem']

print('snapped front', fr.sum(), 'hem', hm.sum())
# --- stand collar: extrude the neckline boundary (top loop) up by col_h, leaning in by col_in
key = garm.weld_key(V2, 1e-5); K = key.max() + 1; Vk = np.zeros((K, 3)); Vk[key] = V2
be = garm.boundary_edges(key[F]); top = be[(Vk[be][:, :, 2].min(1) > 1.25)]
rep = np.zeros(K, int); rep[key] = np.arange(len(V2))
ctr = Vk[np.unique(top)].mean(0)
nv = {}
NV, NF, NUV, NW = [], [], [], []
def newv(k):
    if k not in nv:
        p = Vk[k].copy(); d = p[:2] - ctr[:2]; d /= np.linalg.norm(d) + 1e-9
        p[2] += P['col_h']; p[:2] -= d * P['col_in']; nv[k] = len(V2) + len(NV); NV.append(p); NW.append(W[rep[k]])
    return nv[k]
for a, b in top:
    a2, b2 = newv(a), newv(b); ia, ib = rep[a], rep[b]
    NF += [[ia, ib, b2], [ia, b2, a2]]; NUV += [[[0.02, 0.98], [0.03, 0.98], [0.03, 0.99]], [[0.02, 0.98], [0.03, 0.99], [0.02, 0.99]]]
V2 = np.r_[V2, np.array(NV)]; W = np.r_[W, np.array(NW)]; F = np.r_[F, np.array(NF)]; UV = np.r_[UV, np.array(NUV)]
collar = np.r_[np.zeros(len(V2) - len(NV), bool), np.ones(len(NV), bool)]; sleeve = np.r_[sleeve, np.zeros(len(NV), bool)]
# --- clearance: body (+ neck top) and optional under-garment
BV = np.r_[B['V'], B['NT_V']]; BF = np.r_[B['F'], B['NT_F'] + len(B['V'])]
npush = 0
for it in range(3):
    V2, n = garm.push_out(V2, BV, BF, P['clear'], 0.08); npush += n
    if P['under']:
        U = np.load(P['under']); V2, n2 = garm.push_out(V2, U['V'], U['F'], 0.006, 0.04); npush += n2
    if it < 2: V2 = garm.laplace(V2, F, 1, 0.3)
# --- fabric depth (coordinator 12-08): the open front and the hem get a 5 mm inward facing strip so the edge reads as cloth thickness
key = garm.weld_key(V2, 1e-5); K = key.max() + 1; rep = np.zeros(K, int); rep[key] = np.arange(len(V2)); Vk = V2[rep]
nrm = garm.vnormals(V2, F)[rep]; nrm = np.where(((Vk[:, :2] - [0, 0.02]) * nrm[:, :2]).sum(1, keepdims=True) < 0, -nrm, nrm)
be = garm.boundary_edges(key[F]); sk = sleeve[rep]; ck = collar[rep]
def edgev(k):
    p = Vk[k]
    return (not sk[k]) and (not ck[k]) and ((p[1] < 0 and min(abs(p[0] - xo0), abs(p[0] - xo1)) < 0.004) or abs(p[2] - P['hem']) < 0.004)
NV, NF, NUV, NW, nv = [], [], [], [], {}
def inv(k):
    if k not in nv: nv[k] = len(V2) + len(NV); NV.append(Vk[k] - nrm[k] * P['depth']); NW.append(W[rep[k]])
    return nv[k]
for a, b in be:
    if not (edgev(a) and edgev(b)): continue
    a2, b2 = inv(a), inv(b); ia, ib = rep[a], rep[b]
    NF += [[ia, b2, ib], [ia, a2, b2]]; NUV += [[[0.02, 0.98], [0.03, 0.99], [0.03, 0.98]], [[0.02, 0.98], [0.02, 0.99], [0.03, 0.99]]]
if NV:
    V2 = np.r_[V2, np.array(NV)]; W = np.r_[W, np.array(NW)]; F = np.r_[F, np.array(NF)]; UV = np.r_[UV, np.array(NUV)]
    sleeve = np.r_[sleeve, np.zeros(len(NV), bool)]; collar = np.r_[collar, np.zeros(len(NV), bool)]
print('facing verts', len(NV))
np.savez(OUT, V=V2, F=F, UV=UV, W=W, names=R['names'], sleeve=sleeve, collar=collar)
print('JACKET', len(V2), len(F), 'pushed', npush, 'z', V2[:, 2].min().round(3), V2[:, 2].max().round(3), 'collar ring', len(NV))
