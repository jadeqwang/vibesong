# Looser straight-leg jeans with one soft break over the shoe (coordinator round 2).
# Per leg, per height: polar radius field around the body leg axis; thigh = body + ease_thigh, from the knee down the
# radius never shrinks (straight leg: r(z) = max(body + ease, r(knee))); smoothed; a soft break fold 3-7 cm above the hem.
# usage: xmc_straight.py BODY.glb IN.npz OUT.npz [k=v]
import sys, numpy as np, trimesh
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); from xmc_glb import GLB
from scipy.ndimage import gaussian_filter
BODY, IN, OUT = sys.argv[1:4]
P = dict(ease_thigh=0.016, ease_knee=0.024, knee_z=0.50, crotch_z=0.80, hem_scale=1.0, break_amp=0.007, break_z=0.05, hem_drop=0.012)
for kv in sys.argv[4:]: k, v = kv.split('='); P[k] = float(v)
g = GLB(BODY); pr = g.J['meshes'][0]['primitives'][0]; Pg = g.get(pr['attributes']['POSITION']).astype(float)
G = np.stack([Pg[:, 0], -Pg[:, 2], Pg[:, 1]], 1); GF = g.get(pr['indices']).reshape(-1, 3); bm = trimesh.Trimesh(G, GF, process=False)
S = dict(np.load(IN, allow_pickle=True)); X = S['X'].copy(); lab = S['lab']
shirt = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)])); JV = np.flatnonzero(lab != shirt)
info = {}
zs = np.arange(0.04, P['crotch_z'] + 0.001, 0.01); th = np.radians(np.arange(-180, 180, 6))
for sg, nm in ((1, 'L'), (-1, 'R')):
    leg = (np.sign(G[:, 0]) == sg) & (G[:, 2] < P['crotch_z'] + 0.02) & (G[:, 2] > 0.03)
    cx = np.array([G[leg & (np.abs(G[:, 2] - z) < 0.012), 0].mean() for z in zs]); cy = np.array([G[leg & (np.abs(G[:, 2] - z) < 0.012), 1].mean() for z in zs])
    ok = ~np.isnan(cx); print(nm, 'empty slices at z', zs[~ok].round(2).tolist())
    cx = np.interp(zs, zs[ok], cx[ok]); cy = np.interp(zs, zs[ok], cy[ok])
    RB = np.zeros((len(zs), len(th)))
    for i, z in enumerate(zs):
        o = np.tile([cx[i], cy[i], z], (len(th), 1)); d = np.stack([np.cos(th), np.sin(th), 0 * th], 1)
        loc, ri, _ = bm.ray.intersects_location(o, d, multiple_hits=False)
        rr = np.full(len(th), np.nan); rr[ri] = np.linalg.norm(loc[:, :2] - o[ri, :2], axis=1); RB[i] = rr
    RB = np.where(np.isnan(RB), np.nanmedian(RB, 1, keepdims=True), RB)
    ease = np.interp(zs, [0, P['knee_z'], P['crotch_z']], [P['ease_knee'], P['ease_knee'], P['ease_thigh']])[:, None]
    RT = RB + ease
    ki = int(np.argmin(np.abs(zs - P['knee_z'])))
    # straight leg below the knee: circular-ish tube with the knee's mean radius (never tighter than body + 1 cm)
    rk = RT[ki].mean()
    for i in range(ki - 1, -1, -1): RT[i] = np.maximum(RB[i] + 0.010, rk * P['hem_scale'] + 0.25 * (RT[i] - RT[i].mean()))
    for i in range(ki + 1, len(zs)): RT[i] = np.maximum(RT[i], RT[i - 1] - 0.004)   # thigh widens smoothly to the knee radius
    RT = gaussian_filter(RT, (2.5, 1.5), mode=('nearest', 'wrap'))   # j2: lumpy legs
    m = JV[(np.sign(X[JV, 0]) == sg) & (X[JV, 2] < P['crotch_z'] - 0.03)]
    z = X[m, 2]; ccx = np.interp(z, zs, cx); ccy = np.interp(z, zs, cy)
    ang = np.arctan2(X[m, 1] - ccy, X[m, 0] - ccx)
    zi = np.clip(np.interp(z, zs, np.arange(len(zs))), 0, len(zs) - 1); ti = (np.degrees(ang) + 180) / 6
    i0 = np.floor(zi).astype(int); i1 = np.minimum(i0 + 1, len(zs) - 1); fz = zi - i0; j0 = np.floor(ti).astype(int) % len(th); j1 = (j0 + 1) % len(th); ft = ti - np.floor(ti)
    r = RT[i0, j0] * (1 - fz) * (1 - ft) + RT[i1, j0] * fz * (1 - ft) + RT[i0, j1] * (1 - fz) * ft + RT[i1, j1] * fz * ft
    w = np.clip((P['crotch_z'] - 0.03 - z) / 0.08, 0, 1)
    r0 = np.hypot(X[m, 0] - ccx, X[m, 1] - ccy); rn = r0 + w * (r - r0)
    # soft break: one fold ring, strongest at the front (-y), fading to the back
    zmin = X[m, 2].min(); hz = z - zmin; frontw = np.clip(-np.sin(ang), 0, 1) * 0.7 + 0.3
    rn += P['break_amp'] * frontw * np.exp(-((hz - P['break_z']) / 0.018) ** 2)
    X[m, 0] = ccx + rn * np.cos(ang); X[m, 1] = ccy + rn * np.sin(ang)
    # hem drops a little at the back (rests on the heel counter) and the bottom 4 cm compresses toward the fold
    X[m, 2] = np.where(hz < 0.04, z - P['hem_drop'] * (1 - hz / 0.04) * np.clip(np.sin(ang), 0, 1), z)
    info[nm] = dict(verts=int(len(m)), knee_r_mm=round(float(rk * 1000), 1), max_move_mm=round(float(np.abs(rn - r0).max() * 1000), 1))
# Taubin smoothing of the jeans legs (boundary loops fixed) to remove the remaining wrinkle lumps
from scipy.sparse import csr_matrix
SFl = [list(map(int, f)) for f in S['SF']]; n = len(X); e = np.array([(a, b) for f in SFl for a, b in zip(f, f[1:] + f[:1])])
A = csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)); A = ((A + A.T) > 0).astype(float); deg = np.maximum(A.sum(1).A1, 1)
ed = np.sort(e, 1); u, c = np.unique(ed, axis=0, return_counts=True); bnd = np.zeros(n, bool); bnd[np.unique(u[c == 1])] = True
fix = bnd | (lab == shirt) | (X[:, 2] > P['crotch_z'] - 0.02)
for it in range(int(P.get('taubin', 10))):
    for lam in (0.55, -0.57):
        L = (A @ X) / deg[:, None] - X; X[~fix] += lam * L[~fix]
S['X'] = X; np.savez(OUT, **S); print('STRAIGHT', info)
