# r15 fit: shared pieces (new UV layout, targets, differentiable renderer with the SAME shading model as godot/shaders/paint_skin.gdshader)
import os
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/metric')
from r15lib import *
from refprep import masks as cmasks
import torch.nn.functional as F
TEX_W, TEX_H = 4096, 4096
ETEX_W, ETEX_H = 1024, 512
Y0, Y1, V0_, AXZ = 1.305, 1.615, 0.16, -0.01
YC = 1.46   # centre of the spherical face UV (x 0, y YC, z AXZ)
PHI_X = [-90.0, -62.0, 60.0, 90.0]; PHI_V = [0.0, 0.22, 0.92, 1.0]   # elevation (deg) -> v share: most texels to chin..forehead, the rest to neck / crown
SW = dict(body=(0.03, 0.05), eyebag=(0.09, 0.05), inner=(0.15, 0.05))   # flat-colour swatch centres (uv)
UV_POSE = {'u_eye-left-closure': 1.0, 'u_eye-right-closure': 1.0, 'u_mouth-open': 0.5}
LM_GEO = np.array([61,146,91,181,84,17,314,405,321,375,291,308,324,318,402,317,14,87,178,88,95,185,40,39,37,0,267,269,270,409,415,310,311,312,13,82,81,42,183,78,
          33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246,263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466,
          1,2,98,327,4,5,195,197,6,168,94,19,20,242,141,370,462,250,48,278,64,294,129,358,152,175,199,200,18])
BROW = [70,63,105,66,107,55,65,52,53,46,300,293,334,296,336,285,295,282,283,276]
EYE_L = [33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246]; EYE_R = [263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]
def tutte_uv(V, t, org, size):
    """overlap-free uv for a small patch (r19 nose base): per connected component a Tutte embedding (longest boundary loop on a circle by arc length, every other vertex at
    the mean of its neighbours; inner holes are closed with a virtual hub). Components side by side from org, each in a size x size square. Returns (len(t), 3, 2)."""
    import scipy.sparse as sp, scipy.sparse.linalg as spl; from scipy.sparse.csgraph import connected_components
    vid, inv = np.unique(t, return_inverse=True); tt = inv.reshape(-1, 3); n = len(vid); P = V[vid]
    G = sp.coo_matrix((np.ones(3 * len(tt)), (np.r_[tt[:, 0], tt[:, 1], tt[:, 2]], np.r_[tt[:, 1], tt[:, 2], tt[:, 0]])), shape=(n, n)); nc, lab = connected_components(G, directed=False)
    out = np.zeros((n, 2)); order = np.argsort([P[lab == c][:, 0].mean() for c in range(nc)])
    for slot, c in enumerate(order):
        tc = tt[lab[tt[:, 0]] == c]; cnt = {}
        for a_, b_ in np.concatenate([tc[:, [0, 1]], tc[:, [1, 2]], tc[:, [2, 0]]]): cnt[(min(a_, b_), max(a_, b_))] = cnt.get((min(a_, b_), max(a_, b_)), 0) + 1
        be = [e for e, k in cnt.items() if k == 1]; nb = {}
        for a_, b_ in be: nb.setdefault(a_, []).append(b_); nb.setdefault(b_, []).append(a_)
        loops = []; seen = set()
        for s0 in nb:
            if s0 in seen: continue
            lp = [s0]; seen.add(s0); cur = s0
            while True:
                nx = [x for x in nb[cur] if x not in seen]
                if not nx: break
                cur = nx[0]; lp.append(cur); seen.add(cur)
            loops.append(lp)
        ln = [np.linalg.norm(np.diff(P[l + l[:1]], axis=0), axis=1).sum() for l in loops]; k0 = int(np.argmax(ln)); outer = loops[k0]
        vs = np.unique(tc); m = len(vs); li = {v: i for i, v in enumerate(vs)}; ed = [(li[a_], li[b_]) for (a_, b_) in cnt]; nh = 0
        for k, l in enumerate(loops):
            if k == k0: continue
            ed += [(li[v], m + nh) for v in l]; nh += 1
        ed = np.array(ed); A = sp.coo_matrix((np.ones(len(ed) * 2), (np.r_[ed[:, 0], ed[:, 1]], np.r_[ed[:, 1], ed[:, 0]])), shape=(m + nh, m + nh)).tocsr(); L = sp.diags(np.asarray(A.sum(1)).ravel()) - A
        seg = np.linalg.norm(np.diff(P[outer + outer[:1]], axis=0), axis=1); th = 2 * np.pi * np.r_[0, np.cumsum(seg)[:-1]] / seg.sum(); X = np.zeros((m + nh, 2)); bi = np.array([li[v] for v in outer]); X[bi] = np.stack([np.cos(th), np.sin(th)], 1)
        fr = np.setdiff1d(np.arange(m + nh), bi)
        if len(fr): X[fr] = np.stack([spl.spsolve(L[fr][:, fr].tocsc(), -(L[fr][:, bi] @ X[bi, k])) for k in range(2)], 1)
        out[vs] = (X[:m] * 0.5 + 0.5) * size + np.array([org[0] + slot * size * 1.15, org[1]])
    return out[tt]
def quad_expand(b, m):
    """uvs are stored per Blender loop and the two triangles of a quad share loops: a triangle set that gets its own uvs must hold whole quads (half quads became stretched
    specks / slivers sampling across the texture). Adds the partner triangle of every selected one."""
    tl = b['tri_loop']; first = {}; partner = np.full(len(tl), -1)
    for i, l3 in enumerate(tl):
        k = tuple(sorted(l3))
        for e in ((k[0], k[1]), (k[0], k[2]), (k[1], k[2])):
            j = first.get(e)
            if j is None: first[e] = i
            else: partner[i] = j; partner[j] = i
    out = m.copy(); pm = partner[m]; out[pm[pm >= 0]] = True; return out
def lip_line_tris(b): return quad_expand(b, _lip_line_tris(b))
JAW_ISL = (0.665, 0.012, 0.325, 0.143)   # r4 jaw/neck uv island rectangle (u0, v0, du, dv): free space below the spherical face layout (v < .16), right of the ear islands
def jaw_zone_tris(b):
    """r4 (Max): chin underside, jaw underside and the front/sides of the neck. In the spherical face UV these triangles are nearly radial to the projection centre:
    texel density p10..p90 = .8..3.4x the face median and 25 % of their texels shared with other triangles (the patchy/streaky under-jaw in every view). Whole quads,
    biggest connected piece, no tongue / mouth / eye-bag / ear triangles."""
    import geoclean
    tri = b['tri']; V = b['V']; mats = list(b['mats']); tm = b['tri_mat']; P = V[tri]; c = P.mean(1)
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    V0, _t, A, N0, _sk = geoclean.topo(); tg = geoclean.zone_tongue(V0, N0, A)[tri].any(1)
    ear = (b['w_ears'][tri] > 0.5).any(1)
    m = np.isin(tm, [mats.index('MH_Face'), mats.index('MH_Skin')]) & ~ear & ~tg & (np.abs(c[:, 0]) < float(os.environ.get('JAWUV_X', 0.068))) & (c[:, 2] > float(os.environ.get('JAWUV_ZMIN', -0.012)))
    m &= (c[:, 1] > float(os.environ.get('JAWUV_YMIN', 1.300))) & (((n[:, 1] < float(os.environ.get('JAWUV_NY', -0.30))) & (c[:, 1] < float(os.environ.get('JAWUV_YMAX', 1.402)))) | (c[:, 1] < float(os.environ.get('JAWUV_YNECK', 1.366))))
    m = quad_expand(b, m)
    from scipy.sparse.csgraph import connected_components; import scipy.sparse as sp
    idx = np.nonzero(m)[0]; e = {}
    for k, i in enumerate(idx):
        for a_, b_ in ((0, 1), (1, 2), (2, 0)): e.setdefault(tuple(sorted((tri[i][a_], tri[i][b_]))), []).append(k)
    r_, c_ = [], []
    for l in e.values():
        for x in l[1:]: r_.append(l[0]); c_.append(x)
    G = sp.coo_matrix((np.ones(len(r_)), (r_, c_)), shape=(len(idx), len(idx))); nc, lab = connected_components(G, directed=False)
    big = np.argmax(np.bincount(lab)); out = np.zeros(len(tri), bool); out[idx[lab == big]] = True
    return out
def lscm_uv(V, t):
    """least-squares conformal map of a disk-like patch (Levy 2002), two farthest vertices pinned. Returns (len(t), 3, 2) uv in its own units (metres)."""
    import scipy.sparse as sp, scipy.sparse.linalg as spl
    vid, inv = np.unique(t, return_inverse=True); tt = inv.reshape(-1, 3); n = len(vid); P = V[vid].astype(np.float64)
    rows, cols, vals = [], [], []; r = 0
    for (i, j, k) in tt:
        p0, p1, p2 = P[i], P[j], P[k]; e1 = p1 - p0; e2 = p2 - p0; x = e1 / np.linalg.norm(e1); nrm = np.cross(e1, e2); A2 = np.linalg.norm(nrm); y = np.cross(nrm / A2, x)
        q = [np.array([0.0, 0.0]), np.array([e1 @ x, e1 @ y]), np.array([e2 @ x, e2 @ y])]; s_ = 1.0 / np.sqrt(A2)
        W = [(q[2] - q[1]), (q[0] - q[2]), (q[1] - q[0])]   # complex weights W_j = (x_k - x_l, y_k - y_l)
        for vtx, w in zip((i, j, k), W):
            # real part: sum Wr*u - Wi*v ; imag part: sum Wi*u + Wr*v
            rows += [r, r, r + 1, r + 1]; cols += [vtx, n + vtx, vtx, n + vtx]; vals += [w[0] * s_, -w[1] * s_, w[1] * s_, w[0] * s_]
        r += 2
    M = sp.csr_matrix((vals, (rows, cols)), shape=(r, 2 * n))
    a = int(np.argmax(P[:, 0])); bb = int(np.argmin(P[:, 0])); pin = {a: (0.0, 0.0), bb: (np.linalg.norm(P[a] - P[bb]), 0.0)}
    fixed = np.array([a, bb, n + a, n + bb]); fv = np.array([pin[a][0], pin[bb][0], pin[a][1], pin[bb][1]]); free = np.setdiff1d(np.arange(2 * n), fixed)
    sol = spl.lsqr(M[:, free], -(M[:, fixed] @ fv), atol=1e-12, btol=1e-12, iter_lim=20000)[0]; X = np.zeros(2 * n); X[free] = sol; X[fixed] = fv
    return np.stack([X[:n], X[n:]], 1)[tt]
def jaw_island_uv(b, jz):
    """LSCM of the zone, rotated to its principal axes and scaled uniformly (no anisotropy) into the JAW_ISL rectangle"""
    u0, v0, du, dv = JAW_ISL; t = lscm_uv(b['V'], b['tri'][jz]); pts = t.reshape(-1, 2); c = pts.mean(0); w_, ev = np.linalg.eigh(np.cov((pts - c).T)); R = ev[:, ::-1]
    best = None
    for ang in np.radians(np.arange(0, 180, 5)):   # the rotation that fills the rectangle best
        Rr = R @ np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]]); q_ = (pts - c) @ Rr; lo_ = q_.min(0); hi_ = q_.max(0); k_ = min(du / (hi_[0] - lo_[0]), dv / (hi_[1] - lo_[1]))
        if best is None or k_ > best[0]: best = (k_, Rr)
    q = (pts - c) @ best[1]; lo = q.min(0); hi = q.max(0); k = best[0] * 0.98
    q = (q - (lo + hi) / 2) * k + np.array([u0 + du / 2, v0 + dv / 2]); return q.reshape(-1, 3, 2)
def nose_zone_tris(b, rings_=5): return quad_expand(b, _nose_zone_tris(b, rings_))
def _lip_line_tris(b):
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
    tri = b['tri']; mats = list(b['mats']); tm = b['tri_mat']; n = len(b['V']); skin_t = ~np.isin(tm, [mats.index('MH_Inner'), mats.index('MH_EyeBag')])
    T_ = tri[tm == mats.index('MH_Inner')]; G = sp.coo_matrix((np.ones(2 * len(T_)), (np.r_[T_[:, 0], T_[:, 1]], np.r_[T_[:, 1], T_[:, 2]])), shape=(n, n)); _, lab = connected_components(G, directed=False)
    sv = np.zeros(n, bool); sv[tri[skin_t]] = True; bv = np.zeros(n, bool)
    for l in np.unique(lab[T_[:, 0]]):
        t = T_[lab[T_[:, 0]] == l]
        if len(t) >= 100: bv[np.unique(t)] = True
    bv &= sv; m = skin_t & bv[tri].any(1)
    if os.environ.get('LIPRING2'):   # + triangles whose every vertex is a neighbour of the contact line
        r1 = np.zeros(n, bool); r1[tri[m]] = True; m = m | (skin_t & r1[tri].all(1))
    return m
def nostril_comps(V, tri, tm):
    """r3 Max: the nostril pockets as (inner tris, rim verts, inner-only verts). Jade's base has them as separate MH_Inner components (< 100 tris); Max's
    pockets are joined to the mouth bag, so they are found from the skin boundary loops (8-20 verts) around the nose: pocket = MH_Inner tris reachable from
    the loop through MH_Inner edges within 2.5 loop radii of the loop centre."""
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
    def edges(t): e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e.sort(1); return set(map(tuple, e))
    n = len(V); ii = np.nonzero(tm == 2)[0]; T_ = tri[ii]; G = sp.coo_matrix((np.ones(2 * len(T_)), (np.r_[T_[:, 0], T_[:, 1]], np.r_[T_[:, 1], T_[:, 2]])), shape=(n, n)); _, lab = connected_components(G, directed=False)
    se = edges(tri[~np.isin(tm, [2, 3])]); out = []
    for l in np.unique(lab[T_[:, 0]]):
        t = T_[lab[T_[:, 0]] == l]
        if len(t) < 100: be = np.array(sorted(edges(t) & se)); bv = np.unique(be); out.append((t, bv, np.setdiff1d(np.unique(t), bv)))
    if len(out) == 2: return out
    out = []; sk = ~np.isin(tm, [2, 3]); e = np.concatenate([tri[sk][:, [0, 1]], tri[sk][:, [1, 2]], tri[sk][:, [2, 0]]]); e.sort(1); u, cnt = np.unique(e, axis=0, return_counts=True); be = u[cnt == 1]
    Gb = sp.coo_matrix((np.ones(len(be)), (be[:, 0], be[:, 1])), shape=(n, n)); _, lb = connected_components(Gb, directed=False); bvs = np.unique(be)
    for l in np.unique(lb[bvs]):
        vv = bvs[lb[bvs] == l]
        if not (8 <= len(vv) <= 20): continue
        cen = V[vv].mean(0); rad = np.linalg.norm(V[vv] - cen, axis=1).max()
        if abs(cen[0]) > 0.03 or abs(cen[0]) < 0.003: continue
        tc = np.linalg.norm(V[T_].mean(1) - cen, axis=1) < 2.5 * rad; t = T_[tc]
        if len(t) == 0: continue
        out.append((t, vv, np.setdiff1d(np.unique(t), vv)))
    return out
def _nose_zone_tris(b, rings_=5):
    """skin triangles of the nose-base zone (same rule as tools/sculpt19.py nose, on the base mesh): bool (T,)"""
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
    tri = b['tri']; mats = list(b['mats']); tm = b['tri_mat']; V = b['V']; n = len(V); skin_t = ~np.isin(tm, [mats.index('MH_Inner'), mats.index('MH_EyeBag')])
    def edges(t): e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e.sort(1); return set(map(tuple, e))
    T_ = tri[tm == mats.index('MH_Inner')]; G = sp.coo_matrix((np.ones(2 * len(T_)), (np.r_[T_[:, 0], T_[:, 1]], np.r_[T_[:, 1], T_[:, 2]])), shape=(n, n)); _, lab = connected_components(G, directed=False)
    se = edges(tri[skin_t]); es_ = np.array(sorted(se)); As = sp.coo_matrix((np.ones(len(es_)), (es_[:, 0], es_[:, 1])), shape=(n, n)).tocsr(); As = As + As.T; zone = np.zeros(n, bool)
    for t, bv, _iv in nostril_comps(V, tri, tm):   # r3 Max: shared pocket finder
        z = np.zeros(n, bool); z[bv] = True
        for _ in range(rings_): z = z | (As @ z.astype(np.float64) > 0)
        zone |= z & (V[:, 1] < V[bv, 1].max() + 0.0015)
    zt = skin_t & zone[tri].all(1); zi = np.nonzero(zt)[0]; em = {}   # only the big edge-connected patches (stray triangles got their own uv slot outside the island: brown specks)
    for k, t3 in zip(zi, tri[zi]):
        for a_, b_ in ((t3[0], t3[1]), (t3[1], t3[2]), (t3[2], t3[0])): em.setdefault((min(a_, b_), max(a_, b_)), []).append(k)
    pr = np.array([(v[0], v[1]) for v in em.values() if len(v) == 2]); G2 = sp.coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(tri), len(tri))); _, l2 = connected_components(G2, directed=False)
    cnt = np.bincount(l2[zi], minlength=l2.max() + 1); zt[zi] = cnt[l2[zi]] >= 40
    return zt
def new_uvs(D):
    """per-corner UVs for Body (cylindrical face + ear islands + swatches) and Eyes (azimuthal per eye). returns body_uv (3T,2), eye_uv (3Te,2)"""
    b = D['Body']; tri = b['tri']; V = b['V'].copy(); mats = list(b['mats']); mat = b['tri_mat']
    # UVs are taken from an UNFOLDED pose (eyes closed, mouth half open) so the upper-lid fold and the inner lips get their own texels (blink / open mouth do not smear)
    kn = list(b['key_names'])
    for k, w in UV_POSE.items(): V = V + w * (b['keys'][kn.index(k)] - b['keys'][0])
    P = V[tri]                                    # T,3,3
    th = np.arctan2(P[..., 0], P[..., 2] - AXZ)   # 0 = front, + = model's left
    # seam at the back: make each triangle continuous
    span = th.max(1) - th.min(1); wrap = span > np.pi
    th = np.where(wrap[:, None] & (th < 0), th + 2 * np.pi, th)
    phi = np.degrees(np.arctan2(P[..., 1] - YC, np.sqrt(P[..., 0] ** 2 + (P[..., 2] - AXZ) ** 2)))
    u = 0.5 + th / (2 * np.pi); v = V0_ + (1 - V0_) * np.interp(phi, PHI_X, PHI_V)
    uv = np.stack([u, v], -1)
    old = b['loop_uv'][b['tri_loop']]             # T,3,2
    ear = (b['w_ears'][tri] > 0.5).all(1); left = P[..., 0].mean(1) > 0
    for side, u0 in ((left, 0.36), (~left, 0.52)):
        m = ear & side; o = old[m]; lo = o.reshape(-1, 2).min(0); hi = o.reshape(-1, 2).max(0)
        uv[m] = (o - lo) / (hi - lo) * [0.12, 0.11] + [u0, 0.02]
    isface = mat == mats.index('MH_Face')
    body = (mat == mats.index('MH_Skin')) & ~ear
    nostril = (mat == mats.index('MH_Inner')) & (b['V'][tri][:, :, 1].min(1) > 1.42)   # nostril interiors keep the skin UV (textured by the fit, soft shading instead of a flat dark slit)
    uv[body] = SW['body']; uv[mat == mats.index('MH_EyeBag')] = SW['eyebag']; uv[mat == mats.index('MH_Inner')] = SW['inner']   # r17: nostril-interior texturing reverted (it also textured the tear-duct lining: pale flaps and white specks at the eyes, ragged nose base)
    if os.environ.get('NOSEUV'):   # r19: the nose base (nostril openings + 3 rings below the wing line: the membrane of sculpt19 'nose') gets its OWN uv island
        # (u .70-.94, v .02-.13; planar, seen from 35 deg below). In the spherical layout its folded sill triangles shared texels with visible skin (pale shards under the nostrils).
        nz = nose_zone_tris(b); uv[nz] = tutte_uv(b['V'], tri[nz], (0.70, 0.02), 0.105)
        uv[lip_line_tris(b)] = np.array([0.975, 0.03])   # r19: the lip-contact triangles (first ring round the mouth bag) all sample ONE swatch = the drawn parting-line colour (their folded texels overlapped lip highlights: white line in the parting)
    if os.environ.get('JAWUV'):   # r4: chin/jaw underside + neck front get their own overlap-free island (see jaw_zone_tris)
        jz = jaw_zone_tris(b); uv[jz] = jaw_island_uv(b, jz)
    e = D['Eyes']; E = e['V']; et = e['tri']; euv = np.zeros((len(et), 3, 2))
    for s, u0 in ((1, 0.25), (-1, 0.75)):
        vm = E[:, 0] * s > 0; c = E[vm].mean(0); d = E - c; r = np.linalg.norm(d, axis=1) + 1e-9
        al = np.arccos(np.clip(d[:, 2] / r, -1, 1)); ph = np.arctan2(d[:, 1], d[:, 0])
        q = np.stack([u0 + 0.24 * (al / np.pi) * np.cos(ph), 0.5 + 0.48 * (al / np.pi) * np.sin(ph)], 1)
        tm = vm[et].all(1); euv[tm] = q[et[tm]]
    return uv.reshape(-1, 2).astype(np.float32), euv.reshape(-1, 2).astype(np.float32), dict(face=isface, ear=ear, body=body)
def defreckle(bgr, m):
    med = cv2.medianBlur(bgr, 11); g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.int16); gm = cv2.cvtColor(med, cv2.COLOR_BGR2GRAY).astype(np.int16)
    feat = cv2.dilate((m['dark'] | m['sclera'] | m['lips'] | ~m['face']).astype(np.uint8), np.ones((13, 13), np.uint8)).astype(bool)
    spot = ((gm - g) > 5) & ~feat
    spot = cv2.dilate(spot.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    out = bgr.copy(); out[spot] = med[spot]
    return out, spot
def target(view):
    """dict: img (defreckled, float RGB 0..1 tensor), face/bg/other masks, w_photo (0 on hair strands crossing the face), lm"""
    bgr = cv2.imread(f'{R2}/{view}.png'); m = cmasks(bgr); img, spot = defreckle(bgr, m)
    p = f'{W15}/metric/ref/{view}_mp.npy'; lm = np.load(p) if os.path.exists(p) and 'profile' not in view else None
    H, W = bgr.shape[:2]; zone = np.zeros((H, W), np.uint8)
    if lm is not None:
        for idx, dil in ((BROW[:10], 14), (BROW[10:], 14), (EYE_L, 30), (EYE_R, 30)):
            z = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(z, cv2.convexHull(lm[idx, :2].astype(np.int32)), 1); zone |= cv2.dilate(z, np.ones((dil, dil), np.uint8))
        nz = np.zeros((H, W), np.uint8); cv2.circle(nz, (int(lm[2, 0]), int(lm[2, 1])), 40, 1, -1); zone |= nz   # nostrils
    else:
        rows = m['face'][404:665]; cx = np.nonzero(rows.any(0))[0]
        if 'profile_l' in view: zone[320:450, cx.min():cx.min() + 150] = 1
        else: zone[320:450, cx.max() - 150:cx.max()] = 1
    # strands: dark pixels in the face connected to the hair, outside the brow/eye zones
    dk = (m['dark'] | m['other']).astype(np.uint8); dk[zone > 0] = 0
    n, lab = cv2.connectedComponents(dk, connectivity=8)
    hair_labels = np.unique(lab[m['other'] & (zone == 0)])
    strand = np.isin(lab, hair_labels[hair_labels > 0]) & m['face']
    strand = cv2.dilate(strand.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
    edge_other = cv2.dilate(m['other'].astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    w = (m['face'] & ~strand & ~edge_other).astype(np.float32)
    # eye opening (visible eyeball): sclera + iris blob (lash lines removed by an opening), per reference view
    op = cv2.morphologyEx((m['dark'] & zone.astype(bool)).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    eyebox = np.zeros((H, W), np.uint8)
    if lm is not None:
        for idx in (EYE_L, EYE_R):
            z = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(z, cv2.convexHull(lm[idx, :2].astype(np.int32)), 1); eyebox |= cv2.dilate(z, np.ones((25, 25), np.uint8))
    else: eyebox = zone.copy(); eyebox[:375] = 0
    eye = cv2.morphologyEx(((m['sclera'] | (op > 0)) & (eyebox > 0)).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33)))
    eye_in = cv2.erode(eye, np.ones((5, 5), np.uint8)); lash = (m['dark'] & (eyebox > 0)).astype(np.uint8)
    eye_out = (cv2.dilate(eye | lash, np.ones((7, 7), np.uint8)) == 0) & m['face']
    return dict(view=view, eye_in=eye_in > 0, eye_out=eye_out, img=T(img[..., ::-1].copy() / 255.0), raw=bgr, face=m['face'], bg=m['bg'], other=m['other'], w=w, lm=lm, zone=zone > 0, masks=m)
def sh9(n):
    x, y, z = n[..., 0], n[..., 1], n[..., 2]
    return torch.stack([torch.ones_like(x), y, z, x, x * y, y * z, 3 * z * z - 1, x * z, x * x - y * y], -1)
def vnormals(V, tri, zero_unused=False):
    f = torch.linalg.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]])
    n = torch.zeros_like(V); n = n.index_add(0, tri[:, 0], f).index_add(0, tri[:, 1], f).index_add(0, tri[:, 2], f)
    used = torch.zeros(len(V), device=V.device).index_fill(0, tri.reshape(-1), 1.0)[:, None]   # vertices of no triangle (bag-only): zero normal, and no 1/0 gradient
    # bag-only vertices get a constant forward normal (never zero: a zero normal interpolated across a triangle makes normalize() gradients explode)
    out = F.normalize(n + (1 - used) * torch.tensor([0.0, 0.0, 1.0], device=V.device), dim=1)
    return out if not zero_unused else out * used
def rot_xy(pitch, yaw):
    cy, sy, cp, sp = torch.cos(yaw), torch.sin(yaw), torch.cos(pitch), torch.sin(pitch); o = torch.zeros_like(yaw); l = torch.ones_like(yaw)
    Ry = torch.stack([cy, o, sy, o, l, o, -sy, o, cy]).reshape(3, 3); Rx = torch.stack([l, o, o, o, cp, -sp, o, sp, cp]).reshape(3, 3)
    return Ry @ Rx
class Scene:
    """Body (deformable) + Eyes (rigid per eye, per-view gaze). One raster pass; skin = tex * SH(view normal) in linear, eyes unlit."""
    def __init__(s, npz, shapes=None):
        s.D = load(npz); b = s.D['Body']; e = s.D['Eyes']
        s.V0 = T(b['V']); s.nb = len(b['V'])
        if shapes:
            kn = list(b['key_names']); d = np.zeros_like(b['V'])
            for k, w in shapes.items(): d += w * (b['keys'][kn.index(k)] - b['keys'][0])
            s.dshape = T(d)
        else: s.dshape = None
        s.btri = T(b['tri'], torch.int64); s.E0 = T(e['V']); s.etri = T(e['tri'], torch.int64)
        buv, euv, s.cls = new_uvs(s.D); s.buv = T(buv); s.euv = T(euv)
        nT = len(b['tri']); nE = len(e['tri'])
        # corner-expanded mesh: positions gathered from [body verts ; eye verts]
        s.vid = torch.cat([s.btri.reshape(-1), s.etri.reshape(-1) + s.nb]); s.ctri = torch.arange((nT + nE) * 3, device=DEV, dtype=torch.int32).reshape(-1, 3)
        s.cuv = torch.cat([s.buv, s.euv]); s.is_eye_tri = torch.cat([torch.zeros(nT, device=DEV), torch.ones(nE, device=DEV)])
        mats = list(b['mats']); mm = b['tri_mat']
        s.tri_inner = T(np.isin(mm, [mats.index('MH_Inner'), mats.index('MH_EyeBag')]).astype(np.float32))
        s.tri_eyebag = torch.cat([T((mm == mats.index('MH_EyeBag')).astype(np.float32)), torch.zeros(len(e['tri']), device=DEV)])   # Max: eye-socket lining drawn double-sided (no cull)
        s.ntri = s.btri[s.tri_inner < 0.5]   # normals from skin triangles only: the hidden mouth/eye bags hang off the lip and lid edges and would bend those normals inward (Blender/Godot cannot reproduce that)
        s.eye_side = T((e['V'][:, 0] > 0).astype(np.float32))    # 1 = model's left (+x)
        s.ec0 = torch.stack([s.E0[s.eye_side > 0.5].mean(0), s.E0[s.eye_side < 0.5].mean(0)])
        # shared-vertex topology for the position-only (antialias) pass
        s.ptri = torch.cat([s.btri, s.etri + s.nb]).int()
    def eyes(s, ec, es, gaze):
        """ec (2,3) centres, es (2,) scale, gaze (2,) pitch,yaw (rad) shared by both eyes"""
        R = rot_xy(gaze[0], gaze[1]); out = torch.zeros_like(s.E0)
        for i, m in enumerate((s.eye_side > 0.5, s.eye_side < 0.5)):
            out = torch.where(m[:, None], (s.E0 - s.ec0[i]) * es[i] @ R.T + ec[i], out)
        return out
    def render(s, Vb, Ve, cam, tex, etex, sh, res=1024, sw=None):
        """returns color (H,W,3 sRGB), skin soft mask, eye soft mask, raster"""
        V = torch.cat([Vb, Ve]); clip, pix, _ = project(V, cam, res)
        c = clip.clone(); c[:, 1] = -c[:, 1]
        B = cam_basis(cam['yaw'], cam['pitch'], cam['roll'])
        # back-face culling like the Godot material (cull_back): the back of the lips / lid folds sits <1 mm behind the front skin, shares its texels,
        # and without culling it wins the depth test in places and gets shaded with an inward normal (the "orange triangles" and torn lids of r15)
        with torch.no_grad():
            fnz = (torch.cross(V[s.ptri[:, 1]] - V[s.ptri[:, 0]], V[s.ptri[:, 2]] - V[s.ptri[:, 0]], dim=1) @ B.T)[:, 2]
            keep = torch.nonzero((fnz > 0) | (s.is_eye_tri > 0.5))[:, 0]   # (Max: tried no-cull on the eye-socket lining: the profile "hole" is the dark socket swatch, not a gap; reverted)
        ptri = s.ptri[keep]; ctri = s.ctri[keep]; is_eye_t = s.is_eye_tri[keep]
        rast, db = dr.rasterize(ctx(), c[None], ptri, (res, res))
        tl = (rast[0, ..., 3].long() - 1).clamp(min=0); tid = keep[tl]; cov = (rast[..., 3:4] > 0).float()
        uv, uvd = dr.interpolate(s.cuv[None], rast, ctri, rast_db=db, diff_attrs='all')
        nb = vnormals(Vb, s.ntri); nrm = torch.cat([nb, torch.zeros_like(Ve)])
        nv, _ = dr.interpolate((nrm @ B.T)[None], rast, ptri); nv = F.normalize(nv, dim=-1)
        is_eye = is_eye_t[tl][None, ..., None] * cov
        alb = dr.texture(tex[None], uv, uvd, filter_mode='linear-mipmap-linear', boundary_mode='wrap', max_mip_level=2)
        shade = (sh9(nv)[..., None] * sh[None, None, None]).sum(-2)          # sh: (9,3)
        skin = lin2srgb(srgb2lin(alb.clamp(0, 1)) * shade.clamp(min=0.0))
        eye = dr.texture(etex[None], uv, uvd, filter_mode='linear-mipmap-linear', boundary_mode='clamp', max_mip_level=4)
        col = torch.where(is_eye > 0.5, eye, skin) * cov
        col = dr.antialias(col, rast, c[None], ptri)
        m_all = dr.antialias(cov, rast, c[None], ptri)
        m_eye = dr.antialias(is_eye, rast, c[None], ptri)
        rast_g = rast.clone(); rast_g[..., 3] = torch.where(rast[..., 3] > 0, (tid + 1).float()[None], rast[..., 3])   # global triangle ids for callers
        return col[0], m_all[0, ..., 0], m_eye[0, ..., 0], dict(rast=rast_g, uv=uv, tid=tid, cov=cov[0, ..., 0], pix=pix, nz=torch.where(is_eye[0, ..., 0] > 0.5, torch.ones_like(nv[0, ..., 2]), nv[0, ..., 2]))
def precond(V0, tri, free_w, lam):
    """dense (I + lam L)^-1 on vertices with free_w > 0 (uniform graph Laplacian)"""
    idx = torch.nonzero(free_w > 0)[:, 0]; n = len(idx); remap = -torch.ones(len(V0), dtype=torch.long, device=DEV); remap[idx] = torch.arange(n, device=DEV)
    e = torch.cat([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); e = remap[e]; e = e[(e >= 0).all(1)]
    A = torch.zeros(n, n, device=DEV, dtype=torch.float64); A[e[:, 0], e[:, 1]] = 1; A[e[:, 1], e[:, 0]] = 1
    L = torch.diag(A.sum(1)) - A
    Minv = torch.linalg.inv(torch.eye(n, device=DEV, dtype=torch.float64) + lam * L).float()
    return idx, Minv, L.float()


def strand_mask(clean, eye_in):
    """r17: thin near-black hair wisps drawn over skin (curtain strands across brow tails and temples). Thin = removed by a 5 px opening; brows and lid lines are thicker and stay."""
    dk = (clean.max(-1) < 125).astype(np.uint8); thick = cv2.morphologyEx(dk, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    st_ = dk & (1 - cv2.dilate(thick, np.ones((7, 7), np.uint8))) & (1 - cv2.dilate(eye_in.astype(np.uint8), np.ones((23, 23), np.uint8)))
    return cv2.dilate(st_, np.ones((5, 5), np.uint8))
