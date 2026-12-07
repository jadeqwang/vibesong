# Crisp cotton shirt (coordinator round 2): rebuild the shirt geometry so it hangs straight from built-out shoulders.
#  A. body panels (UV islands front L/R + back) below the armpit: per-height polar radius field around the torso axis,
#     r = max(body + ease, the r just above it) going down (cloth hangs, never tucks into the waist), capped, smoothed.
#  B. sleeves + shoulder caps + yoke: Taubin smoothing (kills the bunched caps / wrinkle noise); cuff band kept.
#  C. standing point collar: the flat MakeHuman collar is re-laid as stand (up the neck) + leaf folded down over it.
# usage: xmc_crisp.py BODY.glb IN.npz OUT.npz [k=v]
import sys, numpy as np, trimesh
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/garm')
from xmc_glb import GLB
from xmc_islands import islands
from scipy.sparse import csr_matrix
BODY, IN, OUT = sys.argv[1:4]
P = dict(ease_fb=0.010, ease_side=0.016, cap=0.030, z_top=1.22, blend=0.05, taubin=12, stand_h=0.026, leaf_drop_front=0.045, leaf_drop_back=0.030, cuff_x=0.36)
for kv in sys.argv[4:]: k, v = kv.split('='); P[k] = float(v)
g = GLB(BODY); pr = g.J['meshes'][0]['primitives'][0]; Pg = g.get(pr['attributes']['POSITION']).astype(float)
G = np.stack([Pg[:, 0], -Pg[:, 2], Pg[:, 1]], 1); GF = g.get(pr['indices']).reshape(-1, 3)
S = dict(np.load(IN, allow_pickle=True)); X = S['X'].copy(); lab = S['lab']; SF = [list(map(int, f)) for f in S['SF']]; SUV = [np.array(u, float) for u in S['SUV']]
shirt = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)]))
isl = islands(SF, SUV, lab)
vis = {}
for fi, f in enumerate(SF):
    for v in f: vis.setdefault(v, set()).add(isl[fi])
def verts_of(ids): return np.array(sorted(v for v, s in vis.items() if s & ids))
# island roles from their 3D position (robust to numbering)
cen = {i: np.mean([X[SF[f]].mean(0) for f in np.flatnonzero(isl == i)], 0) for i in np.unique(isl) if i < 100}
cnt = {i: int((isl == i).sum()) for i in cen}
collar = {i for i in cen if cen[i][2] > 1.29 and abs(cen[i][0]) < 0.05}
sleeve = {i for i in cen if abs(cen[i][0]) > 0.2}
panel = set(cen) - collar - sleeve
info = dict(collar=sorted(collar), sleeve=sorted(sleeve), panel=sorted(panel))
n = len(X); e = np.array([(a, b) for f in SF for a, b in zip(f, f[1:] + f[:1])])
A = csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)); A = ((A + A.T) > 0).astype(float); deg = np.maximum(A.sum(1).A1, 1)
ed = np.sort(e, 1); u, c = np.unique(ed, axis=0, return_counts=True); bnd = np.zeros(n, bool); bnd[np.unique(u[c == 1])] = True
# ---- A. panels: polar field
torso = (np.abs(G[:, 0]) < 0.22) & (G[:, 2] > 0.80) & (G[:, 2] < 1.30)
bm = trimesh.Trimesh(G, GF, process=False)
PV = verts_of(panel); PV = PV[X[PV, 2] < P['z_top'] + P['blend']]
zs = np.arange(0.80, P['z_top'] + P['blend'] + 0.011, 0.01); th = np.radians(np.arange(-180, 180, 5))
cx = np.array([G[torso & (np.abs(G[:, 2] - z) < 0.01), 0].mean() for z in zs]); cy = np.array([G[torso & (np.abs(G[:, 2] - z) < 0.01), 1].mean() for z in zs])
RB = np.zeros((len(zs), len(th)))
for i, z in enumerate(zs):
    o = np.tile([cx[i], cy[i], z], (len(th), 1)); d = np.stack([np.cos(th), np.sin(th), 0 * th], 1)
    loc, ri, _ = bm.ray.intersects_location(o, d, multiple_hits=True)
    for k in range(len(th)):
        h = loc[ri == k]; h = h[np.abs(h[:, 0]) < 0.24]          # torso only (T-pose arms are out at |x| > .24 / higher)
        RB[i, k] = np.linalg.norm(h[:, :2] - o[k, :2], axis=1).max() if len(h) else np.nan
RB = np.where(np.isnan(RB), np.nanmedian(RB, 0, keepdims=True), RB)
ease = P['ease_fb'] + (P['ease_side'] - P['ease_fb']) * np.abs(np.cos(th))[None]
RT = RB + ease
for i in range(len(zs) - 2, -1, -1): RT[i] = np.maximum(RT[i], np.minimum(RT[i + 1], RB[i] + P['cap']))   # hang straight down
from scipy.ndimage import gaussian_filter
RT = gaussian_filter(RT, (1.5, 1.0), mode=('nearest', 'wrap'))
RT = np.maximum(RT, RB + 0.006)
zi = np.clip(np.interp(X[PV, 2], zs, np.arange(len(zs))), 0, len(zs) - 1)
ccx = np.interp(X[PV, 2], zs, cx); ccy = np.interp(X[PV, 2], zs, cy)
ang = np.arctan2(X[PV, 1] - ccy, X[PV, 0] - ccx); ti = (np.degrees(ang) + 180) / 5
i0 = np.floor(zi).astype(int); i1 = np.minimum(i0 + 1, len(zs) - 1); fz = zi - i0
j0 = np.floor(ti).astype(int) % len(th); j1 = (j0 + 1) % len(th); ft = ti - np.floor(ti)
r = (RT[i0, j0] * (1 - fz) * (1 - ft) + RT[i1, j0] * fz * (1 - ft) + RT[i0, j1] * (1 - fz) * ft + RT[i1, j1] * fz * ft)
w = np.clip((P['z_top'] + P['blend'] - X[PV, 2]) / P['blend'], 0, 1)        # 1 below z_top, fades to 0 above
r_now = np.hypot(X[PV, 0] - ccx, X[PV, 1] - ccy)
# placket overlap: keep the front-opening layers apart (the left front sits over the right by its current radius order)
rn = r_now + w * (r - r_now) + (r_now - np.interp(X[PV, 2], zs, np.zeros_like(zs))) * 0  # same order kept below
rn = np.where(bnd[PV] & (np.abs(X[PV, 0]) < 0.03) & (X[PV, 1] < 0), rn + 0.002, rn)
X[PV, 0] = ccx + rn * np.cos(ang); X[PV, 1] = ccy + rn * np.sin(ang)
info['panel_verts'] = int(len(PV)); info['panel_move_mm'] = round(float(np.abs(rn - r_now).max() * 1000), 1)
# ---- B. Taubin smoothing (all shirt verts except boundary loops, cuff band, collar)
SV = np.flatnonzero(lab == shirt)
CV = verts_of(collar)
fix = bnd.copy(); fix[CV] = True; fix[np.abs(X[:, 0]) > P['cuff_x']] = True; fix[lab != shirt] = True
for it in range(int(P['taubin'])):
    for lam in (0.55, -0.57):
        L = (A @ X) / deg[:, None] - X
        X[~fix] += lam * L[~fix]
# ---- C. standing point collar
if len(CV):
    neck = (G[:, 2] > 1.36) & (G[:, 2] < 1.42) & (np.abs(G[:, 0]) < 0.09)
    ncx, ncy = G[neck, 0].mean(), G[neck, 1].mean()
    def neck_r(phi, z):
        o = np.stack([np.full_like(phi, ncx), np.full_like(phi, ncy), z], 1); d = np.stack([np.cos(phi), np.sin(phi), 0 * phi], 1)
        loc, ri, _ = bm.ray.intersects_location(o, d, multiple_hits=True); out = np.full(len(phi), 0.055)
        for k in range(len(phi)):
            h = loc[ri == k]
            if len(h): out[k] = np.linalg.norm(h[:, :2] - o[k, :2], axis=1).min()
        return out
    # neckline = collar verts shared with panel faces; t = distance from the neckline / max at that angle
    NL = np.array([v for v in CV if vis[v] & panel])
    from scipy.spatial import cKDTree
    dn, jn = cKDTree(X[NL]).query(X[CV])
    phi = np.arctan2(X[CV, 1] - ncy, X[CV, 0] - ncx)
    pb = np.round(np.degrees(phi) / 15).astype(int); t = np.zeros(len(CV))
    for b in np.unique(pb): m = pb == b; t[m] = dn[m] / max(dn[m].max(), 1e-6)
    base = X[NL][jn]                                       # neckline point (already moved with the panels)
    zb = base[:, 2]
    rneck = neck_r(phi, zb + 0.015) + 0.009
    front = np.clip(-np.sin(phi), 0, 1)                    # 1 at the front (-y)
    ts = 0.42                                              # stand fraction of the collar width
    hs = P['stand_h'] * (1 - 0.5 * front)                 # lower stand at the front (top buttons open)
    zt = zb + hs                                           # fold line height
    stand = t <= ts
    zz = np.where(stand, zb + hs * t / ts, zt - (P['leaf_drop_back'] + (P['leaf_drop_front'] - P['leaf_drop_back']) * front) * (t - ts) / (1 - ts))
    rr = np.where(stand, rneck, rneck + 0.004 + 0.022 * np.clip((t - ts) / (1 - ts), 0, 1) ** 1.3 * (0.6 + 0.8 * front))
    inner = np.array([bool(vis[v] & {min(collar)}) and len(collar) > 1 and cnt[min(collar)] < cnt[max(collar)] for v in CV])
    rr = rr - 0.0015 * inner
    newC = np.stack([ncx + rr * np.cos(phi), ncy + rr * np.sin(phi), zz], 1)
    keepnl = np.isin(CV, NL)
    X[CV[~keepnl]] = newC[~keepnl]
    info['collar_verts'] = int(len(CV)); info['collar_top_z'] = round(float(zz.max()), 3)
S['X'] = X; S['Xcrisp_info'] = np.array(str(info))
np.savez(OUT, **S); print('CRISP', info)
