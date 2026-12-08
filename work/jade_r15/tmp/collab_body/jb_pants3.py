# navy wide-leg cargo pants v3 (coordinator 12-08: library mesh too lumpy): built from scratch as two parametric leg tubes whose
# cross-sections are superellipses spanning the DRAWN front width (per leg) and profile depth at every height; flat inner wall above
# the crotch (the tubes meet at the centre seam), long soft vertical folds growing toward the hem, the drawn break / stack over the
# shoes (front hem higher than back + damped ripples). Regular grid -> crisp pocket / strap detail. Weights: body-surface transfer.
# usage: jb_pants3.py RIG.npz RIGBODY.json BODY.npz OUT.npz [k=v]
import sys, os, json, numpy as np, trimesh
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import cam, seg, silfit as sf, garm
from scipy.spatial import cKDTree
RIG, RB, BODY, OUT = sys.argv[1:5]
P = dict(crotch_row=578, row0=403, row1=912, hemf=0.020, hemb=-0.012, NA=160, NZ=300, ztop=1.0, fold=0.007, stack=0.005, sdec=0.045, clear=0.008, pin=6.0, zsm=16)
for kv in sys.argv[5:]: k, v = kv.split('='); P[k] = float(v)
M = seg.seg()['pants']; rows = np.arange(int(P['row0']), int(P['row1']))
zf = np.array([cam.y_of_row(r, 'front') for r in rows]); zp = np.array([cam.y_of_row(r, 'profile') for r in rows])
cxp = 239; xc0 = float(sf.px2world_h(cxp, 'front'))
xR_lo, xR_hi = sf.row_edges(M, 'front', rows, (30, cxp)); xL_lo, xL_hi = sf.row_edges(M, 'front', rows, (cxp, 380))
y_lo, y_hi = sf.row_edges(M, 'profile', rows, (790, 1100)); bad = (y_hi - y_lo) < 0.15; y_lo[bad] = np.nan; y_hi[bad] = np.nan
cl = lambda a: sf.clean(a, 15, P['zsm']); xR_lo, xR_hi, xL_lo, xL_hi, y_lo, y_hi = map(cl, (xR_lo, xR_hi, xL_lo, xL_hi, y_lo, y_hi))
zc = cam.y_of_row(P['crotch_row'], 'front'); gap = rows >= P['crotch_row']
xR_hi = np.where(gap, xR_hi, xc0 + 0.004); xL_lo = np.where(gap, xL_lo, xc0 - 0.004)
of = np.argsort(zf); op = np.argsort(zp)
I = lambda z, a, o, zz: np.interp(z, zz[o], a[o])
NA, NZ = int(P['NA']), int(P['NZ']); th = np.arange(NA + 1) / NA * 2 * np.pi          # +1: duplicated seam column for UVs
Vs, Fs, UVs = [], [], []; rng = np.random.default_rng(3)
for side in (1, -1):
    xo = (xL_hi if side > 0 else xR_lo); xi = (xL_lo if side > 0 else xR_hi)
    ph = rng.uniform(0, 2 * np.pi, 4)
    # hem height per column from the column's depth position (front higher, back breaks lower over the heel)
    zlow = 0.06; cy0 = 0.5 * (I(zlow, y_lo, op, zp) + I(zlow, y_hi, op, zp)); ay0 = 0.5 * (I(zlow, y_hi, op, zp) - I(zlow, y_lo, op, zp))
    ycol = cy0 + ay0 * np.sign(np.sin(th)) * np.abs(np.sin(th)) ** (2 / 2.3)   # sin<0 -> front (-y)
    t = np.clip((ycol - (cy0 - 0.08)) / 0.16, 0, 1); zb = P['hemf'] + t * (P['hemb'] - P['hemf'])
    s = np.linspace(0, 1, NZ); Z = zb[None, :] + s[:, None] * (P['ztop'] - zb[None, :])        # (NZ, NA+1)
    xa, xb = I(Z, xo, of, zf), I(Z, xi, of, zf)                                             # outer / inner x
    ya, yb = I(Z, y_lo, op, zp), I(Z, y_hi, op, zp)
    cx, ax = 0.5 * (xa + xb), 0.5 * np.abs(xa - xb); cy, ay = 0.5 * (ya + yb), 0.5 * (yb - ya)
    c, sn = np.cos(th)[None], np.sin(th)[None]
    inner = np.clip((Z - (zc - 0.10)) / 0.12, 0, 1)                                         # 0 below the crotch .. 1 above
    pexp = np.where(c > 0, 2.3, 2.3 + inner * 5.0)                                          # flat inner wall above the crotch
    ex = np.sign(c) * np.abs(c) ** (2 / pexp); ey = np.sign(sn) * np.abs(sn) ** (2 / pexp)
    X = cx + side * ax * ex; Y = cy + ay * ey
    # soft long vertical folds (stronger toward the hem) + damped stack ripples just above the hem
    fz = np.clip((zc - Z) / zc, 0, 1) ** 0.8
    fold = P['fold'] * fz * (0.55 * np.sin(5 * th + ph[0]) + 0.3 * np.sin(8 * th + ph[1]) + 0.15 * np.sin(13 * th + ph[2]))[None] * np.ones_like(Z)
    h = Z - zb[None]; stack = P['stack'] * np.exp(-h / P['sdec']) * np.sin(2 * np.pi * h / 0.05 + 2 * th[None] + ph[3])
    d = fold + stack; d = np.where(inner > 0.5, d * (1 - inner), d)
    nx, ny = side * ex, ey; nn = np.maximum(np.hypot(nx, ny), 1e-6); X = X + d * nx / nn; Y = Y + d * ny / nn
    V = np.stack([X, Y, Z], -1)                                                             # (NZ, NA+1, 3)
    base = sum(len(v) for v in Vs); idx = base + np.arange(NZ * (NA + 1)).reshape(NZ, NA + 1)
    a, b, cc, dd = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
    Fq = np.r_[np.stack([a, b, cc], -1).reshape(-1, 3), np.stack([a, cc, dd], -1).reshape(-1, 3)]
    if side < 0: Fq = Fq[:, ::-1]                                                           # mirrored leg: keep outward winding
    u = (np.arange(NA + 1) / NA)[None] * np.ones((NZ, 1)) * 0.5 + (0.5 if side > 0 else 0.0); v = s[:, None] * np.ones((1, NA + 1))
    uv = np.stack([u, v], -1).reshape(-1, 2)
    Vs.append(V.reshape(-1, 3)); Fs.append(Fq); UVs.append(uv)
V = np.concatenate(Vs); F = np.concatenate(Fs); UVv = np.concatenate(UVs)
# the seam column duplicates column 0 -> weld positions exactly
B = np.load(BODY); BV = np.r_[B['V'], B['NT_V']]; BF = np.r_[B['F'], B['NT_F'] + len(B['V'])]
npush = 0
for it in range(3):
    V, n = garm.push_out(V, BV, BF, P['clear'], 0.10); npush += n
    if it < 2: V = garm.laplace(V, F, 2, 0.5, mu=-0.53)
R = np.load(RIG); _, nb = cKDTree(B['Ms']).query(BV); BW = R['W'][nb].astype(float)
tm = trimesh.Trimesh(BV, BF, process=False); cp, dist, tid = trimesh.proximity.closest_point(tm, V)
bc = np.clip(trimesh.triangles.points_to_barycentric(BV[BF[tid]], cp), 0, 1); W = np.einsum('vk,vkj->vj', bc, BW[BF[tid]])
np.savez(OUT, V=V, F=F, UV=UVv[F], W=W.astype(np.float32), names=R['names'])
print('PANTS3', len(V), len(F), 'pushed', npush, 'z', V[:, 2].min().round(3), V[:, 2].max().round(3))
