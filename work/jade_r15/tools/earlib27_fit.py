# earlib27_fit.py (r24 ear; head of earlib25_fit.py = library dump + trimmed similarity ICP + zone weights; then an INWARD-ONLY HEIGHTFIELD carve, see below)
# earlib25_fit.py EARNPZ OUT [lib=GEO-head_sculpting_realistic] [k=v..] : r23 ear: fit the CC0 library ear (Blender Studio Human Base Meshes) onto the current ear by
# trimmed similarity ICP (position / size / angle of the CURRENT ear are kept), then a smoothed projection of the current ear vertices onto the library ear's relief.
# -> OUT npz: src (positions of the moved verts, for position matching), disp, plus diagnostics. EARNPZ = tmp/r25_ear/probe.py dump (co, w, polys).
import sys, numpy as np
from scipy.spatial import cKDTree
import scipy.sparse as sp, scipy.sparse.csgraph as csg
W = '/home/jade/Documents/vibesong/work/jade_r15'; Q = dict(x.split('=') for x in sys.argv[3:] if '=' in x); f = lambda k, d: float(Q.get(k, d))
d = np.load(sys.argv[1]); co, w, polys = d['co'], d['w'], d['polys']; L = np.load(f"{W}/tmp/r25_ear/lib_{Q.get('lib', 'GEO-head_sculpting_realistic')}.npz"); lco, ltri = L['co'].copy(), L['tri']
lco[:, 0] -= (lco[:, 0].min() + lco[:, 0].max()) / 2
n = len(co); E = set()
for p in polys:
    p = [i for i in p if i >= 0]
    for a, b in zip(p, p[1:] + p[:1]): E.add((min(a, b), max(a, b)))
E = np.array(sorted(E)); el = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1)
G = sp.coo_matrix((np.r_[el, el], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr()
A = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr(); deg = np.maximum(np.asarray(A.sum(1)).ravel(), 1)
def umeyama(P, Qp):   # similarity S with S(P) ~ Qp
    mp, mq = P.mean(0), Qp.mean(0); X, Y = P - mp, Qp - mq; U, S, Vt = np.linalg.svd(Y.T @ X / len(P)); D = np.eye(3); D[2, 2] = np.sign(np.linalg.det(U @ Vt))
    R = U @ D @ Vt; s = (S * np.diag(D)).sum() / (X ** 2).sum() * len(P); return s, R, mq - s * R @ mp
def sample(V, T, k):   # dense surface samples: verts + k random points per triangle
    r = np.random.default_rng(0).random((len(T), k, 2)); m = r.sum(2) > 1; r[m] = 1 - r[m]; a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    fn = np.cross(b - a, c - a); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); vnn = np.zeros_like(V)
    for q in range(3): np.add.at(vnn, T[:, q], fn)
    vnn /= np.maximum(np.linalg.norm(vnn, axis=1, keepdims=True), 1e-12)
    return np.vstack([V, (a[:, None] + r[..., :1] * (b - a)[:, None] + r[..., 1:] * (c - a)[:, None]).reshape(-1, 3)]), np.vstack([vnn, np.repeat(fn, k, 0)])
def vnormals(X, F):   # area-weighted vertex normals of a quad/tri soup F (local indices, -1 padded)
    N = np.zeros_like(X)
    for q0, q1, q2 in ((0, 1, 2), (0, 2, 3)):
        m = F[:, q2] >= 0; fn = np.cross(X[F[m, q1]] - X[F[m, q0]], X[F[m, q2]] - X[F[m, q0]])
        for q in (q0, q1, q2): np.add.at(N, F[m, q], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
def match(tree, St, Sn, X, Xn, k=12, dot=0.3):   # nearest library sample whose normal agrees (the auricle is a thin sheet: plain nearest picks the wrong side)
    dd, j = tree.query(X, k=k); ok = (Sn[j] * Xn[:, None]).sum(2) > dot; first = np.argmax(ok, 1); has = ok.any(1); r = np.arange(len(X))
    return St[j[r, first]], dd[r, first], has
out_src, out_disp = [], []; rep = []
for side, sg in (('L', 1.0), ('R', -1.0)):
    ear = (w > 0.5) & (co[:, 0] * sg > 0); idx = np.where(ear)[0]; P = co[idx]
    lv = lco * [sg, 1, 1]   # library left ear, mirrored for the right side
    zmid = (lv[:, 2] > np.percentile(lv[:, 2], 35)) & (lv[:, 2] < np.percentile(lv[:, 2], 80)); tip = np.where(zmid)[0][np.argmax(lv[zmid, 0] * sg)]; t = lv[tip]
    hk = np.ptp(lco[:, 0]) / f('headw', 0.185); sel = (np.abs(lv[:, 2] - t[2]) < 0.048 * hk) & (np.abs(lv[:, 1] - t[1]) < 0.042 * hk) & ((t[0] - lv[:, 0]) * sg < f('xd', 0.032) * hk)   # box in library units (the library heads are 1.5-2x life size)
    T = ltri[sel[ltri].all(1)] if sg > 0 else ltri[sel[ltri].all(1)][:, ::-1]; S, Sn = sample(lv, T, int(f('spt', 6))); kk = np.r_[np.where(sel)[0], np.arange(len(lv), len(S))]; S, Sn = S[kk], Sn[kk]
    loc = -np.ones(n, np.int64); loc[idx] = np.arange(len(idx)); F = polys[(polys >= 0).sum(1) >= 3]; F = F[np.all((F < 0) | ear[np.maximum(F, 0)], axis=1)]; F = np.where(F >= 0, loc[np.maximum(F, 0)], -1); Pn = vnormals(P, F)
    # auricle cores for the first guess: the free part (far from the head side)
    po = P[(P[:, 0] * sg) > (P[:, 0] * sg).max() - 0.014]; so = S[(S[:, 0] * sg) > (S[:, 0] * sg).max() - 0.014 * hk]
    s0 = np.ptp(po[:, 2]) / np.ptp(so[:, 2]) * f('sfix', 1.0); R0 = np.eye(3); t0 = po.mean(0) - s0 * so.mean(0); St = s0 * S @ R0.T + t0
    core = (P[:, 0] * sg) > (P[:, 0] * sg).max() - f('core', 0.02)   # ICP on the auricle, not on the skull skin round it
    for it in range(int(f('icp', 40))):
        tg, dd, has = match(cKDTree(St), St, Sn, P[core], Pn[core]); keep = has & (dd < np.percentile(dd[has], 75))
        s, R, tt = umeyama(tg[keep], P[core][keep])
        if f('rigid', 0) > 0: s = float(np.clip(s, 1 - f('rigid', 0), 1 + f('rigid', 0))); tt = P[core][keep].mean(0) - s * R @ tg[keep].mean(0)   # r24: scale held near the start value
        St = s * St @ R.T + tt; Sn = Sn @ R.T
    dd, j = cKDTree(St).query(P); rep.append(f'{side}: ear verts {len(idx)} lib samples {len(S)} scale0 {s0:.3f} | after ICP nearest mm p50 {np.median(dd) * 1e3:.2f} p90 {np.percentile(dd, 90) * 1e3:.2f} max {dd.max() * 1e3:.1f}')
    # weights: 0 at the zone border -> 1 inside (geodesic ramp), 0 where the library surface is far (skull skin round the ear differs between heads)
    border = np.where(~(w > 0.5))[0]; nb = np.unique(E[(ear[E[:, 0]] != ear[E[:, 1]])].ravel()); src = np.intersect1d(nb, border)
    gd = csg.dijkstra(G, indices=src, min_only=True, limit=0.05)[idx]; r0, r1 = f('r0', 0.003), f('r1', 0.012); tw = np.clip((gd - r0) / (r1 - r0), 0, 1); tw = tw * tw * (3 - 2 * tw)
    far = np.maximum(np.clip((f('far', 0.012) - dd) / 0.004, 0, 1), np.clip((gd - 0.012) / 0.004, 0, 1));   # 'far from the library' only disqualifies the rim of the zone (skull skin differs between heads), not the concha floor
    zl = P[:, 2] - P[core][:, 2].min(); lob = np.clip((zl - f('lob0', 0.006)) / f('lobw', 0.010), 0, 1); wt = tw * far * (lob * lob * (3 - 2 * lob))   # lobe tip kept (lobe25 fitted it to the drawn lobe)

    if f('rim', 1) > 0:   # outline guard: verts whose projection lies near the ear's outline in the front and both 3/4 views stay put (those outlines are primary cells)
        import cv2, math   # r24: same outline guard as earlib25, short ramp: a heightfield cannot tear, so only the silhouette verts and a 3 mm ramp are held
        fixed = np.zeros(len(P), bool)
        for yaw in (0.0, 22.0, -22.0):
            yr = math.radians(yaw); rr = np.array([math.cos(yr), math.sin(yr), 0.0]); vd = np.array([-math.sin(yr), math.cos(yr), 0.0]); c0 = P.mean(0); u = ((P - c0) @ rr * 10000 + 500).astype(np.int32); v = (500 - (P[:, 2] - c0[2]) * 10000).astype(np.int32); mk = np.zeros((1000, 1000), np.uint8)
            for fc in F:
                fc = fc[fc >= 0]; cv2.fillPoly(mk, [np.stack([u[fc], v[fc]], 1)], 1)
            dt = cv2.distanceTransform(mk, cv2.DIST_L2, 5)[np.clip(v, 0, 999), np.clip(u, 0, 999)] / 10000.0; fixed |= (dt < f('rim0', 0.0015)) & (np.abs(Pn @ vd) < f('rimn', 0.4))   # on the outline AND turning away from the view = a silhouette vertex
        gs = csg.dijkstra(G[idx][:, idx], indices=np.where(fixed)[0], min_only=True, limit=0.05); g = np.clip((gs - 0.0005) / f('rimw', 0.003), 0, 1); wt = wt * g * g * (3 - 2 * g); rep.append(f'   outline guard: {int(fixed.sum())} silhouette verts fixed, weight > .5 left on {int((wt > 0.5).sum())}')
    # r24: relief as a heightfield along the pinna-plane normal d. Both ears -> max-height maps over the plane (0.4 mm cells), difference high-passed (the ear's pose, protrusion and
    # outline stay), NEGATIVE part only (grooves: scapha, triangular fossa, concha, under the tragus): carving towards the head cannot push the front / 3/4 outline out, and a field that
    # depends on (u, v) only moves front and back of the sheet together (no crumpling, thickness kept).
    import cv2
    C = P[core]; c0 = C.mean(0); _, _, Vt_ = np.linalg.svd(C - c0, full_matrices=False); d = Vt_[2] * np.sign(Vt_[2][0] * sg); e1, e2 = Vt_[0], Vt_[1]; cell = f('cell', 0.0004); NG = 256
    def hmap(pts, nrm):
        m = (nrm @ d) > 0.15; q = pts[m] - c0; iu = np.round(q @ e1 / cell).astype(int) + NG // 2; iv = np.round(q @ e2 / cell).astype(int) + NG // 2; ok = (iu >= 0) & (iu < NG) & (iv >= 0) & (iv < NG)
        H = np.full((NG, NG), -1e9); np.maximum.at(H, (iv[ok], iu[ok]), (q @ d)[ok]); val = H > -1e8; H[~val] = -1e9; H = cv2.erode(cv2.dilate(H, np.ones((3, 3), np.uint8)), np.ones((3, 3), np.uint8)); val = H > -1e8; H[~val] = 0; H = np.where(val, np.maximum(H, cv2.medianBlur(H.astype(np.float32), 5).astype(np.float64)), 0); v = val.astype(np.float64)   # closing + median floor: sparse samples leave pepper holes that see the far side
        for sgm in (1.0, 2.0):   # hole fill
            b = cv2.GaussianBlur(H * v, (0, 0), sgm) / np.maximum(cv2.GaussianBlur(v, (0, 0), sgm), 1e-6); fill = (v == 0) & (cv2.GaussianBlur(v, (0, 0), sgm) > 0.25); H[fill] = b[fill]; v[fill] = 1
        return H, v
    Ft = np.vstack([F[:, [0, 1, 2]], F[F[:, 3] >= 0][:, [0, 2, 3]]]); Sc, Scn = sample(P, Ft, 40)
    if (Scn[:len(P)] * Pn).sum() < 0: Scn = -Scn
    Hc, vc = hmap(Sc, Scn); Hl, vl = hmap(St, Sn); both = cv2.erode((vc * vl).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float64)
    mb = lambda a, sgm: cv2.GaussianBlur(a * both, (0, 0), sgm) / np.maximum(cv2.GaussianBlur(both, (0, 0), sgm), 1e-6)
    D = (Hl - Hc) * both; hp = (D - mb(D, f('hp', 0.005) / cell)) * both; hp = hp - f('bias', 0.0003)   # small bias: only clear grooves carve
    carve = np.clip(hp, -f('cmax', 0.003), 0) * f('gain', 1.0); edge = np.clip(cv2.GaussianBlur(both, (0, 0), f('edge', 0.0012) / cell) * 2 - 1, 0, 1); carve = cv2.GaussianBlur(carve * edge, (0, 0), f('sm', 0.0005) / cell)
    q = P - c0; gu = q @ e1 / cell + NG // 2; gv = q @ e2 / cell + NG // 2
    smp = lambda M: cv2.remap(M.astype(np.float32), gu.astype(np.float32)[None], gv.astype(np.float32)[None], cv2.INTER_LINEAR)[0].astype(np.float64)
    cv_ = smp(carve); depth = smp(Hc) - q @ d; thick = np.clip(1 - (depth - f('th0', 0.005)) / f('th1', 0.004), 0, 1)   # only the sheet (front + back of the pinna), not the skull skin behind it
    wv = wt * thick; dv = cv_ * wv
    for _ in range(int(f('post', 2))): dv = 0.5 * dv + 0.5 * (A[idx][:, idx] @ dv) / np.maximum(np.asarray(A[idx][:, idx].sum(1)).ravel(), 1)
    X = P + dv[:, None] * d[None]
    nz = lambda M: (255 * np.clip((M - np.percentile(M[both > 0], 3)) / max(np.percentile(M[both > 0], 99.5) - np.percentile(M[both > 0], 3), 1e-9), 0, 1) * (both > 0)).astype(np.uint8)
    cv2.imwrite(f"{W}/tmp/r27_ear/hm_{Q.get('name', 'dev')}_{side}.png", np.hstack([nz(Hc * both), nz(Hl * both), (255 * np.clip(-carve / f('cmax', 0.003), 0, 1)).astype(np.uint8)])[::-1])
    dsp = X - P; mv = np.abs(dv); rep.append(f'   d {d.round(2)} carve verts {(mv > 1e-5).sum()} mm p50 {np.median(mv[mv > 1e-5]) * 1e3:.2f} p90 {np.percentile(mv, 90) * 1e3:.2f} max {mv.max() * 1e3:.2f} | maps overlap cells {int(both.sum())} of cur {int(vc.sum())} lib {int(vl.sum())}')
    out_src.append(P); out_disp.append(dsp); np.savez(f'{W}/tmp/r27_ear/fitdbg_{side}.npz', P=P, X=X, St=St, wt=wt, F=F)
np.savez(sys.argv[2], src=np.vstack(out_src), disp=np.vstack(out_disp)); print('EARLIB27 FIT\n' + '\n'.join(rep))
