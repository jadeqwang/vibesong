# Bake Max's garment textures on the MPFB suit UV layout (CC0 male_casualsuit03):
# period 0.039: calibrated so the RENDERED front chest stripe period matches the drawing's (36 mm at the solved 545 px/m; FFT of the blue-red channel, audit 12-07: 0.033 -> 28.9 mm, 0.0445 -> 43.3 mm)
#  shirt: blue (#ADB9D1) / off-white (#E4D9D4) stripes of equal width, 33 mm per pair, following each pattern piece's own
#         grain (detected from the source texture), the back yoke (back, above the yoke line) turned horizontal; buttons kept
#         from the source; the source AO multiplied in softly.
#  jeans: source denim recoloured to the drawing's mid stonewash blue; back waistband patch painted out.
# usage: xmc_tex.py SUIT.npz OUTDIR [yoke_z=1.255]
import sys, json, numpy as np, cv2
SRC = '/home/jade/.config/blender/4.5/extensions/.user/user_default/mpfb/data/clothes/male_casualsuit03/male_casualsuit03'
SUIT, OD = sys.argv[1], sys.argv[2]; P = dict(yoke_z=1.255, period=0.039, N=2048, pk_x0=0.040, pk_x1=0.150, pk_z0=1.105, pk_z1=1.240)
for kv in sys.argv[3:]: k, v = kv.split('='); P[k] = v if ',' in v else float(v)
N = int(P['N'])
S = np.load(SUIT, allow_pickle=True); X = S['X']; lab = S['lab']; SF = [[int(i) for i in f] for f in S['SF']]; SUV = [np.array(u, dtype=float) for u in S['SUV']]
shirt = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)]))
dif = cv2.resize(cv2.imread(SRC + '_diffuse.png'), (N, N)); ao = cv2.resize(cv2.imread(SRC + '_ao.png', 0), (N, N)).astype(float) / 255
def px(uv): return np.stack([uv[:, 0] * N, (1 - uv[:, 1]) * N], 1)

def raster_field(tris_uvpx, tris_vals, shape, pad=1.5):
    """xmc106: rasterise per-corner values (n,3,k) over triangles given in texel px (n,3,2) by barycentric interpolation.
    Pass 1 writes a pad-texel linear extrapolation margin (mip/bilinear padding), pass 2 the exact interiors on top, so no
    texel takes a neighbour's value and shared edges interpolate identically from both sides (clean continuous stripes)."""
    H, W = shape; k = tris_vals.shape[2]; out = np.full((H, W, k), np.nan, np.float64); hit = np.zeros((H, W), bool)
    for strict in (False, True):
        for q, v in zip(tris_uvpx, tris_vals):
            x0, y0 = np.floor(q.min(0) - pad).astype(int); x1, y1 = np.ceil(q.max(0) + pad).astype(int)
            x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
            if x1 < x0 or y1 < y0: continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            T = np.array([[q[0, 0] - q[2, 0], q[1, 0] - q[2, 0]], [q[0, 1] - q[2, 1], q[1, 1] - q[2, 1]]]); dt = np.linalg.det(T)
            if abs(dt) < 1e-9: continue
            Ti = np.linalg.inv(T); dx = xs - q[2, 0]; dy = ys - q[2, 1]
            l0 = Ti[0, 0] * dx + Ti[0, 1] * dy; l1 = Ti[1, 0] * dx + Ti[1, 1] * dy; l2 = 1 - l0 - l1
            if strict: m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
            else:
                # inside or within pad px of the triangle (edge distance in px ~ barycentric * altitude)
                alt = np.array([abs(dt) / max(np.linalg.norm(q[(i + 1) % 3] - q[(i + 2) % 3]), 1e-9) for i in range(3)])
                m = (l0 * alt[0] >= -pad) & (l1 * alt[1] >= -pad) & (l2 * alt[2] >= -pad) & ~hit[y0:y1 + 1, x0:x1 + 1]
            if not m.any(): continue
            val = l0[..., None] * v[0] + l1[..., None] * v[1] + l2[..., None] * v[2]
            sub = out[y0:y1 + 1, x0:x1 + 1]; sub[m] = val[m]
            if strict: hit[y0:y1 + 1, x0:x1 + 1] |= m
    return out, hit
# islands = connected components of the rasterised UV layout (per garment)
isl = -np.ones(len(SF), int); CF = set(S['collarF'].tolist()) if 'collarF' in S else set()
for gid in (shirt, 1 - shirt):
    mm = np.zeros((N, N), np.uint8)
    fl = [fi for fi, f in enumerate(SF) if lab[f[0]] == gid and fi not in CF]
    for fi in fl: cv2.fillConvexPoly(mm, np.round(px(SUV[fi]) * 4).astype(np.int32), 255, shift=2)
    nl, cc = cv2.connectedComponents(cv2.dilate(mm, np.ones((3, 3), np.uint8)))
    for fi in fl:
        q = px(SUV[fi]).mean(0).astype(int); isl[fi] = gid * 10000 + cc[min(q[1], N - 1), min(q[0], N - 1)]
if CF: isl[list(CF)] = -5
isl[[fi for fi in range(len(SF)) if abs(SUV[fi][:, 0].mean() - 2040 / 2048) < 1e-4 and abs(SUV[fi][:, 1].mean() - (1 - 2040 / 2048)) < 1e-4]] = -6   # xmc88 buttons: own texel block
# round 3c: the MakeHuman shirt UV joins sleeve and body panels in one island, so one grain per island put horizontal stripes
# on the upper sleeves; split each island at the armhole (T-space |x| > slx = sleeve) and give each part its own grain
SLX = float(P.get('slx', 0.20))
fcx = np.array([np.abs(X[f, 0]).mean() for f in SF])
def _thf(fi):   # desired across-stripe UV angle of one face (stripes along the arm on sleeves, vertical elsewhere)
    q = px(SUV[fi]); p3 = X[SF[fi]]; Q = np.stack([q[1] - q[0], q[2] - q[0]], 1)
    if abs(np.linalg.det(Q)) < 1e-6: return np.nan
    J = np.stack([p3[1] - p3[0], p3[2] - p3[0]], 1) @ np.linalg.inv(Q)
    u = np.linalg.pinv(J) @ (np.array([1.0, 0, 0]) if fcx[fi] > SLX else np.array([0, 0, 1.0]))
    return np.arctan2(u[1], u[0]) + np.pi / 2
thf = np.array([_thf(fi) if isl[fi] >= 0 else np.nan for fi in range(len(SF))])
# smooth the desired grain over face neighbours (doubled-angle vectors, within one UV island) before binning: shoulder-top
# faces (near-horizontal) have an ill-defined target and made a patchwork of bins
from scipy.sparse import coo_matrix as _coo
_fv = [(fi, v) for fi, f in enumerate(SF) for v in f]
_A = _coo((np.ones(len(_fv)), ([a for a, _ in _fv], [b for _, b in _fv])), shape=(len(SF), len(X))).tocsr(); _A = (_A @ _A.T).tocsr()
_A = _A.multiply(isl[:, None] == isl[None, :]) if False else _A
_r, _c = _A.nonzero(); _keep = isl[_r] == isl[_c]; _A = _coo((np.ones(_keep.sum()), (_r[_keep], _c[_keep])), shape=(len(SF), len(SF))).tocsr()
_fn = np.array([np.cross(X[f[1]] - X[f[0]], X[f[2]] - X[f[0]]) for f in SF]); _fn /= np.maximum(np.linalg.norm(_fn, axis=1, keepdims=True), 1e-12)
_w = np.where(np.isnan(thf), 0, np.where(fcx > SLX, 1.0, np.clip(1 - np.abs(_fn[:, 2]), 0.05, 1)))
_v = np.stack([np.cos(2 * np.nan_to_num(thf)), np.sin(2 * np.nan_to_num(thf))], 1) * _w[:, None]
for _ in range(int(P.get('grain_smooth', 8))): _v = 0.5 * _v + 0.5 * (_A @ _v) / np.maximum(np.asarray(_A.sum(1)), 1)
thf = np.where(np.isnan(thf), np.nan, 0.5 * np.arctan2(_v[:, 1], _v[:, 0]))
tb = np.where(np.isnan(thf), 0, np.round(((thf % np.pi) / np.pi) * 4) % 4).astype(int)
if P.get('stripe_vtx', 0) > 0: tb[:] = 0      # xmc106: sleeves come from the vertex field -> one straight grain per torso island (the 45-deg bins made the shoulder patchwork)     # 45 deg bins of the grain (mod 180)
isl = np.where(isl >= 0, isl * 10 + tb, isl)
out = dif.copy(); info = {}
# round 3c: cream warmed to the drawing (body_turn front chest cream BGR 220/225/236, R-B 16; the viewer lights the front ~1.16x
# and clipped the old #E4D9D4 to near-white): white BGR 198/205/218 (R-B 20), blue a touch darker so stripe contrast holds
B = np.array([float(v) for v in str(P.get('blue', '194,173,161')).split(',')]); Wc = np.array([float(v) for v in str(P.get('cream', '190,195,206')).split(',')])   # BGR
gray = cv2.cvtColor(dif, cv2.COLOR_BGR2GRAY).astype(float)
for I in np.unique(isl):
    if I < 0: continue
    fs = np.flatnonzero(isl == I)
    if lab[SF[fs[0]][0]] != shirt: continue
    m = np.zeros((N, N), np.uint8)
    for fi in fs: cv2.fillConvexPoly(m, np.round(px(SUV[fi]) * 4).astype(np.int32), 255, shift=2)
    m = cv2.dilate(m, np.ones((11, 11), np.uint8)) > 0
    # px per metre of this island (UV area vs 3D area)
    a2 = a3 = 0.0
    for fi in fs:
        q = px(SUV[fi]); p = X[SF[fi]]
        c2 = lambda a, b: a[0] * b[1] - a[1] * b[0]
        a2 += 0.5 * abs(c2(q[1] - q[0], q[2] - q[0])) + 0.5 * abs(c2(q[2] - q[0], q[3] - q[0]))
        a3 += 0.5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) + 0.5 * np.linalg.norm(np.cross(p[2] - p[0], p[3] - p[0]))
    # grain: dominant gradient direction of the source stripes inside the island (structure tensor)
    gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3); gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    jxx, jyy, jxy = (gx * gx)[m].sum(), (gy * gy)[m].sum(), (gx * gy)[m].sum()
    th = 0.5 * np.arctan2(2 * jxy, jxx - jyy)          # gradient direction = across the stripes
    if P.get('grain3d', 1) > 0:
        # round 3c: grain from 3D instead (the source-texture tensor flipped on the upper sleeve after the cuff rework):
        # stripes run along the arm on sleeves (T-space x), vertical (z) elsewhere; th = UV direction across the stripes
        cen3_ = np.array([X[SF[fi]].mean(0) for fi in fs]); tgt = np.array([1.0, 0, 0]) if np.abs(cen3_[:, 0]).mean() > 0.22 else np.array([0, 0, 1.0])
        acc = np.zeros(2)
        for fi in fs:
            if P.get('stripe_vtx', 0) > 0 and fcx[fi] > P.get('slx3', 0.155): continue   # grain from the torso part of the island only
            q = px(SUV[fi]); p3 = X[SF[fi]]
            Q = np.stack([q[1] - q[0], q[2] - q[0]], 1)
            if abs(np.linalg.det(Q)) < 1e-6: continue
            J = np.stack([p3[1] - p3[0], p3[2] - p3[0]], 1) @ np.linalg.inv(Q)       # 3D per UV px
            u = np.linalg.pinv(J) @ tgt; n_ = np.linalg.norm(u)
            if n_ < 1e-9: continue
            u = u / n_; T2 = np.outer(u, u) * abs(np.linalg.det(Q)); acc += [T2[0, 0] - T2[1, 1], 2 * T2[0, 1]]
        if np.linalg.norm(acc) > 0: th = 0.5 * np.arctan2(acc[1], acc[0]) + np.pi / 2
    # px per metre ALONG the stripe-normal direction (UV layouts are anisotropic; the area-average was ~35 % off)
    def ppm_dir(dv):
        L = []; Wt = []
        for fi in fs:
            q = px(SUV[fi]); p3 = X[SF[fi]]
            for a, b, c_ in ((0, 1, 2), (0, 2, 3)):
                Q = np.stack([q[b] - q[a], q[c_] - q[a]], 1)
                if abs(np.linalg.det(Q)) < 1e-6: continue
                J = np.stack([p3[b] - p3[a], p3[c_] - p3[a]], 1) @ np.linalg.inv(Q)
                L.append(np.linalg.norm(J @ dv)); Wt.append(abs(np.linalg.det(Q)))
        L = np.array(L); o = np.argsort(L); cw = np.cumsum(np.array(Wt)[o]); return 1.0 / L[o][np.searchsorted(cw, cw[-1] / 2)]
    ppm = ppm_dir(np.array([np.cos(th), np.sin(th)])); per = P['period'] * ppm
    per_y = P['period'] * ppm_dir(np.array([-np.sin(th), np.cos(th)]))
    yy, xx = np.nonzero(m)
    s = (xx * np.cos(th) + yy * np.sin(th)) / per
    # yoke: faces of this island on the back above yoke_z -> horizontal stripes (phase from height)
    fy = np.zeros((N, N), np.uint8)
    cen3 = np.array([X[SF[fi]].mean(0) for fi in fs]); is_back = cen3[:, 1].mean() > 0.02 and np.abs(cen3[:, 0]).mean() < 0.12 and len(fs) > 30   # the back panel only
    for fi in fs:
        c = X[SF[fi]].mean(0)
        if is_back and c[2] > P['yoke_z'] and c[1] > 0.0: cv2.fillConvexPoly(fy, np.round(px(SUV[fi]) * 4).astype(np.int32), 255, shift=2)   # back side only (the back panel wraps forward over the shoulder)
    # for yoke texels: stripe coordinate = height, approximated in texture space by the direction perpendicular to the grain
    sy = (-xx * np.sin(th) + yy * np.cos(th)) / per_y
    isy = fy[yy, xx] > 0
    s = np.where(isy, sy, s)
    t = (s % 1.0); edge = 0.06                           # soft stripe edges
    wgt = np.clip((np.abs(t - 0.5) - 0.25) / edge + 0.5, 0, 1)   # 1 = blue half, 0 = white half
    col = wgt[:, None] * B + (1 - wgt[:, None]) * Wc
    weave = 1 + 0.025 * np.sin(xx * 2.1) * np.sin(yy * 1.7)
    aok = 0.0 if len(fs) < 100 else 1.0                 # collar islands: the source AO there is the old flat-collar shadow
    col = col * (1 - aok * 0.15 * (1 - ao[yy, xx]))[:, None] * weave[:, None]
    # keep the source buttons: small bright round blobs on the dark source stripes
    out[yy, xx] = np.clip(col, 0, 255).astype(np.uint8)
    info[int(I)] = dict(faces=int(len(fs)), ppm=round(float(ppm), 1), period_px=round(float(per), 1), grain_deg=round(float(np.degrees(th)), 1), yoke_texels=int(isy.sum()))
# collar patch (garm/xmc_crisp.py collarUV): vertical stripes across the collar band
if 'collarUV' in S:
    cx0, cy0, cppm, cw, ch = S['collarUV']; xs_ = np.arange(int(cx0) - 4, min(int(cx0 + cw) + 4, N)); ys_ = np.arange(int(cy0) - 4, int(cy0 + ch) + 4)
    XX, YY = np.meshgrid(xs_, ys_); t = ((XX - cx0) / (P['period'] * cppm)) % 1.0
    wgt = np.clip((np.abs(t - 0.5) - 0.25) / 0.06 + 0.5, 0, 1)[..., None]
    if P.get('collar_along', 0) > 0 and 'collar_grid' in S:
        # xmc106: stripes ALONG the collar (drawing: horizontal across the back of the collar, running down the points), from
        # the 3D distance d down each column measured from the leaf root (roll line): leaf starts on a cream stripe, the band
        # strip above the leaf root is blue; a thin dark line marks the leaf's top edge (drawing's line under the band)
        cb, cnR, cK, cnb = [int(v) for v in S['collar_grid']]; CV = X[cb:cb + cnR * cK].reshape(cnR, cK, 3)
        dcol = np.concatenate([np.zeros((1, cK)), np.cumsum(np.linalg.norm(np.diff(CV, axis=0), axis=2), axis=0)]); dcol = dcol - dcol[cnb]
        dv_ = dcol.ravel(); cfl = sorted(CF); tq = []; tv = []
        for fi in cfl:
            f = SF[fi]; q = px(SUV[fi]); vv_ = dv_[np.array(f) - cb]
            for a, b, c_ in ((0, 1, 2), (0, 2, 3)) if len(f) == 4 else ((0, 1, 2),):
                tq.append(q[[a, b, c_]]); tv.append(vv_[[a, b, c_]][:, None])
        fld, _ = raster_field(np.array(tq), np.array(tv), (N, N), pad=3)
        dd = fld[YY, XX, 0]; okd = ~np.isnan(dd); dd = np.nan_to_num(dd)
        ph = float(P.get('collar_phase', 0.25)); t = np.where(dd >= 0, (dd / P['period'] + ph) % 1.0, (dd / P['period']) % 1.0)
        wgt = np.clip((np.abs(t - 0.5) - 0.25) / 0.06 + 0.5, 0, 1)
        lw = float(P.get('collar_root_mm', 0.8)) * 1e-3; wgt = np.where(okd, wgt, 0)[..., None]
        out[YY, XX] = np.clip(wgt * B + (1 - wgt) * Wc, 0, 255).astype(np.uint8)
        rl = np.clip(1 - np.abs(dd) / max(lw, 1e-6), 0, 1) * okd * float(P.get('collar_root_k', 0.45))
        out[YY, XX] = np.clip(out[YY, XX] * (1 - rl[..., None]), 0, 255).astype(np.uint8)
    else:
        out[YY, XX] = np.clip(wgt * B + (1 - wgt) * Wc, 0, 255).astype(np.uint8)
    # xmc88: thin shade line under the leaf edge (drawing: clear collar outline from the nape down to each point)
    em = float(P.get('collar_edge_mm', 0)); 
    if em > 0:
        dpx = (cy0 + ch - 4) - YY; sh = 1 - float(P.get('collar_edge_k', 0.3)) * np.clip(1 - dpx / (em * 1e-3 * cppm), 0, 1)
        if P.get('collar_edge_mask', 0) > 0 and CF:
            # xmc101 (real collar R*: v = 3D distance down each column, so the leaf's outer edge is not one texel row):
            # shade by distance to the rasterised collar island boundary (leaf outer edge + point edges; band bottom is under the leaf)
            cm = np.zeros((N, N), np.uint8)
            for fi in CF: cv2.fillConvexPoly(cm, np.round(px(SUV[fi]) * 4).astype(np.int32), 255, shift=2)
            c0 = int(round(cx0)); cm[:, c0 - 24:c0] = cm[:, c0:c0 + 24][:, ::-1]   # u = |arc from back centre|: mirror so the back centre is not an edge
            dt = cv2.distanceTransform(cm, cv2.DIST_L2, 5)[YY, XX]
            sh = 1 - float(P.get('collar_edge_k', 0.3)) * np.clip(1 - dt / (em * 1e-3 * cppm), 0, 1)
        out[YY, XX] = np.clip(out[YY, XX] * sh[..., None], 0, 255).astype(np.uint8)
# xmc88: button texel block (garm/xmc_crisp.py buttons=1 maps button discs to px 2040,2040)
out[2032:2048, 2032:2048] = np.array([int(c) for c in str(P.get('button_bgr', '214,224,232')).split(',')], np.uint8)
# round 3c stripe3d: stripes from the 3D surface instead of per-UV-island grain (the MakeHuman shirt joins sleeve + body
# panels in one UV island; per-island / per-bin grain left horizontal patches on the shoulders). Every shirt texel gets its
# T-space position; torso: stripe coordinate = arclength around the vertical body axis (r * theta, ~x on the front/back),
# back yoke (z > yoke_z, back side): height; sleeves (|x| > slx): arclength around the arm axis (stripes along the arm).
if P.get('stripe3d', 0) > 0 or P.get('stripe3d_sleeve', 0) > 0:   # xmc98: stripe3d_sleeve = 3D stripes on the sleeves only (fixes the sleeve-cap chevron patchwork)   # OFF: the shirt UVs overlap (mirrored pieces) so texel -> 3D is ambiguous; tested xmc63, blotchy
    pos3 = np.zeros((N, N, 3), np.float32); hit3 = np.zeros((N, N), bool); ao3 = np.ones((N, N), np.float32)
    for fi, f in enumerate(SF):
        if lab[f[0]] != shirt or isl[fi] < 0: continue
        if np.abs(X[f, 0]).mean() > P.get('cuffx3', 9): continue   # cuff tube faces reuse sleeve UVs (overlap -> jagged stripes)
        q = px(SUV[fi]); p3 = X[f]
        for a, b, c_ in ((0, 1, 2), (0, 2, 3)) if len(f) == 4 else ((0, 1, 2),):
            Q = np.stack([q[b] - q[a], q[c_] - q[a]], 1)
            if abs(np.linalg.det(Q)) < 1e-6: continue
            Jm = np.stack([p3[b] - p3[a], p3[c_] - p3[a]], 1) @ np.linalg.inv(Q)
            mm = np.zeros((N, N), np.uint8); cv2.fillConvexPoly(mm, np.round(np.stack([q[a], q[b], q[c_]]) * 4).astype(np.int32), 1, shift=2)
            mm = cv2.dilate(mm, np.ones((3, 3), np.uint8))
            yy2, xx2 = np.nonzero(mm); pos3[yy2, xx2] = (p3[a] + (np.stack([xx2, yy2], 1) - q[a]) @ Jm.T); hit3[yy2, xx2] = True
    yy3, xx3 = np.nonzero(hit3); Pp = pos3[yy3, xx3].astype(float)
    sv_ = (lab == shirt); ybar_ = X[sv_ & (np.abs(X[:, 0]) < 0.2), 1].mean()
    sc = np.zeros(len(Pp)); sl_ = np.abs(Pp[:, 0]) > P.get('slx3', P.get('slx', 0.25))
    if 'slz3' in P: sl_ &= (Pp[:, 2] > P['slz3']) | (np.abs(Pp[:, 0]) > 0.21)   # cap: only above the armpit
    tor = ~sl_; r_ = np.hypot(Pp[tor, 0], Pp[tor, 1] - ybar_); th_ = np.arctan2(Pp[tor, 0], -(Pp[tor, 1] - ybar_))
    sc[tor] = th_ * np.clip(r_, 0.08, 0.2)
    yk = tor & (Pp[:, 2] > P['yoke_z']) & (Pp[:, 1] > ybar_ + 0.02)
    sc[yk] = Pp[yk, 2]
    for sg in (1, -1):
        m_ = sl_ & (np.sign(Pp[:, 0]) == sg)
        if m_.sum() < 10: continue
        xs_ = np.abs(Pp[m_, 0]); A_ = np.c_[xs_, np.ones(len(xs_))]
        cy_ = np.linalg.lstsq(A_, Pp[m_, 1], rcond=None)[0]; cz_ = np.linalg.lstsq(A_, Pp[m_, 2], rcond=None)[0]
        dy = Pp[m_, 1] - A_ @ cy_; dz = Pp[m_, 2] - A_ @ cz_
        sc[m_] = (np.arctan2(dy, dz) if P.get('stripe3d_sleeve', 0) > 0 else np.arctan2(dz, dy)) * np.clip(np.hypot(dy, dz), 0.03, 0.08) * (1 if P.get('stripe3d_sleeve', 0) > 0 else sg)   # sleeve-only mode: mirror-symmetric phase (L/R sleeves share UV texels)
    t3 = (sc / P['period']) % 1.0; edge3 = 0.06
    w3 = np.clip((np.abs(t3 - 0.5) - 0.25) / edge3 + 0.5, 0, 1)
    col3 = w3[:, None] * B + (1 - w3[:, None]) * Wc
    weave3 = 1 + 0.025 * np.sin(xx3 * 2.1) * np.sin(yy3 * 1.7)
    col3 = col3 * (1 - 0.15 * (1 - ao[yy3, xx3]))[:, None] * weave3[:, None]
    keepbtn = (gray[yy3, xx3] - cv2.GaussianBlur(gray, (0, 0), 6)[yy3, xx3]) > 45     # source buttons stay
    if not P.get('stripe3d', 0) > 0: keepbtn = keepbtn | ~sl_
    out[yy3[~keepbtn], xx3[~keepbtn]] = np.clip(col3[~keepbtn], 0, 255).astype(np.uint8)
    stripe3d_n = int(len(Pp))
# xmc106 stripe_vtx: stripes from a per-vertex 3D stripe field interpolated across each UV triangle (raster_field), not from a
# per-texel 3D lookup (which tore: L/R pieces share texels, dilated triangles overwrote each other -> zigzag stripe edges on the
# shoulders/sleeve tops). Fields are mirror-symmetric (|x|) and averaged over vertices sharing a UV, so shared texels agree.
# torso: arc round the body axis; sleeves: arc round the fitted arm axis; per texel the field of the side of the smooth
# armhole line (w = 0.5 iso-line) wins -> a crisp seam instead of torn stripes. Cuff tubes (|x| > cuffx3) reuse sleeve UVs: skipped.
if P.get('stripe_vtx', 0) > 0:
    sv_ = (lab == shirt); ybar_ = X[sv_ & (np.abs(X[:, 0]) < 0.2), 1].mean()
    fsel = [fi for fi, f in enumerate(SF) if lab[f[0]] == shirt and isl[fi] >= 0 and np.abs(X[f, 0]).mean() <= P.get('cuffx3', 9)]
    vids = sorted({v for fi in fsel for v in SF[fi]}); Pv = X[vids].astype(float); ax_ = np.abs(Pv[:, 0])
    slx_, slz_, wd = P.get('slx3', 0.155), P.get('slz3', 1.20), P.get('seam_w', 0.012)
    smf = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    wv = smf((ax_ - slx_) / wd + 0.5) * np.maximum(smf((Pv[:, 2] - slz_) / wd + 0.5), smf((ax_ - 0.21) / wd + 0.5))
    rt = np.hypot(ax_, Pv[:, 1] - ybar_); st_ = np.arctan2(ax_, -(Pv[:, 1] - ybar_)) * np.clip(rt, 0.08, 0.2)
    ang = np.zeros(len(Pv)); rr = np.zeros(len(Pv)); slm = ax_ > slx_ - 0.03
    for sg in (1, -1):
        m_ = (np.sign(Pv[:, 0]) == sg) & slm
        mf = m_ & (ax_ > slx_ + 0.02)
        if mf.sum() < 10: continue
        A_ = np.c_[ax_[mf], np.ones(mf.sum())]; cy_ = np.linalg.lstsq(A_, Pv[mf, 1], rcond=None)[0]; cz_ = np.linalg.lstsq(A_, Pv[mf, 2], rcond=None)[0]
        A2 = np.c_[ax_[m_], np.ones(m_.sum())]; dy = Pv[m_, 1] - A2 @ cy_; dz = Pv[m_, 2] - A2 @ cz_
        ang[m_] = np.arctan2(dy, dz); rr[m_] = np.clip(np.hypot(dy, dz), 0.03, 0.08)
    vix = {v: i for i, v in enumerate(vids)}
    # average over vertices that share a UV (mirrored L/R pieces): angle via unit vectors
    from collections import defaultdict as _dd
    grp = _dd(list)
    for fi in fsel:
        for v, uv in zip(SF[fi], SUV[fi]): grp[(round(float(uv[0]), 5), round(float(uv[1]), 5))].append(vix[v])
    key_val = {}
    for k_, idx in grp.items():
        idx = np.unique(idx); c_ = np.cos(ang[idx]).mean(); s_ = np.sin(ang[idx]).mean()
        key_val[k_] = (st_[idx].mean(), np.arctan2(s_, c_), rr[idx].mean(), wv[idx].mean())
    tq = []; tv = []
    for fi in fsel:
        f = SF[fi]; q = px(SUV[fi]); vals = np.array([key_val[(round(float(uv[0]), 5), round(float(uv[1]), 5))] for uv in SUV[fi]])
        for a, b, c_ in ((0, 1, 2), (0, 2, 3)) if len(f) == 4 else ((0, 1, 2),):
            vv3 = vals[[a, b, c_]].copy(); a0 = vv3[0, 1]
            vv3[:, 1] = a0 + (vv3[:, 1] - a0 + np.pi) % (2 * np.pi) - np.pi          # unwrap the arm angle within the triangle
            vv3 = np.c_[vv3[:, 0], vv3[:, 1] * vv3[:, 2], vv3[:, 3]]                 # torso s, sleeve s, seam weight
            tq.append(q[[a, b, c_]]); tv.append(vv3)
    fld, hitv = raster_field(np.array(tq), np.array(tv), (N, N), pad=2)
    okv = ~np.isnan(fld[..., 0]); yy3, xx3 = np.nonzero(okv); F3 = fld[yy3, xx3]
    slv = F3[:, 2] > 0.5                       # torso texels keep the per-island grain stripes (r*theta round the body swirls on the back)
    yy3, xx3, F3 = yy3[slv], xx3[slv], F3[slv]; sc = F3[:, 1]
    t3 = (sc / P['period']) % 1.0
    w3 = np.clip((np.abs(t3 - 0.5) - 0.25) / 0.06 + 0.5, 0, 1)
    col3 = w3[:, None] * B + (1 - w3[:, None]) * Wc
    weave3 = 1 + 0.025 * np.sin(xx3 * 2.1) * np.sin(yy3 * 1.7)
    col3 = col3 * (1 - 0.15 * (1 - ao[yy3, xx3]))[:, None] * weave3[:, None]
    out[yy3, xx3] = np.clip(col3, 0, 255).astype(np.uint8)
    stripe_vtx_n = int(len(yy3))
# xmc112 stripe_drop=1 (Astra ab2/ab3 idea, see ASTRA_BODY_REPORT round 2 "Shirt sides"): ONE continuous stripe field over torso AND
# sleeves. Sleeve verts are rotated about the shoulder pivot (drop_px, drop_pz) from the T-proxy's horizontal arm down to a hanging
# arm (drop_deg below horizontal), ramped across the cap; then phase = |x'| + lateral * front-depth (stripes wrap round the flank
# and the arm tube instead of a separate arm-angle field whose axis broke down at the cap = the torn shoulder stripes).
# Torso keeps vertical stripes from |x| (placket stripe centred), sleeves get lengthwise grain, the cap flows continuously.
if P.get('stripe_drop', 0) > 0:
    smf_ = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    sv2 = (lab == shirt); yb2 = X[sv2 & (np.abs(X[:, 0]) < 0.2), 1].mean() + P.get('drop_yc', 0.0)
    fsel2 = [fi for fi, f in enumerate(SF) if lab[f[0]] == shirt and isl[fi] >= 0 and fi not in CF and np.abs(X[f, 0]).mean() <= P.get('cuffx3', 9)]
    vid2 = sorted({v for fi in fsel2 for v in SF[fi]}); Q = X[vid2].astype(float); axq = np.abs(Q[:, 0])
    px0, pz0 = P.get('drop_px', 0.165), P.get('drop_pz', 1.245); th = -np.radians(P.get('drop_deg', 78))
    b = smf_((axq - P.get('drop_x0', 0.14)) / P.get('drop_w', 0.08)) * np.maximum(smf_((Q[:, 2] - P.get('drop_z0', 1.16)) / 0.05), smf_((axq - 0.21) / 0.02))
    dx, dz = axq - px0, Q[:, 2] - pz0; ct, st = np.cos(th * b), np.sin(th * b)
    xr = px0 + ct * dx - st * dz
    lat = smf_((xr - P.get('lat_x0', 0.146)) / P.get('lat_w', 0.061)) * P.get('lat_k', 0.79)
    fq = -(Q[:, 1] - yb2)
    s2 = xr + lat * fq + P.get('drop_phase', 0.0) * P['period']
    if P.get('drop_arc', 0) > 0:
        # xmc113: on the sleeve a linear projection has two dead spots round the tube (wide blue/white blobs); use arc length round
        # the DROPPED arm axis instead (wrap seam on the inner side, facing the body), blended in with the same cap ramp b.
        zr = pz0 + st * dx + ct * dz; be = np.radians(90 - P.get('drop_deg', 78))
        ya = Q[axq > 0.25, 1].mean(); a_ = np.array([np.sin(be), 0, -np.cos(be)]); e_ = np.array([np.cos(be), 0, np.sin(be)])
        V_ = np.c_[xr - px0, Q[:, 1] - ya, zr - pz0]; V_ = V_ - np.outer(V_ @ a_, a_)
        angq = np.arctan2(-V_[:, 1], V_ @ e_)
        s_arm = px0 + P.get('arc_r', 0.05) * (1 + angq) + P.get('arc_off', 0.0)
        s2 = (1 - b) * s2 + b * s_arm
    v2i = {v: i for i, v in enumerate(vid2)}
    from collections import defaultdict as _dd2
    grp2 = _dd2(list)
    for fi in fsel2:
        for v, uv in zip(SF[fi], SUV[fi]): grp2[(round(float(uv[0]), 5), round(float(uv[1]), 5))].append(v2i[v])
    kv2 = {k_: s2[np.unique(ix)].mean() for k_, ix in grp2.items()}
    # xmc114 drop_sleeve_only=1: paint only sleeve texels (seam weight as stripe_vtx: armhole line at slx3 / slz3); torso keeps its grain (j113)
    wd2 = P.get('seam_w', 0.012); wv2 = smf_((axq - P.get('slx3', 0.155)) / wd2 + 0.5) * np.maximum(smf_((Q[:, 2] - P.get('slz3', 1.20)) / wd2 + 0.5), smf_((axq - 0.21) / wd2 + 0.5))
    kw2 = {k_: wv2[np.unique(ix)].mean() for k_, ix in grp2.items()}
    tq2 = []; tv2 = []
    for fi in fsel2:
        f = SF[fi]; q = px(SUV[fi]); vals = np.array([kv2[(round(float(uv[0]), 5), round(float(uv[1]), 5))] for uv in SUV[fi]])
        wvk = np.array([kw2[(round(float(uv[0]), 5), round(float(uv[1]), 5))] for uv in SUV[fi]])
        for a, b_, c_ in ((0, 1, 2), (0, 2, 3)) if len(f) == 4 else ((0, 1, 2),):
            tq2.append(q[[a, b_, c_]]); tv2.append(np.c_[vals[[a, b_, c_]], wvk[[a, b_, c_]]])
    fl2, _ = raster_field(np.array(tq2), np.array(tv2), (N, N), pad=2)
    okf = ~np.isnan(fl2[..., 0])
    if P.get('drop_sleeve_only', 0) > 0: okf &= np.nan_to_num(fl2[..., 1]) > 0.5
    yy4, xx4 = np.nonzero(okf); sc4 = fl2[yy4, xx4, 0]
    t4 = (sc4 / P['period']) % 1.0
    w4 = np.clip((np.abs(t4 - 0.5) - 0.25) / 0.06 + 0.5, 0, 1)
    col4 = w4[:, None] * B + (1 - w4[:, None]) * Wc
    col4 = col4 * (1 - 0.15 * (1 - ao[yy4, xx4]))[:, None] * (1 + 0.025 * np.sin(xx4 * 2.1) * np.sin(yy4 * 1.7))[:, None]
    out[yy4, xx4] = np.clip(col4, 0, 255).astype(np.uint8)
    print('STRIPE_DROP texels', len(yy4), 'faces', len(fsel2))
# chest pocket on the wearer's left (+x) front: texel -> 3D position map, pocket box in 3D; stripes inside run on, shifted
# a quarter period (a real patch pocket rarely matches), soft shadow under its bottom / outer edges, top hem band + gold topstitch
pos = np.zeros((N, N, 3), np.float32); hit = np.zeros((N, N), bool)
for fi, f in enumerate(SF):
    if lab[f[0]] != shirt: continue
    c3 = X[f].mean(0)
    if not (c3[1] < 0 and 0.0 < c3[0] < 0.2 and 1.05 < c3[2] < 1.30): continue
    q = px(SUV[fi]); p3 = X[f]
    for a, b, c_ in ((0, 1, 2), (0, 2, 3)):
        Q = np.stack([q[b] - q[a], q[c_] - q[a]], 1)
        if abs(np.linalg.det(Q)) < 1e-6: continue
        Jm = np.stack([p3[b] - p3[a], p3[c_] - p3[a]], 1) @ np.linalg.inv(Q)
        mm = np.zeros((N, N), np.uint8); cv2.fillConvexPoly(mm, np.round(np.stack([q[a], q[b], q[c_]]) * 4).astype(np.int32), 1, shift=2)
        yy2, xx2 = np.nonzero(mm); pos[yy2, xx2] = (p3[a] + (np.stack([xx2, yy2], 1) - q[a]) @ Jm.T); hit[yy2, xx2] = True
px3, pz3 = pos[..., 0], pos[..., 2]
pk = hit & (px3 > P['pk_x0']) & (px3 < P['pk_x1']) & (pz3 > P['pk_z0']) & (pz3 < P['pk_z1'])
if pk.any():
    # shift stripes inside: copy the texture from a quarter period sideways (in texture x; front panel grain ~vertical)
    sh = int(round(0.25 * info[min(info, key=lambda k: abs(info[k]['grain_deg']))]['period_px']))
    shifted = np.roll(out, sh, axis=1); out[pk] = shifted[pk]
    def band(cond): return hit & cond
    e = 0.0025; dark = np.array([0.93, 0.93, 0.94])   # j2: the grey box outline read as a drawn box
    edge = band((np.abs(px3 - P['pk_x0']) < e) | (np.abs(px3 - P['pk_x1']) < e) | (np.abs(pz3 - P['pk_z0']) < e)) & (pz3 > P['pk_z0'] - e) & (pz3 < P['pk_z1']) & (px3 > P['pk_x0'] - e) & (px3 < P['pk_x1'] + e)
    out[edge] = (out[edge] * dark).astype(np.uint8)
    hem = pk & (pz3 > P['pk_z1'] - 0.018); out[hem] = (out[hem] * 0.95).astype(np.uint8)
    gold = np.array([70, 150, 196.])                      # BGR topstitch
    st = pk & ((np.abs(pz3 - (P['pk_z1'] - 0.016)) < 0.0012) | ((np.abs(px3 - P['pk_x0'] - 0.004) < 0.0011) | (np.abs(px3 - P['pk_x1'] + 0.004) < 0.0011) | (np.abs(pz3 - P['pk_z0'] - 0.004) < 0.0011)))
    st &= (np.sin((px3 + pz3) * 2 * np.pi / 0.006) > -0.2)
    out[st] = (0.5 * out[st] + 0.5 * gold).astype(np.uint8)
info['pocket_texels'] = int(pk.sum())
# buttons: source texels much brighter than their neighbourhood in the shirt islands
br = gray - cv2.GaussianBlur(gray, (0, 0), 6)
btn = (br > 45) & (gray > 150)
btn = cv2.morphologyEx(btn.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, labm, st, cen = cv2.connectedComponentsWithStats(btn)
nb = 0
for i in range(1, n):
    if 30 < st[i, 4] < 900 and 0.6 < st[i, 2] / max(st[i, 3], 1) < 1.6:
        cx, cy = cen[i]; r = 0.5 * max(st[i, 2], st[i, 3])
        cv2.circle(out, (int(cx), int(cy)), int(r + 2), (150, 150, 155), -1, cv2.LINE_AA)
        cv2.circle(out, (int(cx), int(cy)), int(r), (228, 232, 236), -1, cv2.LINE_AA); nb += 1
# jeans recolour (luminance-preserving map to the drawing's denim)
jm = np.zeros((N, N), np.uint8)
for fi, f in enumerate(SF):
    if lab[f[0]] != shirt: cv2.fillConvexPoly(jm, np.round(px(SUV[fi]) * 4).astype(np.int32), 255, shift=2)
jm = cv2.dilate(jm, np.ones((7, 7), np.uint8)) > 0
_g = gray.copy()
if float(P.get('jeans_lo_k', 0)) > 0:   # xmc98: flatten the source's low-frequency fade patches (judges: blotchy light thighs); keep fine denim texture
    _m = jm.astype(np.float64); _sg = float(P.get('jeans_lo_sig', 30))
    _lb = cv2.GaussianBlur(gray * _m, (0, 0), _sg) / np.maximum(cv2.GaussianBlur(_m, (0, 0), _sg), 1e-3)
    _g = np.where(jm, gray - float(P['jeans_lo_k']) * (_lb - np.median(gray[jm])), gray)
L = _g[jm] / 255.0
tgt_dark = np.array([112, 80, 50.]); tgt_light = np.array([186, 155, 120.])   # BGR denim shadow / faded; round 3c muted to body_turn's mid-wash (thigh p10/50/90 BGR 109/81/52, 135/102/72, 159/128/101)
lo, hi = np.percentile(L, 3), np.percentile(L, 97); tt = np.clip((L - lo) / (hi - lo), 0, 1)[:, None]
out[jm] = np.clip(tgt_dark * (1 - tt) + tgt_light * tt * 0.85 + 0.15 * tgt_dark * tt, 0, 255).astype(np.uint8)
# paint out the source's back waistband patch / dark labels on the jeans (callout: no brand patch): dark blobs in the jeans pieces
dark = jm & (gray < np.percentile(gray[jm], 4)) 
dark = cv2.dilate(dark.astype(np.uint8), np.ones((9, 9), np.uint8))
out = cv2.inpaint(out, dark, 9, cv2.INPAINT_TELEA)
cv2.imwrite(f'{OD}/xmc_suit_diffuse.png', out)
json.dump(dict(params=P, islands={k: v for k, v in info.items() if k != 'pocket_texels'}, pocket_texels=info.get('pocket_texels'), buttons=nb), open(f'{OD}/xmc_suit_tex.json', 'w'), indent=1)
print('TEX', len(info), 'shirt islands', 'buttons', nb)
print(json.dumps(info))
