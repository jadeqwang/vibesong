# liprim21.py TAG [post] [key=val ...] : r21 mouth. LIP CONTACT RIM REBUILD on the lip edge-loop grid, in the neutral AND in every x_ key (same rule in every pose).
# Probe (tmp/r21_mouth/sect.py, loops.py): the mouth is 13 concentric 38-vertex edge loops. Outer loops A..G (A = 3.5 mm from the parting), H = the contact loop,
# inner loops I..M. In the wrapped base AND the fit: (1) the lower lip ends in a thin FLANGE (loops E..H packed in 0.5 mm, sticking 2.5 mm forward over a recessed
# lip = the 'dent in the lower lip' + the ragged dark seam); (2) the lower inner sheet I..M (skin class) hangs DOWN inside the lip/chin like a curtain and comes out
# through the chin skin (tick under the lower lip in 3/4; in x_sing it lies along / in front of the lower lip = ragged pale rim, black sliver in 3/4 sing);
# (3) the keys' deltas for these loops were never constrained (fit masked the mouth).
# Rebuild, per column of the grid, in a pose-local frame (e = unit(A - H) 'away from the parting', n = outward normal):
#   H  closed poses: both half-loops on ONE smooth groove-bottom curve (function of x) = sealed by construction; open poses: the pose's H, lightly smoothed
#   G  = H + depth*n + half*e   (the groove wall: the parting line is a real groove 'depth' deep and 2*'half' high; when the mouth opens the wall turns inwards)
#   F..B on a smooth bulged curve A -> G (lower: authored convex profile, no flange / dent; upper: the measured bulge of the fit)
#   inner rows (lower I..M, upper I; skin-class only, the bag is mouth20's sock): d_k along the lip away from H, then t_k BEHIND the outer surface (ray hit) =
#       a lip of real thickness; never in front of the skin in any pose
# stage 'pre' (default; after mouthpoke, before mouth20.py; backups TAG_fit_prerim.npz / TAG_xkeys_prerim.npz) ; stage 'post' (after mouth20.py / eyekeys20:
# the open keys were warped onto the drawn opening: same rebuild again on the warped A / H; backups *_prerim2.npz). Writes build/TAG_rim21.npz (grid + gum tris).
import sys, os, shutil
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
import numpy as np
from collections import defaultdict
W15 = '/home/jade/Documents/vibesong/work/jade_r15'
TAG = sys.argv[1]; POST = 'post' in sys.argv; A_ = dict(a.split('=') for a in sys.argv[2:] if '=' in a)
DEPTH = float(A_.get('depth', 0.0008)); HALF = float(A_.get('half', 0.00025)); BULGE = float(A_.get('bulge', 0.14)); SKEW = float(A_.get('skew', 0.6)); TUCK = float(A_.get('tuck', 0.0001))
CORN = float(A_.get('corn', 0.008)); THICK = float(A_.get('thick', 1.0)); SM_H = int(A_.get('smh', 2)); KEYS = A_.get('keys', 'x_blink,x_smile,x_sing,x_surprised').split(',')
FR = [float(v) for v in A_.get('fr', '0.84,0.70,0.55,0.38,0.20').split(',')]          # arc fractions A->G of rings F,E,D,C,B (G = 1, A = 0)
ROWS = [(0.0004, 0.0018), (0.0016, 0.0032), (0.0032, 0.0044), (0.0050, 0.0052), (0.0070, 0.0060)]   # inner rows I..M: (distance along the lip away from H, depth behind the outer skin) m
b = np.load(f'{W15}/build/r13d_base.npz', allow_pickle=True); tri = b['Body/tri']; tm = b['Body/tri_mat']; V0 = b['Body/V'].astype(np.float64); tp = b['Body/tri_poly']; N = len(V0)
mats = [str(m) for m in b['Body/mats']]; inner_t = tm == mats.index('MH_Inner'); skin_t = np.isin(tm, [mats.index('MH_Skin'), mats.index('MH_Face')])
# ---------------- grid from the quad topology
pe = defaultdict(lambda: defaultdict(int))
for t, p in zip(tri, tp):
    for a, c in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): pe[p][(min(a, c), max(a, c))] += 1
adj = defaultdict(set); polys_of = defaultdict(set)
for p, d in pe.items():
    for (a, c), n_ in d.items():
        if n_ == 1: adj[a].add(c); adj[c].add(a); polys_of[a].add(p); polys_of[c].add(p)
def edgep(x, y): return {p for p in polys_of[x] & polys_of[y] if pe[p].get((min(x, y), max(x, y))) == 1}
def straight(prev, cur):
    c = [n_ for n_ in adj[cur] if n_ != prev and not (edgep(cur, n_) & edgep(cur, prev))]; return c[0] if len(c) == 1 else None
def walk(a, nxt, nmax=200, loop=True):
    out = [a, nxt]
    while len(out) < nmax:
        n_ = straight(out[-2], out[-1])
        if n_ is None or n_ == out[0]: break
        out.append(n_)
    return out
H0 = 537; nb = [n_ for n_ in adj[H0] if V0[n_, 0] < -1e-4 and abs(V0[n_, 1] - V0[H0, 1]) < 0.002 and n_ not in (520, 554)]
HL = walk(H0, nb[0]); NC = len(HL); assert NC == 38, NC
iv = np.zeros(N, bool); iv[tri[inner_t]] = True; sv = np.zeros(N, bool); sv[tri[skin_t]] = True
OUT = np.zeros((NC, 8), int); INN = np.zeros((NC, 5), int)   # OUT[c] = G,F,E,D,C,B,A,Z ; INN[c] = I,J,K,L,M
for c, h in enumerate(HL):
    seqs = [walk(h, n_, 9) for n_ in adj[h] if n_ not in HL]; assert len(seqs) == 2, (h, len(seqs))
    isin = [iv[s[1:6]].any() for s in seqs]; assert isin[0] != isin[1], (h, isin)
    o = seqs[1] if isin[0] else seqs[0]; i_ = seqs[0] if isin[0] else seqs[1]; OUT[c] = o[1:9]; INN[c] = i_[1:6]
import scipy.sparse as _sp; from scipy.sparse.csgraph import connected_components as _cc
_S = tri[skin_t]; _, _sl = _cc(_sp.coo_matrix((np.ones(3 * len(_S)), (_S.reshape(-1), np.roll(_S, -1, 1).reshape(-1))), shape=(N, N)), directed=False); _u = np.unique(_S); mainv = np.zeros(N, bool); mainv[_u] = _sl[_u] == np.bincount(_sl[_u]).argmax()
# only the MAIN skin component (upper columns 5-7 / 31-33 carry small interior skin islands on rows K..M: mouth20 parks those behind the back wall)
hidden = np.zeros(N, bool); hid_rows = mainv[INN].copy()   # (a 'contiguous from row I' rule dropped rows K, L of column 16 behind a bag-only J vertex: they stayed hanging and poked out as a grey shard at the corner)            # inner-row vertices that carry skin-class triangles (the bag-only ones belong to mouth20's sock)
hidden[INN[hid_rows]] = True
gum = skin_t & hidden[tri].any(1)                          # skin-class triangles of the hidden inner sheet (+ the H-I strips)
yA = V0[OUT[:, 6], 1]; yH = V0[HL, 1]; low0 = yA < yH      # lower half (base pose)
xc_lo, xc_hi = V0[HL, 0].min(), V0[HL, 0].max()
# outer-surface triangles for the ray test: skin, not touching hidden vertices, near the mouth
def outer_set(P):
    c = P[tri].mean(1); return np.nonzero(skin_t & ~hidden[tri].any(1) & (np.abs(c[:, 0]) < 0.05) & (c[:, 1] > P[HL, 1].min() - 0.035) & (c[:, 1] < P[HL, 1].max() + 0.03) & (c[:, 2] > 0.04))[0]
def ray_hit(P, ot, q, n_):
    """signed distance lam along n from q to the outer surface nearest to q (|lam| < 15 mm); nan when the line misses"""
    T0 = P[tri[ot, 0]]; E1 = P[tri[ot, 1]] - T0; E2 = P[tri[ot, 2]] - T0; out = np.full(len(q), np.nan)
    for k in range(len(q)):
        d = n_[k]; pv = np.cross(d, E2); det = (E1 * pv).sum(1); ok = np.abs(det) > 1e-14; inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        tv = q[k] - T0; u = (tv * pv).sum(1) * inv; qv = np.cross(tv, E1); v = (qv * d).sum(1) * inv; lam = (E2 * qv).sum(1) * inv
        hit = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (np.abs(lam) < 0.015)
        if hit.any(): out[k] = lam[hit][np.argmin(np.abs(lam[hit]))]
    return out
def csmooth(a, it, w=None):   # smoothing along the closed loop
    a = a.copy()
    for _ in range(it):
        m = 0.25 * np.roll(a, 1, 0) + 0.5 * a + 0.25 * np.roll(a, -1, 0); a = m if w is None else a + w[:, None] * (m - a)
    return a
def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def rebuild(P, name):
    P0 = P.copy()
    P = P.copy(); A = P[OUT[:, 6]]; Hc = P[HL].copy()
    up = ~low0; lowc = low0
    # open or closed: vertical distance between the half-loops over the middle 10 mm
    xs = np.linspace(-0.006, 0.006, 13); o_u = np.argsort(Hc[up, 0]); o_l = np.argsort(Hc[lowc, 0])
    gap = np.interp(xs, Hc[up, 0][o_u], Hc[up, 1][o_u]) - np.interp(xs, Hc[lowc, 0][o_l], Hc[lowc, 1][o_l]); opened = float(np.mean(gap)) > 0.0015
    scx = np.clip((np.minimum(Hc[:, 0] - Hc[:, 0].min(), Hc[:, 0].max() - Hc[:, 0]) / CORN), 0, 1); scx = scx * scx * (3 - 2 * scx)   # 0 at the mouth corners
    # outward normal per column from the A loop tangent x chord, smoothed along the loop
    tl = np.roll(A, -1, 0) - np.roll(A, 1, 0); e = unit(A - Hc); n_ = np.cross(tl, e); n_ = unit(n_); n_ *= np.sign(n_[:, 2:3] + 1e-9); n_ = unit(csmooth(n_, 3))
    if not opened:
        # one groove-bottom curve for both half-loops (smooth functions of x): y from all H vertices, z from the upper half (the lower flange is the defect)
        import numpy.polynomial.polynomial as Pn
        xa = Hc[:, 0]; span = xa.max() - xa.min(); xn = lambda x: (x - xa.mean()) / (span / 2)
        cy = Pn.polyfit(xn(xa), Hc[:, 1], 6); cz = Pn.polyfit(xn(xa[up]), Hc[up, 2], 6)
        nh = unit(np.stack([n_[up, 0], np.zeros(up.sum()), n_[up, 2]], 1)); cnx = Pn.polyfit(xn(xa[up]), nh[:, 0], 5)
        yy = Pn.polyval(xn(xa), cy); zz = Pn.polyval(xn(xa), cz); nx = np.clip(Pn.polyval(xn(xa), cnx), -0.95, 0.95); nhh = np.stack([nx, np.zeros(NC), np.sqrt(1 - nx * nx)], 1)
        Hn = np.stack([xa, yy, zz], 1) - DEPTH * scx[:, None] * nhh
        Hn[lowc] += scx[lowc, None] * np.array([0.0, TUCK, -1.5 * TUCK])   # the lower rim tucks a hair above / behind the upper one: no slit between two differently sampled polylines
    else:
        Hn = Hc.copy()
        for hm in (up, lowc):   # light smoothing inside each half-loop (ends fixed)
            idx = np.nonzero(hm)[0]; idx = idx[np.argsort(Hc[idx, 0])]; a = Hn[idx]
            for _ in range(SM_H): a[1:-1] = 0.25 * a[:-2] + 0.5 * a[1:-1] + 0.25 * a[2:]
            Hn[idx] = a
    if opened:   # the commissure: in the warped open keys the H loop zig-zags outside the real corner of the opening (holes, gum showing on the cheek): relax it along the closed loop
        wc = (1 - scx)[:, None]
        for _ in range(int(A_.get('cornit', 12))): Hn = Hn + 0.6 * wc * (0.5 * (np.roll(Hn, 1, 0) + np.roll(Hn, -1, 0)) - Hn)
    M24C = (not opened) and bool(os.environ.get('M24_CORNER'))
    if M24C:   # r23 closed mouth (unset = n5): at the commissures the one-curve H lay 0.3-0.9 mm OUTSIDE the A loop (below its lower side), so the ring columns crossed: folded / back-facing
        # sliver triangles = the pale flaps and flecks on the parting line near the corners. H is clamped INSIDE the A loop (at least _f of the local A-loop height away from either side),
        # z eased onto the A loop's mid surface at the corners, and the fitted (tangled) commissure is no longer blended back in (cblend off).
        # v2 (pose-following): corner column ic = x-extreme of the A loop in the BASE pose; chords j = A[ic+j] -> A[ic-j] (opposite columns), their midpoints = the medial line of the
        # loop. Each H near a corner is projected on the medial line (arc s, never closer to the loop end than _smin chords), then clamped on the local chord to [_f, 1 - _f].
        _f = float(os.environ.get('M24_CORNER_F', 0.3)); _smin = float(os.environ.get('M24_CORNER_SMIN', 3.0)); _J = int(os.environ.get('M24_CORNER_J', 9)); _Ab = V0[OUT[:, 6], 0]; _H0 = Hn.copy()
        for _ic in (int(np.argmin(_Ab)), int(np.argmax(_Ab))):
            _L = np.stack([A[(_ic + j) % NC] for j in range(_J + 1)]); _U = np.stack([A[(_ic - j) % NC] for j in range(_J + 1)])
            if _L[2:6, 1].mean() > _U[2:6, 1].mean(): _L, _U = _U, _L
            _M = 0.5 * (_L + _U)
            for c_ in sorted({(_ic + j) % NC for j in range(-_J + 1, _J)}):
                h_ = _H0[c_]; best = (1e9, 0.0)
                for j in range(_J):
                    d_ = _M[j + 1] - _M[j]; tau = float(np.clip(((h_ - _M[j]) * d_).sum() / max((d_ * d_).sum(), 1e-12), 0, 1)); dist = float(np.linalg.norm(h_ - (_M[j] + tau * d_)))
                    if dist < best[0]: best = (dist, j + tau)
                s_ = max(best[1], _smin); j = min(int(s_), _J - 1); tau = s_ - j; Lc = _L[j] + tau * (_L[j + 1] - _L[j]); Uc = _U[j] + tau * (_U[j + 1] - _U[j]); d_ = Uc - Lc
                t_ = float(np.clip(((h_ - Lc) * d_).sum() / max((d_ * d_).sum(), 1e-12), _f, 1 - _f)); tg = Lc + t_ * d_
                w_ = float(np.clip((_J - 1 - s_) / 2.0, 0, 1)); w_ = w_ * w_ * (3 - 2 * w_); wz = float(np.clip((5.0 - s_) / 2.0, 0, 1)); wz = wz * wz * (3 - 2 * wz)
                Hn[c_, :2] = h_[:2] + w_ * (tg[:2] - h_[:2]); Hn[c_, 2] = h_[2] + wz * (tg[2] - 0.0002 - h_[2])
        yy = _H0[:, 1]; zz = _H0[:, 2]; _y = Hn[:, 1]
        print(f'LIPRIM21 {TAG} {name} M24_CORNER: H moved mm max {np.linalg.norm(Hn - _H0, axis=1).max() * 1000:.2f} cols clamped {int((np.abs(_y - yy) > 1e-5).sum())}', flush=True)
    e = unit(A - Hn); n_ = unit(n_ - (n_ * e).sum(1, keepdims=True) * e)
    G = Hn + (DEPTH * n_ + HALF * e) * scx[:, None]
    ch = A - G; h = np.linalg.norm(ch, axis=1, keepdims=True)
    # measured bulge of the existing column over the chord A->G (upper lip keeps its fitted fullness, smoothed along the loop); lower lip: authored
    old = P[OUT[:, :6]]; rel = old - G[:, None]; sgn = (rel * n_[:, None]).sum(2); meas = np.clip(sgn[:, 1:].max(1), 0, None) / h[:, 0]; meas = np.clip(csmooth(meas[:, None], 2)[:, 0], 0.03, 0.25)
    lowness = np.clip((Hn[:, 1] - A[:, 1]) / (np.linalg.norm(A - Hn, axis=1) + 1e-9), 0, 1)   # 1 on the lower lip, 0 at the corners / upper lip
    upness = np.clip((A[:, 1] - Hn[:, 1]) / (np.linalg.norm(A - Hn, axis=1) + 1e-9), 0, 1)
    beta = lowness * BULGE + upness * meas + (1 - lowness - upness).clip(0, 1) * 0.05
    sk = lowness * SKEW + (1 - lowness) * 1.0
    P[HL] = Hn; P[OUT[:, 0]] = G
    for r, f in enumerate(FR):           # rings F,E,D,C,B at arc fraction f (0 = A, 1 = G)
        sh = (f ** 1.0) * ((1 - f) ** sk); smax = (1.0 / (1.0 + sk)) ** 1.0 * ((sk / (1.0 + sk)) ** sk); bb = sh / smax
        P[OUT[:, r + 1]] = A + (G - A) * f + n_ * (beta * h[:, 0] * bb)[:, None]
    if opened and POST and os.environ.get('M23_ROLL'):   # r22 open mouths (unset = m5): the rim texels of rings H, G (fading in F) carry the dark closed-mouth parting line; in an open pose they unrolled into a
        # 2.5 mm dark-peach band inside the lips + made the opening smaller than drawn. Open poses now ROLL the rim: ring F sits on the drawn opening edge, G and H tuck behind it inside the lip.
        _rb = float(os.environ.get('M23_ROLL_BACK', 0.0012)); _f0 = FR[0]; _R = Hn.copy()
        _wt = float(os.environ.get('M23_WIDE', 0)); _dc = np.minimum(Hc[:, 0] - Hc[:, 0].min(), Hc[:, 0].max() - Hc[:, 0]) / float(os.environ.get('M23_WIDE_MM', 0.014))
        if _wt > 0: _t = _wt * (1 - np.clip(_dc, 0, 1)) ** float(os.environ.get('M23_WIDE_POW', 1.0)); _t = csmooth(_t[:, None], 2)[:, 0]; _R = _R + _t[:, None] * (A - _R)   # M23_WIDE: beside the corners the drawn lip is 1-2 mm thin but the rings A..F spread over 4 mm (peach side walls inside the opening): the rim moves towards the A loop there
        _ch = A - _R; _h = np.linalg.norm(_ch, axis=1)
        P[OUT[:, 1]] = _R
        for r, f in enumerate(FR[1:]):
            ff = f / _f0; sh = ff * ((1 - ff) ** sk); smax = (1.0 / (1.0 + sk)) * ((sk / (1.0 + sk)) ** sk); P[OUT[:, r + 2]] = A + (_R - A) * ff + n_ * (beta * _h * sh / smax)[:, None]
        G = _R + scx[:, None] * (-0.7 * _rb * n_ + 0.25 * _rb * e); Hn = _R + scx[:, None] * (-1.6 * _rb * n_ + 0.5 * _rb * e); P[OUT[:, 0]] = G; P[HL] = Hn
    dl = np.minimum(Hc[:, 0] - Hc[:, 0].min(), Hc[:, 0].max() - Hc[:, 0]) / CORN; wb = np.clip((dl - 0.15) / 0.35, 0, 1); wb = wb * wb * (3 - 2 * wb)
    if not opened and float(A_.get('cblend', 1)) > 0 and not M24C:   # closed poses: at the commissure (last 4 mm) the fitted geometry stays: the one-curve H there crossed the A loop (folded rim, hole, gum triangle showing under the corner)
        dl = np.minimum(Hc[:, 0] - Hc[:, 0].min(), Hc[:, 0].max() - Hc[:, 0]) / CORN; wb = np.clip((dl - 0.15) / 0.35, 0, 1); wb = wb * wb * (3 - 2 * wb)
        for arr in (np.array(HL)[:, None], OUT[:, :6]):   # the inner rows are NOT blended: hidden geometry is always re-placed behind the skin (col 16 row L stayed 1.5 mm in front of the rim: grey shard)
            for c_ in range(NC):
                vv = arr[c_]; vv = vv[hidden[vv] | np.isin(vv, HL) | np.isin(vv, OUT[:, :6])]; P[vv] = P0[vv] + wb[c_] * (P[vv] - P0[vv])
        Hn = P[HL].copy(); e = unit(A - Hn); n_ = unit(n_ - (n_ * e).sum(1, keepdims=True) * e)
    # inner rows behind the outer surface
    ot = outer_set(P); nfail = 0
    for k, (d_k, t_k) in enumerate(ROWS):
        m = hid_rows[:, k]
        if not m.any(): continue
        sc = (0.3 + 0.7 * scx[m])[:, None]; sct = ((0.6 + 0.4 * scx[m]) if k <= 1 else (0.3 + 0.7 * scx[m]))[:, None]; q = Hn[m] + e[m] * d_k * sc; lam = ray_hit(P, ot, q, n_[m]); bad = np.isnan(lam); nfail += int(bad.sum()); lam = np.where(bad, 0.0, lam)
        P[INN[m, k]] = Hn[m] + wb[m, None] * (q + n_[m] * (lam[:, None] - t_k * THICK * sct) - Hn[m])   # in the last 4 mm of the corners the inner rows shrink onto the rim itself (zero-area, cannot show): neither the fitted positions (grey shard, col 16) nor a full-depth sheet (sliver through the thin corner lip) stay hidden there   # at the corners the sheet still sits a full millimetre under the skin (a gum triangle showed at the corner)
        if os.environ.get('M22_MISSFIX') and bad.any(): P[INN[m, k][bad]] = Hn[m][bad]
        if M24C and os.environ.get('M24_GUARD'):   # r23 closed mouth: a placed inner-row vertex with no outer skin in front of it (ray along the column normal AND along +z) shows through
            # the lip (smile: pale gum triangle in the lower lip beside the corner, cols 22 rows J, K); such vertices collapse onto the rim like the ray misses
            vi = INN[m, k]; q2 = P[vi]; T0_ = P[tri[ot, 0]]; E1_ = P[tri[ot, 1]] - T0_; E2_ = P[tri[ot, 2]] - T0_; own = np.isin(tri[ot], vi).any(1); exp_ = np.zeros(len(vi), bool)
            for i_ in range(len(vi)):
                cov_ = []
                for d_ in (n_[m][i_], np.array([0.0, 0.0, 1.0])):
                    pv = np.cross(d_, E2_); det = (E1_ * pv).sum(1); ok_ = np.abs(det) > 1e-14; inv = np.where(ok_, 1.0 / np.where(ok_, det, 1.0), 0.0); tv = q2[i_] - T0_; u_ = (tv * pv).sum(1) * inv; qv = np.cross(tv, E1_); v_ = (qv * d_).sum(1) * inv; lam_ = (E2_ * qv).sum(1) * inv
                    cov_.append(bool((ok_ & ~own & (u_ >= -1e-6) & (v_ >= -1e-6) & (u_ + v_ <= 1 + 1e-6) & (lam_ > 2e-5) & (lam_ < 0.02)).any()))
                exp_[i_] = not all(cov_)
            if exp_.any(): P[vi[exp_]] = Hn[m][exp_]; nfail += int(exp_.sum())   # r21 wave 2: a ray miss left the row at q - thickness = IN FRONT of the lip skin (col 16: grey shard at the mouth corner in 3/4); collapse it onto the rim instead
    print(f'LIPRIM21 {TAG} {"post" if POST else "pre"} {name:12s} {"OPEN" if opened else "closed"} mid gap mm {np.mean(gap) * 1000:.2f} | lip height mm lower {h[lowc, 0].max() * 1000:.1f} upper {h[up, 0].max() * 1000:.1f} | bulge share upper p50 {np.median(meas[up]):.2f} | ray misses {nfail}', flush=True)
    return P
fp = f'{W15}/build/{TAG}_fit.npz'; xp = f'{W15}/build/{TAG}_xkeys.npz'; sfx = '_prerim2' if POST else '_prerim'
fb = fp.replace('_fit.npz', f'_fit{sfx}.npz'); xb = xp.replace('_xkeys.npz', f'_xkeys{sfx}.npz')
if not os.path.exists(fb): shutil.copy(fp, fb); shutil.copy(xp, xb)
st = dict(np.load(fb)); xk = dict(np.load(xb)); Vb = st['Vb'].astype(np.float64)
Vn = rebuild(Vb, 'neutral'); touched = np.zeros(N, bool); touched[HL] = True; touched[OUT[:, :6]] = True; touched[INN[hid_rows]] = True
SMK = A_.get('smkeys', 'x_smile').split(','); SMIT = int(A_.get('smit', 8))   # closed expression keys: the fitted deltas pinch and crumple the skin round the mouth corners (torn smile corners): Laplacian smoothing of the DELTA within 6..12 mm of the corners (pre stage only)
_E = np.concatenate([tri[skin_t][:, [0, 1]], tri[skin_t][:, [1, 2]], tri[skin_t][:, [2, 0]]]); _E = np.concatenate([_E, _E[:, ::-1]]); _deg = np.bincount(_E[:, 0], minlength=N).astype(np.float64)[:, None]
_cl = Vb[HL[int(np.argmin(Vb[HL, 0]))]]; _cr = Vb[HL[int(np.argmax(Vb[HL, 0]))]]; _dc = np.minimum(np.linalg.norm(Vb - _cl, axis=1), np.linalg.norm(Vb - _cr, axis=1)); _wc = np.clip((0.012 - _dc) / 0.006, 0, 1); _wc = (_wc * _wc * (3 - 2 * _wc))[:, None]
def corner_smooth(d):
    d = d.copy()
    for _ in range(SMIT): s_ = np.zeros_like(d); np.add.at(s_, _E[:, 0], d[_E[:, 1]]); d = d + 0.5 * _wc * (np.where(_deg > 0, s_ / np.maximum(_deg, 1), d) - d)
    return d
for kn in KEYS:
    if kn not in xk: continue
    d = xk[kn].astype(np.float64)
    if not POST and kn in SMK and SMIT > 0: d = corner_smooth(d); xk[kn] = d.astype(xk[kn].dtype)
    d = xk[kn].astype(np.float64); Pk = rebuild(Vb + d, kn); dn = d.copy(); dn[touched] = (Pk - Vn)[touched]; xk[kn] = dn.astype(xk[kn].dtype)
mv = np.linalg.norm(Vn - Vb, axis=1) * 1000
st['Vb'] = Vn.astype(st['Vb'].dtype); np.savez(fp, **st); np.savez(xp, **xk)
np.savez(f'{W15}/build/{TAG}_rim21.npz', HL=np.array(HL), OUT=OUT, INN=INN, hid_rows=hid_rows, gum=gum, low=low0)
from mouthlib import lip_gap
xs_, lo, hi = lip_gap(Vn, tri, skin_t & ~gum); ok = ~np.isnan(lo)
print(f'LIPRIM21 {TAG} done: verts rebuilt {int(touched.sum())} neutral move mm p50 {np.median(mv[touched]):.2f} max {mv.max():.2f} | gum tris {int(gum.sum())} | closed-lip slit columns {int(ok.sum())} max mm {float((hi - lo)[ok].max() * 1000) if ok.any() else 0.0:.3f}', flush=True)
