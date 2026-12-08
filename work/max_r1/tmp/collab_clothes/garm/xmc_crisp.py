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
# ---- A0. longer shirt with a curved shirt-tail hem (drawing: hem near the crotch at centre front/back, higher at the sides)
PA = verts_of(panel); zh = X[PA, 2].min(); ztop_s = 1.00
angA = np.arctan2(X[PA, 1], X[PA, 0]); side = np.abs(np.cos(angA)) ** P.get('hem_pow', 2)   # xmc96: hem_pow > 2 keeps the front/back level and lifts only near the side seams (j95: pow 2 read as a pointed V)
ext = P.get('hem_ext', 0.075) * (1 - P.get('hem_side', 0.55) * side)   # xmc88: hem_side > 1 lifts the side seams (curved shirttail)
m_ = X[PA, 2] < ztop_s
f_ = (ztop_s - X[PA, 2]) / (ztop_s - zh)
X[PA[m_], 2] = X[PA[m_], 2] - (ext * f_)[m_]
info['hem_before'] = round(float(zh), 3); info['hem_after'] = round(float(X[PA, 2].min()), 3)
# ---- A. panels: polar field
torso = (np.abs(G[:, 0]) < 0.22) & (G[:, 2] > 0.68) & (G[:, 2] < 1.30)
bm = trimesh.Trimesh(G, GF, process=False)
PV = verts_of(panel); PV = PV[X[PV, 2] < P['z_top'] + P['blend']]
zs = np.arange(0.70, P['z_top'] + P['blend'] + 0.011, 0.01); th = np.radians(np.arange(-180, 180, 5))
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
# ---- C. standing point collar: the flat MakeHuman collar faces are dropped; a new collar strip is built on the shirt's
# neckline (stand up the neck, fold, leaf down over it, points at the front), UVs mirrored inside a plain-stripe part of
# the back panel so the stripes run across the collar band (callout).
if len(CV) and P.get('newcollar', 1):
    import cv2
    neck = (G[:, 2] > 1.36) & (G[:, 2] < 1.42) & (np.abs(G[:, 0]) < 0.09)
    ncx, ncy = G[neck, 0].mean(), G[neck, 1].mean()
    NL = np.array([v for v in CV if vis[v] & panel])
    if 'lapel_mask' in S: NL = NL[~S['lapel_mask'][NL]]     # round 3c: the collar runs only along the unfolded neckline (lapels carry the front)
    if P.get('centre_mode', 0):   # xmc85: the chin-biased centre (head verts z 1.36-1.42) sat 2 cm OUTSIDE the front of the neckline ring -> angles folded at the ends
        ncx, ncy = X[NL, 0].mean(), X[NL, 1].mean()
    phiN = np.arctan2(X[NL, 1] - ncy, X[NL, 0] - ncx)
    # collar span: everything except the front opening; front = -y = phi -90 deg. Unwrap from the front.
    rel = (phiN + np.pi / 2) % (2 * np.pi)                     # 0 at the front centre, increasing toward +x... around
    if 'NLDUMP' in __import__('os').environ: np.save(__import__('os').environ['NLDUMP'], np.c_[X[NL], [ncx] * len(NL), [ncy] * len(NL)])
    o = np.argsort(rel); rel, NLs = rel[o], NL[o]; print('NL_REL_DEG', np.degrees(rel.min()).round(1), np.degrees(rel.max()).round(1))
    gap = np.radians(P.get('gap_deg', 26))                      # front opening (top buttons open)
    K = 64; rs = np.linspace(max(gap / 2, rel.min()), min(2 * np.pi - gap / 2, rel.max()), K)
    Bx = np.interp(rs, rel, X[NLs, 0], period=2 * np.pi); By = np.interp(rs, rel, X[NLs, 1], period=2 * np.pi); Bz = np.interp(rs, rel, X[NLs, 2], period=2 * np.pi)
    if P.get('base_smooth', 0):
        for it_ in range(int(P['base_smooth'])):
            for A_ in (Bx, By, Bz): A_[1:-1] = 0.5 * A_[1:-1] + 0.25 * (A_[:-2] + A_[2:])
    phi = rs - np.pi / 2
    def neck_r(phi, z):
        o_ = np.stack([np.full_like(phi, ncx), np.full_like(phi, ncy), z], 1); d = np.stack([np.cos(phi), np.sin(phi), 0 * phi], 1)
        loc, ri, _ = bm.ray.intersects_location(o_, d, multiple_hits=True); out = np.full(len(phi), 0.06)
        for k in range(len(phi)):
            h = loc[ri == k]
            if len(h): out[k] = np.linalg.norm(h[:, :2] - o_[k, :2], axis=1).min()
        return out
    front = np.cos(rs / 2) ** 2                                  # 1 at the opening, 0 at the back centre
    if P.get('front_mode', 0):   # 3c xmc72: the neckline covers rel ~128..227 deg about this neck centre, so cos(rs/2)^2 stays ~.2 at the ends;
        uu = np.abs(np.arange(K) - (K - 1) / 2) / ((K - 1) / 2); front = np.sin(uu * np.pi / 2) ** 2   # normalised: 1 at the collar ends
    rB = np.hypot(Bx - ncx, By - ncy)
    rN = np.maximum(neck_r(phi, Bz + 0.02) + 0.006, rB - 0.004)
    hs = P['stand_h'] * (1 - P.get('stand_front', 0.45) * front)
    back = (1 - front) ** 2
    hs = np.clip(hs + back * np.clip(P.get('neck_z', 1.372) + 0.75 * hs - (Bz + hs), 0, None), 0, 0.06)   # at the back the stand reaches up the neck
    drop = P['leaf_drop_back'] + (P['leaf_drop_front'] - P['leaf_drop_back']) * front ** 2
    # rows: stand (4 rows) then leaf (5 rows); each row = (radius, z)
    rows = []
    for t in np.linspace(0, 1, 4): rows.append((rB + (rN - rB) * t, Bz + hs * t))
    # leaf rows lie on the shirt surface below the fold (ray cast from the neck axis to the shirt panels, + 3 mm)
    T3 = np.array([(f[0], f[k], f[k + 1]) for fi, f in enumerate(SF) if isl[fi] in panel or isl[fi] in sleeve for k in range(1, len(f) - 1)])
    shm = trimesh.Trimesh(X, T3, process=False)
    def to_surf(tgt):
        cpp, dd_, tt_ = trimesh.proximity.closest_point(shm, tgt); nrm = shm.face_normals[tt_]
        outw = np.sign((((cpp - [ncx, ncy, 0]) * [1, 1, 0]) * nrm).sum(1))[:, None]; return cpp + P.get('leaf_off', 0.003) * nrm * outw, dd_
    Ftop = np.stack([ncx + (rN + 0.005) * np.cos(phi), ncy + (rN + 0.005) * np.sin(phi), Bz + hs], 1)
    Eraw = np.stack([ncx + (rN + P.get('leaf_out', 0.03)) * np.cos(phi), ncy + (rN + P.get('leaf_out', 0.03)) * np.sin(phi), Bz - drop], 1)
    # 3c xmc72: front leaves spread out sideways over the chest (drawing: both points fold down and lie flat, pointing outward)
    spr = P.get('leaf_spread', 0.0) * front ** 2; sx = np.sign(np.cos(phi) + 1e-9)
    Eraw[:, 0] += sx * spr; Eraw[:, 1] -= P.get('leaf_fwd', 0.0) * front ** 2
    E, _ = to_surf(Eraw); Dl = E - Ftop; Dl /= np.linalg.norm(Dl, axis=1, keepdims=True)
    Lleaf = P.get('leaf_len', 0.026) + P.get('tip_len', 0.034) * front ** 4   # short leaf round the back/sides (judges j2: shoulder 'epaulet' flaps), points only at the front
    # 3c xmc72: collar points fold DOWN onto the chest: near the opening the leaf aims at a tip target on the front panel
    # (tip_drop below the neckline, tip_side outward); blended in with weight front**tip_pow (0 = old behaviour)
    LV = Dl * Lleaf[:, None]
    if P.get('tip_drop', 0) > 0:
        sx2 = np.sign(Bx - ncx); Tt = np.stack([Bx + sx2 * P.get('tip_side', 0.015), By - P.get('tip_fwd2', 0.0), Bz - P['tip_drop']], 1)
        # front surface by ray along -y from behind (closest-point snapping from inside the torso landed on inner faces)
        o3 = Tt.copy(); o3[:, 1] = 0.2; loc3, ri3, ti3 = shm.ray.intersects_location(o3, np.tile([0, -1.0, 0], (len(o3), 1)), multiple_hits=True)
        for k3 in range(len(Tt)):
            h3 = loc3[ri3 == k3]
            if len(h3): Tt[k3] = h3[np.argmin(h3[:, 1])] + [0, -P.get('leaf_off', 0.003), 0]
        wt = (front ** P.get('tip_pow', 6))[:, None]
        LV = (1 - wt) * LV + wt * (Tt - Ftop)
    for t in np.linspace(0, 1, 6)[1:]:
        tgt = Ftop + LV * t; on, dd_ = to_surf(tgt)
        pt_ = np.where((dd_ < P.get('surf_d', 0.02))[:, None], on, tgt)
        rows.append(pt_ if P.get('front_mode', 0) else (np.hypot(pt_[:, 0] - ncx, pt_[:, 1] - ncy), pt_[:, 2]))   # xmc72: keep full 3D (the (r,z) form lost the tips' sideways/forward offset)
    # the leaf points: extend the last ring forward/down at the two ends
    V = []; 
    for row in rows:
        if isinstance(row, np.ndarray): V.append(row); continue
        rr, zz = row; V.append(np.stack([ncx + rr * np.cos(phi), ncy + rr * np.sin(phi), zz], 1))
    V = np.array(V)                                              # (R, K, 3)
    if P.get('leaf_smooth', 0):   # xmc72: tame crumpled leaves - smooth every leaf row along the collar (k) and down the leaf (rows), ends pinned
        nst = 4
        for it_ in range(int(P['leaf_smooth'])):
            Vs = V.copy(); Vs[nst:, 1:-1] = 0.5 * V[nst:, 1:-1] + 0.25 * (V[nst:, :-2] + V[nst:, 2:])
            Vs[nst:-1] = 0.5 * Vs[nst:-1] + 0.25 * (Vs[nst - 1:-2] + Vs[nst + 1:]); V = Vs
        for r_ in range(nst, V.shape[0]):   # leaf stays outside the stand by leaf_off
            q = V[r_] - [ncx, ncy, 0]; rq = np.hypot(q[:, 0], q[:, 1]); rmin = np.hypot(V[nst - 1, :, 0] - ncx, V[nst - 1, :, 1] - ncy) + P.get('leaf_off', 0.003)
            sc = np.maximum(rmin / np.maximum(rq, 1e-6), 1); V[r_, :, 0] = ncx + q[:, 0] * sc; V[r_, :, 1] = ncy + q[:, 1] * sc
    pt = np.exp(-((np.arange(K) - 0) / 3.0) ** 2) + np.exp(-((np.arange(K) - (K - 1)) / 3.0) ** 2)
    V[-1, :, 2] -= 0.012 * pt; V[-1, :, 1] -= P.get('tip_fwd', 0.008) * pt
    nR = V.shape[0]; base = len(X)
    Xn = np.concatenate([X, V.reshape(-1, 3)]); idx = lambda r_, k: base + r_ * K + k
    newF = []
    for r_ in range(nR - 1):
        for k in range(K - 1):
            q = [idx(r_, k), idx(r_, k + 1), idx(r_ + 1, k + 1), idx(r_ + 1, k)]
            newF.append(q)
    # orient faces so their normals point away from the neck axis
    def fnorm(f):
        p = Xn[f]; return np.cross(p[1] - p[0], p[2] - p[0])
    for i, f in enumerate(newF):
        c3 = Xn[f].mean(0); out_ = np.array([c3[0] - ncx, c3[1] - ncy, 0])
        if fnorm(f) @ out_ < 0: newF[i] = f[::-1]
    # UVs: back panel, plain-stripe zone below the yoke; u = arc length from the back centre (mirrored), v = row distance
    BPI = max(panel, key=lambda i: (cen[i][1], cnt[i]))
    NT = 2048; mk = np.zeros((NT, NT), np.uint8)
    for fi in np.flatnonzero(isl == BPI):
        if X[SF[fi]].mean(0)[2] < 1.22: cv2.fillConvexPoly(mk, np.round(np.stack([SUV[fi][:, 0] * NT, (1 - SUV[fi][:, 1]) * NT], 1) * 4).astype(np.int32), 1, shift=2)
    mk = cv2.erode(mk, np.ones((15, 15), np.uint8)); ys, xs = np.nonzero(mk)
    # px per metre of the back panel (stripes across x) from its faces
    a2 = a3 = 0.0
    for fi in np.flatnonzero(isl == BPI):
        q = np.stack([SUV[fi][:, 0] * NT, SUV[fi][:, 1] * NT], 1); p3 = X[SF[fi]]
        a2 += 0.5 * abs((q[1] - q[0])[0] * (q[2] - q[0])[1] - (q[1] - q[0])[1] * (q[2] - q[0])[0]); a3 += 0.5 * np.linalg.norm(np.cross(p3[1] - p3[0], p3[2] - p3[0]))
    ppm = np.sqrt(a2 / a3) * 1.07
    arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(V[0, :, 0]), np.diff(V[0, :, 1])))]); arc = np.abs(arc - arc[K // 2])
    dv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(V[:, K // 2], axis=0), axis=1))])
    # own texture patch in an empty corner of the 2048 suit texture (top right); xmc_tex.py paints stripes there
    x0, y0 = 1688, 12; cy_ = [0]; ppm = min(1550.0, (2048 - x0 - 8) / arc.max(), 380 / dv[-1])
    S['collarUV'] = np.array([x0, y0, ppm, arc.max() * ppm + 4, dv[-1] * ppm + 4])
    newUV = []
    for f in newF:
        uv = []
        for vi in f:
            r_, k = divmod(vi - base, K); px_ = x0 + arc[k] * ppm; py_ = y0 + dv[r_] * ppm
            uv.append((px_ / NT, 1 - py_ / NT))
        newUV.append(np.array(uv))
    ok = float(np.mean([mk[int(min(NT - 1, (1 - u[1]) * NT)), int(min(NT - 1, u[0] * NT))] for f in newUV for u in f])); info['collar_window_found'] = bool(len(cy_))
    # replace the collar faces
    keepf = [i for i in range(len(SF)) if isl[i] not in collar]
    SF = [SF[i] for i in keepf] + newF; SUV = [SUV[i] for i in keepf] + newUV
    lab = np.concatenate([lab, np.full(nR * K, shirt)]); X = Xn
    for key in ('t_an', 'bca', 'sd', 'X0', 'Xfb'):
        if key in S and len(S[key]) == base: S[key] = np.concatenate([S[key], np.repeat(S[key][NL[:1]], nR * K, 0)])
    S['SF'] = np.array(SF, dtype=object); S['SUV'] = np.array(SUV, dtype=object); S['lab'] = lab; S['collarF'] = np.arange(len(keepf), len(SF))
    info.update(collar_new_verts=int(nR * K), collar_faces=len(newF), collar_uv_inside_frac=round(ok, 3), collar_top_z=round(float(V[:, :, 2].max()), 3), back_ppm=round(float(ppm), 1))
# xmc88: placket buttons (drawing: small cream-white buttons down the placket; top two open) - flat discs on the front panel surface,
# UV on a cream texel block xmc_tex paints at the texture's bottom-right corner (px 2032-2047)
if P.get('buttons', 0):
    T3b = np.array([(f[0], f[k], f[k + 1]) for fi, f in enumerate(SF) if lab[f[0]] == shirt for k in range(1, len(f) - 1)])
    shb = trimesh.Trimesh(X, T3b, process=False); bx = P.get('btn_x', -0.004); br = P.get('btn_r', 0.0052); nseg = 10
    zs_b = np.arange(P.get('btn_z0', 1.175), P.get('btn_z1', 0.80), -P.get('btn_dz', 0.08))
    o3 = np.stack([np.full(len(zs_b), bx), np.full(len(zs_b), -0.4), zs_b], 1); loc, ri, ti = shb.ray.intersects_location(o3, np.tile([0, 1.0, 0], (len(zs_b), 1)), multiple_hits=True)
    bV, bF = [], []; base_b = len(X); uvb = np.array([2040 / 2048, 1 - 2040 / 2048])
    for k in range(len(zs_b)):
        h = loc[ri == k]; t_ = ti[ri == k]
        if not len(h): continue
        j = np.argmin(h[:, 1]); c = h[j]; nrm = shb.face_normals[t_[j]]; nrm = nrm if nrm[1] < 0 else -nrm
        a1 = np.cross(nrm, [0, 0, 1.0]); a1 /= np.linalg.norm(a1); a2 = np.cross(nrm, a1)
        cc = c + nrm * P.get('btn_off', 0.0016); i0 = base_b + len(bV); bV.append(cc + nrm * 0.0006)
        for q in range(nseg):
            an = 2 * np.pi * q / nseg; bV.append(cc + br * (np.cos(an) * a1 + np.sin(an) * a2))
        for q in range(nseg): bF.append([i0, i0 + 1 + (q + 1) % nseg, i0 + 1 + q])
    if bV:
        bV = np.array(bV); X = np.concatenate([X, bV]); lab = np.concatenate([lab, np.full(len(bV), shirt)])
        for key in ('t_an', 'bca', 'sd', 'X0', 'Xfb'):
            if key in S and len(S[key]) == base_b: S[key] = np.concatenate([S[key], np.repeat(S[key][[int(np.argmin(np.linalg.norm(X[:base_b] - bV.mean(0), axis=1)))]], len(bV), 0)])
        # orient faces outward (along -y on the front)
        for i, f in enumerate(bF):
            pp = X[f]; nn = np.cross(pp[1] - pp[0], pp[2] - pp[0])
            if nn[1] > 0: bF[i] = f[::-1]
        SF = list(SF) + bF; SUV = list(SUV) + [np.tile(uvb, (3, 1)) for _ in bF]
        S['SF'] = np.array(SF, dtype=object); S['SUV'] = np.array(SUV, dtype=object); S['lab'] = lab
        info['buttons'] = int(len(bF) // nseg)
S['X'] = X; S['Xcrisp_info'] = np.array(str(info))
np.savez(OUT, **S); print('CRISP', info)
