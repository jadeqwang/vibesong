# jb copy (Jade body, 2026-12-08): face-tone sample heights are params fh0/fh1/ck0/ck1. ORIGINAL: xmn neck dock (Fable, 2026-12-07): NEW geometry for the join between Max's fixed head and the MPFB body.
#   MaxNeckTop : Max's own neck triangles that straddle the cut plane z = zc, clipped at the plane, original positions / normals /
#                UVs / weights, HEAD material (texture 0) -> the head atlas runs unbroken down to one clean planar loop C.
#   MaxBody    : the placed MPFB body itself (its own clean topology, NOT Max's squeezed band verts), cut at z = zm, plus a new
#                grid strip from C down to the MPFB cut loop.  The MPFB neck is docked to the head by a radial smooth-union with the
#                vertical extrusion of C (Max's neck is a vertical tube at the ring): r' = r + f(z) * (smax_k(rC(theta), r) - r).
#   texture    : (theta, distance-from-ring) ramp: row 0 = the head atlas colours on C, eased into the lit skin tone.
# All coordinates here are Blender-style (x right, y back, z up).  Called from xmn_rigbody.py (bridge=1).
import numpy as np, cv2, trimesh
from scipy.spatial import cKDTree

TAU = 2 * np.pi
sm = lambda t: (lambda c: c * c * (3 - 2 * c))(np.clip(t, 0, 1))


def smax(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h ** 3 * k / 6


def clip(Z, F, zc, above):
    """clip triangles at z = zc; keep the part above (or below). returns vertex specs (a, b, t) [= lerp(a, b, t)] and faces."""
    s = (Z - zc) if above else (zc - Z)
    spec = {}; specs = []; faces = []
    def vid(a, b, t):
        if a == b: key = (a, a)
        else: key = (a, b) if a < b else (b, a)
        if key not in spec:
            if a > b: a, b, t = b, a, 1 - t
            spec[key] = len(specs); specs.append((a, b, t))
        return spec[key]
    for tri in F:
        sv = s[tri]
        if (sv < 0).all(): continue
        if (sv >= 0).all():
            faces.append([vid(v, v, 0.0) for v in tri]); continue
        poly = []
        for k in range(3):
            a, b = int(tri[k]), int(tri[(k + 1) % 3]); sa, sb = s[a], s[b]
            if sa >= 0: poly.append(vid(a, a, 0.0))
            if (sa >= 0) != (sb >= 0): poly.append(vid(a, b, sa / (sa - sb)))
        poly = [p for i, p in enumerate(poly) if p != poly[i - 1]]
        for k in range(1, len(poly) - 1): faces.append([poly[0], poly[k], poly[k + 1]])
    specs = np.array(specs, float).reshape(-1, 3); F2 = np.array(faces, int).reshape(-1, 3)
    return specs[:, 0].astype(int), specs[:, 1].astype(int), specs[:, 2], F2


def lerp(X, a, b, t):
    return X[a] * (1 - t)[:, None] + X[b] * t[:, None]


def boundary_loop(P, F, sel):
    """ordered loop (welded position keys) of the boundary edges whose two verts are both in sel. returns list of vertex-index groups."""
    key = np.unique(np.round(P, 6), axis=0, return_inverse=True)[1].ravel()
    e = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; ek = np.sort(key[e], 1)
    u, inv, cnt = np.unique(ek, axis=0, return_inverse=True, return_counts=True)
    b = (cnt[inv.ravel()] == 1) & sel[e].all(1) & (ek[:, 0] != ek[:, 1])
    adj = {}
    for a, c in key[e[b]]: adj.setdefault(a, []).append(c); adj.setdefault(c, []).append(a)
    assert all(len(v) == 2 for v in adj.values()), 'cut boundary is not a simple loop: %s' % {k: v for k, v in adj.items() if len(v) != 2}
    start = next(iter(adj)); loop = [start]; prev = None; cur = start
    while True:
        nx = [n for n in adj[cur] if n != prev] or adj[cur]; nxt = nx[0]
        if nxt == start: break
        loop.append(nxt); prev, cur = cur, nxt
    assert len(loop) == len(adj), 'more than one cut loop (%d of %d)' % (len(loop), len(adj))
    groups = {}
    for i in np.flatnonzero(sel): groups.setdefault(key[i], []).append(i)
    return [groups[k] for k in loop]


def zipper(ia, ta, ib, tb):
    """triangles between two closed rows (vertex ids ia/ib, angles ta/tb ascending in [-pi, pi)); row a is the upper row."""
    na, nb = len(ia), len(ib); A = np.r_[ta, ta + TAU]; B = np.r_[tb, tb + TAU]; out = []
    # start b at the first angle >= ta[0]
    j0 = int(np.searchsorted(tb, ta[0])) % nb; Bs = np.r_[tb[j0:], tb[:j0] + TAU, tb[j0:] + TAU, tb[:j0] + 2 * TAU]; Bs = Bs - (TAU if Bs[0] - ta[0] > np.pi else 0)
    i = j = 0
    while i < na or j < nb:
        if j >= nb or (i < na and A[i + 1] <= Bs[j + 1]):
            out.append((ia[i % na], ib[(j0 + j) % nb], ia[(i + 1) % na])); i += 1
        else:
            out.append((ia[i % na], ib[(j0 + j) % nb], ib[(j0 + j + 1) % nb])); j += 1
    return np.array(out, int)


def vnormals(P, F):
    key = np.unique(np.round(P, 6), axis=0, return_inverse=True)[1].ravel()
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); acc = np.zeros((key.max() + 1, 3))
    for c in range(3): np.add.at(acc, key[F[:, c]], fn)
    n = acc[key]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def top4(Wd):
    J = np.argsort(-Wd, 1)[:, :4]; W = np.take_along_axis(Wd, J, 1); return J, W / W.sum(1, keepdims=True)


def build(V, F, N, UV, Wold, keep, Ms, BF, Wb, atlas, P):
    """V,F,N,UV,Wold: Max glb Body (Blender coords, dense weights); keep: Body triangles that stay in the Body primitive;
    Ms, BF, Wb: placed MPFB base mesh + dense weights. returns (maxbody dict, necktop dict, texture png bgr, info) in Blender coords."""
    zc = P.get('zc', 1.36); zm = P.get('zm', 1.34); k = P.get('fil', 0.008); info = {}
    # ---------- A. MaxNeckTop: the not-kept Max triangles above the cut plane, clipped
    ctr = V[F].mean(1); ring_v = np.unique(F[keep][(V[F[keep]][:, :, 2].min(1) < zc + 0.035)])
    cx = np.array([V[ring_v, 0].mean(), 0.5 * (V[ring_v][V[ring_v, 2] < zc + 0.01, 1].min() + V[ring_v][V[ring_v, 2] < zc + 0.01, 1].max())])
    cand = (~keep) & (V[F][:, :, 2].max(1) > zc) & (np.linalg.norm(ctr[:, :2] - cx, axis=1) < 0.09) & (ctr[:, 2] < zc + 0.06)
    a, b, t, Ft = clip(V[:, 2], F[cand], zc, True)
    Pt = lerp(V, a, b, t); Pt[a != b, 2] = zc
    Nt = lerp(N, a, b, t); Nt /= np.linalg.norm(Nt, axis=1, keepdims=True); UVt = lerp(UV, a, b, t); Wt = lerp(Wold, a, b, t)
    area = np.linalg.norm(np.cross(Pt[Ft[:, 1]] - Pt[Ft[:, 0]], Pt[Ft[:, 2]] - Pt[Ft[:, 0]]), axis=1); Ft = Ft[area > 1e-12]
    oncut = np.abs(Pt[:, 2] - zc) < 1e-9
    Cg = boundary_loop(Pt, Ft, oncut); C = np.array([Pt[gp[0]] for gp in Cg])
    c0 = np.array([0.5 * (C[:, 0].min() + C[:, 0].max()), 0.5 * (C[:, 1].min() + C[:, 1].max())])
    ang = lambda X: np.arctan2(X[:, 1] - c0[1], X[:, 0] - c0[0]); rad = lambda X: np.linalg.norm(X[:, :2] - c0, axis=1)
    thC = ang(C)
    if ((np.diff(np.unwrap(thC)) > 0).mean() < 0.5): Cg = Cg[::-1]; C = C[::-1]; thC = thC[::-1]
    o = int(np.argmin(thC)); Cg = Cg[o:] + Cg[:o]; C = np.r_[C[o:], C[:o]]; thC = np.r_[thC[o:], thC[:o]]
    mono = np.diff(thC) > 0; info['C'] = dict(n=len(C), c0=c0.round(4).tolist(), nonmono=int((~mono).sum()), r_mm=[round(float(x) * 1000, 1) for x in (rad(C).min(), rad(C).max())])
    if not mono.all():      # tiny back-steps (not star-shaped by a hair): sort, the strip only needs an order
        o = np.argsort(thC); Cg = [Cg[i] for i in o]; C = C[o]; thC = thC[o]
    if P.get('cpush', 1.0):
        # Max's throat starts to recede a few mm above the cut; the loop C continues the Body ring straight down instead:
        # r_C = max(r_C, radius of the fixed Body boundary verts just above), so the NeckTop band is vertical (no dent under the ring)
        shared = np.intersect1d(np.unique(F[keep]), np.unique(F[cand])); shared = shared[V[shared, 2] < zc + P.get('cpz', 0.0095)]
        o_ = np.argsort(ang(V[shared])); ths = ang(V[shared])[o_]; rs = rad(V[shared])[o_]
        r_low = np.interp(thC, np.r_[ths[-1] - TAU, ths, ths[0] + TAU], np.r_[rs[-1], rs, rs[0]])
        r_old = rad(C); push = np.clip(r_low - r_old, 0, 0.007) * sm((-np.sin(thC) + P.get('cpwin', 0.2)) / 0.5)     # front half only (the nape does not recede)
        for _ in range(int(P.get('cpsm', 2))): push = 0.25 * np.roll(push, 1) + 0.5 * push + 0.25 * np.roll(push, -1)
        info['cpush_by_quadrant_mm'] = [round(float(push[(np.abs(((thC - a_) + np.pi) % TAU - np.pi) < 0.5)].max() * 1000), 1) for a_ in (-np.pi / 2, 0, np.pi / 2, np.pi)]
        # never let the push flip / crease a NeckTop triangle (thin clipped pieces under the ring teeth): back the push off locally
        n_old = np.cross(Pt[Ft[:, 1]] - Pt[Ft[:, 0]], Pt[Ft[:, 2]] - Pt[Ft[:, 0]]); n_old /= np.maximum(np.linalg.norm(n_old, axis=1, keepdims=True), 1e-15)
        gidx = -np.ones(len(Pt), int)
        for i_, gp in enumerate(Cg): gidx[gp] = i_
        P0 = Pt.copy()
        for it in range(12):
            scl = (r_old + push) / r_old; Pt[:] = P0
            for gp, s_ in zip(Cg, scl): Pt[gp, :2] = c0 + (P0[gp, :2] - c0) * s_
            n_new = np.cross(Pt[Ft[:, 1]] - Pt[Ft[:, 0]], Pt[Ft[:, 2]] - Pt[Ft[:, 0]]); n_new /= np.maximum(np.linalg.norm(n_new, axis=1, keepdims=True), 1e-15)
            bad = (n_old * n_new).sum(1) < P.get('cpcos', 0.5)
            vn_ = vnormals(Pt, Ft); sn_ = vn_[Ft].sum(1); bad |= (n_new * sn_).sum(1) / np.maximum(np.linalg.norm(sn_, axis=1), 1e-12) < P.get('cpfold', 0.3)
            if not bad.any(): break
            hit = np.unique(gidx[Ft[bad]]); hit = hit[hit >= 0]; m_ = np.zeros(len(C)); m_[hit] = 1
            for _ in range(3): m_ = np.maximum(m_, 0.5 * (np.roll(m_, 1) + np.roll(m_, -1)))
            push = push * (1 - 0.6 * m_)
        info['cpush_backoff_iters'] = it; info['cpush_mm'] = round(float(push.max() * 1000), 1)
        C[:, :2] = c0 + (C[:, :2] - c0) * scl[:, None]
    rC_of = lambda th: np.interp(th, np.r_[thC[-1] - TAU, thC, thC[0] + TAU], np.r_[rad(C)[-1], rad(C), rad(C)[0]])
    # Max's own surface slope dr/dz just above the cut (C1 start of the strip), from the head mesh 8 mm up
    tmM = trimesh.Trimesh(V, F[keep | cand], process=False)
    def ray_r(tm, th, z, rmax=0.2):
        o_ = np.c_[np.full(len(th), c0[0]), np.full(len(th), c0[1]), np.broadcast_to(z, th.shape)]; d_ = np.c_[np.cos(th), np.sin(th), np.zeros(len(th))]
        loc, ri, _ = tm.ray.intersects_location(o_, d_, multiple_hits=True); r = np.full(len(th), np.nan)
        rr = np.linalg.norm(loc[:, :2] - c0, axis=1)
        for i_, r_ in zip(ri, rr):
            if r_ < rmax and (np.isnan(r[i_]) or r_ < r[i_]): r[i_] = r_
        return r
    M = int(P.get('cols', 96)); thg = -np.pi + (np.arange(M) + 0.5) * TAU / M
    def smooth_per(x, n=2):
        x = np.where(np.isnan(x), np.nanmedian(x), x)
        for _ in range(n): x = 0.25 * np.roll(x, 1) + 0.5 * x + 0.25 * np.roll(x, -1)
        return x
    up = P.get('up', 0.008); slope_top = smooth_per(np.clip((ray_r(tmM, thg, zc + up) - rC_of(thg)) / up, -0.35, 0.35), 3) * P.get('toptan', 1.0)
    info['slope_top'] = [round(float(x), 2) for x in (slope_top.min(), slope_top.max())]
    # ---------- B. MPFB body: radial smooth-union with the extruded ring, then cut at zm
    B = Ms.copy(); rm = rad(B); thm = ang(B); zz = B[:, 2]
    f0, f1 = P.get('f0', 0.035), P.get('f1', 0.085); fz = 1 - sm((zc - zz - f0) / (f1 - f0))
    taper = P.get('taper', 0.0)                         # extrusion direction: radius change per metre of drop (0 = vertical)
    rc = rC_of(thm) + taper * np.clip(zc - zz, 0, None)
    near = (zz < zc + 0.03) & (zz > zc - f1 - 0.01) & (rm < 0.13)
    rn = rm.copy(); rn[near] = rm[near] + fz[near] * (smax(rc[near], rm[near], k) - rm[near])
    sc = np.where(rm > 1e-6, rn / np.maximum(rm, 1e-6), 1.0); B[:, :2] = c0 + (B[:, :2] - c0) * sc[:, None]
    info['warp_mm'] = dict(max=round(float((rn - rm).max() * 1000), 1), verts=int(((rn - rm) > 1e-4).sum()))
    # cut height by angle: low at the front (below MPFB's under-jaw flare), higher round the sides and back, where a low planar
    # cut would slice the near-horizontal trapezius crest (flat plateau in the shoulder outline, xmn6)
    zoff_of = lambda th_: P.get('dzs', 0.015) * sm((np.sin(th_) + P.get('dzw', 0.75)) / 0.5)
    near_ax = rad(B) < 0.13; zf = np.where(near_ax, B[:, 2] - zoff_of(thm), np.minimum(B[:, 2], zm - 0.01))   # only the neck is cut
    snap = (np.abs(zf - zm) < P.get('snap', 0.0015)) & near_ax; B[snap, 2] += zm - zf[snap]; zf[snap] = zm
    a2, b2, t2, Fm = clip(zf, BF, zm, False)
    Pm = lerp(B, a2, b2, t2); Wm = lerp(Wb, a2, b2, t2); zfm = lerp(zf[:, None], a2, b2, t2)[:, 0]
    area = np.linalg.norm(np.cross(Pm[Fm[:, 1]] - Pm[Fm[:, 0]], Pm[Fm[:, 2]] - Pm[Fm[:, 0]]), axis=1); Fm = Fm[area > 1e-13]
    # round 2: MPFB HEAD parts further than 13 cm from the neck axis (nose tip, brow, chin) were never cut (88 tris hidden inside Max's nose in
    # xmn10; with a pitched body they poke through the face). Nothing of the body is above the cut near the midline: drop them.
    junk = (Pm[Fm][:, :, 2].max(1) > zm + 0.03) & (np.abs(Pm[Fm][:, :, 0]).mean(1) < 0.14); info['head_junk_tris_dropped'] = int(junk.sum()); Fm = Fm[~junk]
    oncm = (np.abs(zfm - zm) < 1e-9) & (rad(Pm) < 0.12)
    Lg = boundary_loop(Pm, Fm, oncm); Lg = [gp[0] for gp in Lg]; Lp = Pm[Lg]; thL = ang(Lp)
    if ((np.diff(np.unwrap(thL)) > 0).mean() < 0.5): Lg = Lg[::-1]; thL = thL[::-1]
    o = int(np.argmin(thL)); Lg = np.r_[Lg[o:], Lg[:o]].astype(int); thL = np.r_[thL[o:], thL[:o]]
    if not (np.diff(thL) > 0).all(): o = np.argsort(thL); Lg = Lg[o]; thL = thL[o]
    rL = rad(Pm[Lg]); zL = Pm[Lg, 2]; zL_of = lambda th: np.interp(th, np.r_[thL[-1] - TAU, thL, thL[0] + TAU], np.r_[zL[-1], zL, zL[0]]); rL_of = lambda th: np.interp(th, np.r_[thL[-1] - TAU, thL, thL[0] + TAU], np.r_[rL[-1], rL, rL[0]])
    info['L'] = dict(n=len(Lg), r_mm=[round(float(x) * 1000, 1) for x in (rL.min(), rL.max())], gap_mm=[round(float(x) * 1000, 1) for x in ((rL - rC_of(thL)).min(), (rL - rC_of(thL)).max())])
    tmB = trimesh.Trimesh(Pm, Fm, process=False); dn = 0.006
    slope_bot = smooth_per(np.clip((rL_of(thg) - ray_r(tmB, thg, zL_of(thg) - dn)) / dn, -3.0, 3.0), 2)       # dr/dz of the docked body below the cut
    # ---------- C. strip rows between C (row 0) and the MPFB cut loop
    H = zc - zL_of(thg); K = max(2, int(round((zc - zm) / P.get('rowh', 0.004)))); rows_t = np.arange(1, K) / K
    S_P = [C.copy()]; S_th = [thC]; S_W = [np.array([Wt[gp].mean(0) for gp in Cg])]
    WL = Wm[Lg]; WCg = S_W[0]
    def per_interp(th, th_src, X):
        o_ = np.argsort(th_src); ts = np.r_[th_src[o_][-1] - TAU, th_src[o_], th_src[o_][0] + TAU]; Xs = np.r_[X[o_][-1:], X[o_], X[o_][:1]]
        return np.stack([np.interp(th, ts, Xs[:, c]) for c in range(X.shape[1])], 1)
    tmW = trimesh.Trimesh(B, BF, process=False)
    for tt in rows_t:
        h00 = 2 * tt ** 3 - 3 * tt ** 2 + 1; h10 = tt ** 3 - 2 * tt ** 2 + tt; h01 = -2 * tt ** 3 + 3 * tt ** 2; h11 = tt ** 3 - tt ** 2
        r = h00 * rC_of(thg) + h10 * (-slope_top * H) + h01 * rL_of(thg) + h11 * (-slope_bot * H)
        if P.get('real', 1.0):
            # sides + back: follow the REAL docked MPFB surface (trapezius / nape) inside the strip, not an interpolation of it;
            # the Hermite tube is only kept at the front, where MPFB's under-jaw flare has to be replaced
            rw = ray_r(tmW, thg, zc - tt * H); a_ = sm(tt / P.get('realt', 0.45)) * sm((np.sin(thg) + P.get('realw', 0.55)) / 0.4) * ~np.isnan(rw)
            r = r + a_ * (np.where(np.isnan(rw), r, rw) - r)
        S_P.append(np.c_[c0[0] + r * np.cos(thg), c0[1] + r * np.sin(thg), zc - tt * H]); S_th.append(thg)
        S_W.append((1 - sm(tt)) * per_interp(thg, thC, WCg) + sm(tt) * per_interp(thg, thL, WL))
    nS = sum(len(p) for p in S_P); offs = np.cumsum([0] + [len(p) for p in S_P]) + len(Pm)
    Pall = np.r_[Pm, np.concatenate(S_P)]; Wall = np.r_[Wm, np.concatenate(S_W)]
    Fs = []
    for j in range(K):
        ia = offs[j] + np.arange(len(S_P[j])); ta = S_th[j]
        if j + 1 < K: ib = offs[j + 1] + np.arange(M); tb = thg
        else: ib = Lg; tb = thL
        Fs.append(zipper(ia, ta, ib, tb))
    Fs = np.concatenate(Fs)
    fn = np.cross(Pall[Fs[:, 1]] - Pall[Fs[:, 0]], Pall[Fs[:, 2]] - Pall[Fs[:, 0]]); rr = Pall[Fs].mean(1)[:, :2] - c0
    if ((fn[:, :2] * rr).sum(1) > 0).mean() < 0.5: Fs = Fs[:, ::-1]
    fnm = np.cross(Pm[Fm[:, 1]] - Pm[Fm[:, 0]], Pm[Fm[:, 2]] - Pm[Fm[:, 0]]); nk = (rad(Pm[Fm].mean(1)) < 0.06) & (Pm[Fm].mean(1)[:, 2] > zm - 0.03)
    assert ((fnm[nk, :2] * (Pm[Fm].mean(1)[nk, :2] - c0)).sum(1) > 0).mean() > 0.9, 'MPFB faces not outward'
    Fall = np.r_[Fm, Fs]
    used = np.unique(Fall); remap = -np.ones(len(Pall), int); remap[used] = np.arange(len(used))
    Pall, Wall, Fall = Pall[used], Wall[used], remap[Fall]; row0 = remap[offs[0] + np.arange(len(C))]
    base_idx = np.r_[np.where(a2 == b2, a2, -1), -np.ones(nS, int)][used]
    Nall = vnormals(Pall, Fall)
    if P.get('nstrip', 1.0):
        # thin strip rows (1-4 mm) amplify sub-0.1 mm radius noise into normal wobble = a faint hairline under SH lighting:
        # strip normals are interpolated between the row-0 and cut-loop geometric normals instead
        N0g = Nall[row0].copy(); NLg = Nall[remap[Lg]].copy()
        for j in range(1, K):
            idx_ = remap[offs[j] + np.arange(M)]; tt = j / K
            nn = (1 - tt) * per_interp(thg, thC, N0g) + tt * per_interp(thg, thL, NLg); Nall[idx_] = nn / np.linalg.norm(nn, axis=1, keepdims=True)
    # row-0 normals: blend of Max's own normal at the cut and the strip's, written to BOTH meshes (one smooth shading normal on C)
    nC = np.array([Nt[gp].mean(0) for gp in Cg]); nC /= np.linalg.norm(nC, axis=1, keepdims=True)
    # the skin shader is texture x SH(normal): the head's neck is dark because its normals tilt down, so a normal step at the cut
    # = a tone line.  Row 0 takes Max's own normal at the cut; that normal OFFSET is carried down the new neck and eased out
    # over nfade (per angle), so the shading runs across the seam and fades into the body's own.
    dN = nC - Nall[row0]
    for _ in range(int(P.get('nsm', 2))): dN = 0.25 * np.roll(dN, 1, 0) + 0.5 * dN + 0.25 * np.roll(dN, -1, 0)
    tha = ang(Pall); ra = rad(Pall); dd_ = np.sqrt(np.clip(zc - Pall[:, 2], 0, None) ** 2 + np.clip(ra - rC_of(tha), 0, None) ** 2)
    nf = P.get('nfade', 0.045); nfs = P.get('nfade_side', nf); nfl = nfs + (nf - nfs) * np.sin(tha) ** 2
    e_ = (1 - sm(dd_ / nfl)) * (Pall[:, 2] <= zc + 1e-6); sel_ = e_ > 0
    Nall[sel_] += e_[sel_, None] * np.stack([np.interp(tha[sel_], np.r_[thC[-1] - TAU, thC, thC[0] + TAU], np.r_[dN[-1, c], dN[:, c], dN[0, c]]) for c in range(3)], 1)
    Nall /= np.linalg.norm(Nall, axis=1, keepdims=True); Nall[row0] = nC; n0 = nC
    for gp, n_ in zip(Cg, n0): Nt[gp] = n_
    # ---------- D. texture: (theta, distance from the ring) ramp
    Hh, Ww = atlas.shape[:2]; I = atlas[:, :, :3].astype(np.float32)
    def samp(uv):
        x = np.clip(uv[:, 0] * Ww - 0.5, 0, Ww - 1).astype(np.float32); y = np.clip(uv[:, 1] * Hh - 0.5, 0, Hh - 1).astype(np.float32)
        return cv2.remap(I, x[:, None], y[:, None], cv2.INTER_LINEAR)[:, 0].astype(float)
    # ring colours: atlas along C (each UV duplicate), plus the vertical trend just above the cut (surface points 3 / 6 / 9 mm up)
    tb_ = (np.arange(512) + 0.5) / 512 * TAU - np.pi
    def ring_table(z_off):
        if z_off == 0:
            th_s = np.concatenate([np.full(len(gp), thC[i]) for i, gp in enumerate(Cg)]); col = samp(np.concatenate([UVt[gp] for gp in Cg]))
        else:   # points on Max's surface z_off above the cut: closest surface point of the head mesh to the lifted loop
            q = np.c_[c0[0] + ray_r(tmM, tb_, zc + z_off)[:, None] * np.c_[np.cos(tb_), np.sin(tb_)], np.full(len(tb_), zc + z_off)]
            ok = ~np.isnan(q).any(1); cp, dist, tid = trimesh.proximity.closest_point(tmM, q[ok]); Fk = tmM.faces[tid]
            bc = trimesh.triangles.points_to_barycentric(V[Fk], cp); col = samp((bc[:, :, None] * UV[Fk]).sum(1)); th_s = tb_[ok]
        dd = np.abs(((tb_[:, None] - th_s[None, :]) + np.pi) % TAU - np.pi); ww = np.exp(-(dd / P.get('thsig', 0.06)) ** 2) + 1e-12
        return (ww @ col) / ww.sum(1, keepdims=True)
    ringE = ring_table(0.0); sig0 = P.get('thsig', 0.06); P['thsig'] = P.get('thsig2', 0.15); ring = ring_table(0.0); P['thsig'] = sig0
    # lit skin tone = the face's lit skin (forehead + cheeks), as approved for xmc55
    kv = np.unique(F[keep]); m = np.zeros(len(V), bool); m[kv] = True
    fr = V[:, 1] < np.percentile(V[m & (V[:, 2] > 1.45), 1], 30)
    fh = m & fr & (V[:, 2] > P.get('fh0', 1.56)) & (V[:, 2] < P.get('fh1', 1.60)) & (np.abs(V[:, 0]) < 0.035)
    ck = m & fr & (V[:, 2] > P.get('ck0', 1.46)) & (V[:, 2] < P.get('ck1', 1.50)) & (np.abs(V[:, 0]) > 0.035) & (np.abs(V[:, 0]) < 0.055)
    lit = np.median(samp(UV[fh | ck]), 0); info['lit_bgr'] = lit.round(1).tolist(); info['ring_bgr'] = [ring.min(0).round(1).tolist(), ring.max(0).round(1).tolist()]
    TH = 256; Dmax = P.get('dmax', 0.12); dv = np.arange(TH) / (TH - 1) * Dmax
    # fade length per angle: longest down the throat, shorter on the sides / nape
    Df, Ds, Db = P.get('Df', 0.06), P.get('Ds', 0.045), P.get('Db', 0.05)
    cf = np.clip(-np.sin(tb_), 0, 1) ** 2; cb = np.clip(np.sin(tb_), 0, 1) ** 2; Dth = Ds + cf * (Df - Ds) + cb * (Db - Ds)
    u_ = dv[:, None] / Dth[None, :]; pw = P.get('fadepow', 1.0)
    g = 1 - sm(u_ ** pw)
    if P.get('grad', 1.0):  # carry the head texture's own vertical trend across the cut (C1 in colour), damped quickly
        up1 = ring_table(0.006); gr = (ring - up1) / 0.006; gr = np.clip(gr, -1500, 1500) * P.get('grad', 1.0)
        ext = gr[None] * (dv[:, None, None] * np.exp(-dv[:, None, None] / P.get('gradlen', 0.012)))
    else: ext = 0
    # row 0 = the exact atlas colours on C (no line at the cut); the per-angle detail eases into the angle-smoothed tone in ~1 cm (no streaks)
    det = (ringE - ring)[None] * (1 - sm(dv / P.get('detlen', 0.012)))[:, None, None]
    img1 = lit[None, None] + (ring[None] + det + ext - lit[None, None]) * g[:, :, None]
    # the sampler repeats and mip-maps: without padding, row 0 (ring colours) bleeds with the last row (lit tone) at the seam
    PAD = int(P.get('pad', 24)); img1 = np.r_[np.repeat(img1[:1], PAD, 0), img1]
    img = np.clip(np.tile(img1, (1, 2, 1)), 0, 255).astype(np.uint8)
    # UVs
    th = ang(Pall); r = rad(Pall); dz = np.clip(zc - Pall[:, 2], 0, None); dr = np.clip(r - rC_of(th), 0, None); d = np.sqrt(dz ** 2 + dr ** 2)
    far = d > Dmax; u = ((th + np.pi) / TAU) % 1.0; u[far & (d > 2 * Dmax)] = 0.25
    vv = (PAD + 0.5 + np.clip(d / Dmax, 0, 1) * (TH - 1)) / (TH + PAD)
    UVm = np.stack([u / 2, vv], 1); Fn = Fall.copy(); extra = []
    span = u[Fall].max(1) - u[Fall].min(1); nearf = (d[Fall].min(1) < 2 * Dmax)
    for ti in np.flatnonzero((span > 0.5) & nearf):
        for c in range(3):
            v_ = Fall[ti, c]
            if u[v_] < 0.5: extra.append(v_); Fn[ti, c] = len(Pall) + len(extra) - 1
    extra = np.array(extra, int)
    if len(extra):
        Pall = np.r_[Pall, Pall[extra]]; Nall = np.r_[Nall, Nall[extra]]; Wall = np.r_[Wall, Wall[extra]]; base_idx = np.r_[base_idx, base_idx[extra]]
        UVm = np.r_[UVm, np.stack([(u[extra] + 1) / 2, vv[extra]], 1)]
    # hidden skirt behind the seam (Godot quantises each surface in its own box: a hairline crack would show the background)
    sk_r, sk_z = P.get('skr', 0.0010), P.get('skz', 0.003); nr = len(row0); i0 = len(Pall)
    Ps = Pall[row0].copy(); rr0 = rad(Ps); Ps[:, :2] = c0 + (Ps[:, :2] - c0) * ((rr0 - sk_r) / rr0)[:, None]; Ps[:, 2] += sk_z
    Pall = np.r_[Pall, Ps]; Nall = np.r_[Nall, Nall[row0]]; Wall = np.r_[Wall, Wall[row0]]; UVm = np.r_[UVm, UVm[row0]]; base_idx = np.r_[base_idx, -np.ones(nr, int)]
    ii = np.arange(nr); jj = (ii + 1) % nr; ok_ = np.abs(UVm[row0][ii, 0] - UVm[row0][jj, 0]) < 0.25
    Fk = np.r_[np.c_[i0 + ii, row0[ii], i0 + jj], np.c_[i0 + jj, row0[ii], row0[jj]]][np.r_[ok_, ok_]]
    fk = np.cross(Pall[Fk[:, 1]] - Pall[Fk[:, 0]], Pall[Fk[:, 2]] - Pall[Fk[:, 0]])
    if ((fk[:, :2] * (Pall[Fk].mean(1)[:, :2] - c0)).sum(1) > 0).mean() < 0.5: Fk = Fk[:, ::-1]
    n_main = len(Fn); Fn = np.r_[Fn, Fk]
    # fold check on the new neck: triangle normals vs the smooth vertex normals
    fnn = np.cross(Pall[Fn[:, 1]] - Pall[Fn[:, 0]], Pall[Fn[:, 2]] - Pall[Fn[:, 0]]); cz = Pall[Fn].mean(1)
    zone = (rad(cz) < 0.09) & (cz[:, 2] > zc - 0.09)
    zone[n_main:] = False
    info['folds'] = int((((fnn * Nall[Fn].mean(1)).sum(1) < 0) & zone).sum()); info['zone_tris'] = int(zone.sum())
    info['strip'] = dict(rows=K, cols=M, tris=int(len(Fs)), neck_top_tris=int(len(Ft)))
    Jm, W4m = top4(Wall); Jt, W4t = top4(Wt)
    ut = np.unique(Ft); rt = -np.ones(len(Pt), int); rt[ut] = np.arange(len(ut))
    mb = dict(V=Pall, N=Nall, F=Fn, UV=UVm, J=Jm, W=W4m, base_idx=base_idx)
    nt = dict(V=Pt[ut], N=Nt[ut], F=rt[Ft], UV=UVt[ut], J=Jt[ut], W=W4t[ut])
    return mb, nt, img, info
