# blender -b -P gen.py -- TAG [k=v ...] : build Jade's hair -> out/TAG_hair.blend (object JadeHair, material JadeHair3Alpha)
# Layers: scalp cap (alpha hairline) / shell on lofted silhouette rings / curtain sheet from the authored edge guide K / arched swept locks /
# front locks over the shoulders / sideburn + hairline wisps. Blender coords: z up, face -y, +x = character's left.
import bpy, sys, math, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H3 = '/home/jade/Documents/vibesong/work/jade_r15/hair3'
sys.path.insert(0, H3)
argv = sys.argv[sys.argv.index('--') + 1:]; TAG = argv[0]
P = dict(front=1, curt=1, xoff=0.002, sweep=1.7, seed=3, nshell=44, locks=1, cap=1, wisps=1, shell_in=0.010, lock_n=52, tipz=1.03)
if not os.environ.get('H12DEF') if (os := __import__('os')) else 0: P.update(eb0=0.075, elo=0.5, shelo=0.5, prd=0.4, earbk=1, fpv=1, tuckd=0.09, tuckhi=0.06, sf_cap=0.99, sf_y0=-0.042, sf_ty=-0.024, sf_par=0.3)   # r8 (i20) defaults; H12DEF=1 gives the h12 defaults back
for a in argv[1:]:
    k, v = a.split('='); P[k] = float(v) if '.' in v or 'e' in v else int(v)
rng = np.random.default_rng(int(P['seed']))
import os
D = np.load(os.environ.get('BASENPZ', H3 + '/out/base_j2.npz'))
skinV, skinT = D['pV'], D['pT']
bvh_skin = BVHTree.FromPolygons([tuple(v) for v in skinV], [tuple(int(i) for i in t) for t in skinT])
cV = np.concatenate([D['pV'], D['jV'], D['tV']]); cT = np.concatenate([D['pT'], D['jT'] + len(D['pV']), D['tT'] + len(D['pV']) + len(D['jV'])])
bvh_all = BVHTree.FromPolygons([tuple(v) for v in cV], [tuple(int(i) for i in t) for t in cT])
EARB = None
if os.environ.get('EARNPZ'):
    _E = np.load(os.environ['EARNPZ']); EARB = BVHTree.FromPolygons([tuple(v) for v in _E['V']], [tuple(int(i) for i in p) for p in _E['P']] + [tuple(int(i) for i in p) for p in _E['Q']])
def ear_clear(pl, clr=0.0035, i0=0):
    """r6: guide-level ear clearance. Points inside / within clr of the ear slide outwards (+x); the slide is smoothed along the strand (max-preserving), so the hair drapes over the ear top instead of per-vertex stair steps"""
    if EARB is None or not P.get('earcov', 1): return pl
    pl = pl.copy(); dx = np.zeros(len(pl))
    for i in range(i0, len(pl)):
        p = pl[i]
        if not (1.40 < p[2] < 1.50 and p[0] > 0.05): continue
        q = p.copy(); k = 0
        while k < 40:
            r_ = EARB.find_nearest(Vector(q), 0.02)
            if r_[0] is None: break
            loc = np.array(r_[0]); nr = np.array(r_[1])
            if (q - loc) @ nr >= 0 and r_[3] >= clr: break
            q[0] += 0.0005; k += 1
        dx[i] = k * 0.0005
    for _ in range(8): dx[1:-1] = np.maximum(dx[1:-1], (dx[:-2] + dx[2:]) * 0.5 * 0.94)
    pl[:, 0] += dx; return pl

# ------------------------------------------------------------------ silhouette tables (from the drawings; refmeas.py)
def tab(pts):
    a = np.array(sorted(pts)); return a[:, 0], a[:, 1]
ZT = 1.646
XS = tab([(ZT, 0), (1.642, .022), (1.635, .037), (1.625, .049), (1.608, .067), (1.592, .079), (1.575, .088), (1.558, .096), (1.541, .103), (1.524, .110), (1.507, .115),
          (1.49, .119), (1.474, .123), (1.457, .130), (1.44, .134), (1.42, .136), (1.39, .138), (1.356, .140), (1.339, .145), (1.322, .153), (1.305, .162),
          (1.289, .171), (1.272, .179), (1.255, .185), (1.238, .189), (1.22, .192), (1.15, .196), (1.08, .188), (1.0, .168), (0.9, .15)])
YB = tab([(ZT, .035), (1.641, .068), (1.629, .086), (1.612, .097), (1.595, .103), (1.578, .111), (1.562, .117), (1.545, .122), (1.528, .126), (1.51, .130), (1.494, .133),
          (1.46, .139), (1.427, .145), (1.39, .150), (1.36, .157), (1.326, .167), (1.29, .178), (1.258, .185), (1.24, .188), (1.15, .193), (1.05, .185), (1.0, .175), (0.9, .16)])
YF_ = tab([(ZT, -.035), (1.641, -.060), (1.629, -.086), (1.612, -.104), (1.595, -.113), (1.578, -.117), (1.56, -.119), (1.52, -.118), (1.50, -.116), (1.46, -.112),
          (1.42, -.105), (1.38, -.09), (1.3, -.08), (0.9, -.08)])
def smooth_tab(T, n=600, sig=4):
    z = np.linspace(0.9, ZT, n); v = np.interp(z, T[0], T[1])
    if P.get('crsil', 1):   # r5: the tables are piecewise linear and the top 2 cm is kept unsmoothed below: polygonal crown. Catmull-Rom through the same points
        q_ = np.stack([T[1], T[0], np.zeros(len(T[0]))], 1); q_ = np.concatenate([[2 * q_[0] - q_[1]], q_, [2 * q_[-1] - q_[-2]]]); o_ = []
        for i_ in range(len(q_) - 3):
            a_, b_, c_, d_ = q_[i_], q_[i_ + 1], q_[i_ + 2], q_[i_ + 3]
            for t_ in np.linspace(0, 1, 16, endpoint=False): o_.append(0.5 * ((2 * b_) + (-a_ + c_) * t_ + (2 * a_ - 5 * b_ + 4 * c_ - d_) * t_ * t_ + (-a_ + 3 * b_ - 3 * c_ + d_) * t_ ** 3))
        o_ = np.array(o_ + [q_[-2]]); k_ = np.argsort(o_[:, 1]); v = np.interp(z, o_[k_, 1], o_[k_, 0])
    k = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2); k /= k.sum()
    vp = np.concatenate([np.full(3 * sig, v[0]), v, np.full(3 * sig, v[-1])]); s = np.convolve(vp, k, 'valid')
    w = np.clip((ZT - z) / 0.02, 0, 1)   # keep the steep top unsmoothed
    return z, s * w + v * (1 - w)
CRN = P.get('crown', 0.0)   # r11 crown: profile overlay = crown front 7 mm too high / proud, back top 8 mm too low (flat top with a front corner). The apex moves back: front slope pulled in, back slope pushed out, top plateau shifted back by 15 mm * crown
if CRN:
    YB = (YB[0], YB[1] + CRN * P.get('crn_b', 1.0) * np.interp(YB[0], [1.57, 1.595, 1.612, 1.629, 1.641, ZT], [0.0, 0.007, 0.008, 0.010, 0.012, 0.015])); YF_ = (YF_[0], YF_[1] + CRN * P.get('crn_f', 1.0) * np.interp(YF_[0], [1.57, 1.595, 1.612, 1.629, 1.641, ZT], [0.0, 0.003, 0.006, 0.010, 0.012, 0.015]))
if P.get('xtop', 0.0): XS = (XS[0], XS[1] + P['xtop'] * np.interp(XS[0], [1.592, 1.608, 1.625, 1.635, 1.642, ZT], [0.0, 0.003, 0.008, 0.011, 0.012, 0.0]))   # r13 xtop: rounder crown in the front view (the top 2 cm was a tent with straight slopes; drawing: broad round top either side of the part)
YF = (YF_[0], YF_[1] + 0.003 * (YF_[0] < 1.63)); XS = (XS[0], XS[1] + 0.008 * (XS[0] < 1.465) + 0.004 * ((XS[0] >= 1.465) & (XS[0] < 1.50))); YB = (YB[0], YB[1] + 0.005 * (YB[0] < 1.47))
XSs, YBs, YFs = smooth_tab(XS), smooth_tab(YB), smooth_tab(YF)
NE = 2.2
import os
CORR = json.load(open(H3 + '/corr.json')) if os.path.exists(H3 + '/corr.json') and P.get('corr', 1) else None
def corr(k, z):
    if CORR is None: return 0.0
    zc = np.array(CORR['z']); return np.interp(z, zc, np.array(CORR[k])) * sstep(1.345, 1.375, z) * sstep(1.645, 1.625, z)
def ring(z, eta, inset=0.0):
    """point on the outer hair surface at height z, eta in [-1,1] (-1 front midline, 0 side, +1 back midline), right side (+x). vectorised"""
    z = np.asarray(z, float); eta = np.clip(np.asarray(eta, float), -1, 1)
    xs = np.maximum(np.interp(z, *XSs) + corr('dxs', z) + P.get('xbump', 0.0025) * sstep(1.425, 1.455, z) * sstep(1.535, 1.50, z) + P.get('xw14', 0.0) * np.exp(-((z - P.get('xw14_z', 1.46)) / P.get('xw14_s', 0.035)) ** 2) - inset, 0); yb = np.interp(z, *YBs) + corr('dyb', z) - inset * np.clip((ZT - z) / 0.01, 0, 1); yf = np.interp(z, *YFs) + corr('dyf', z) + inset * np.clip((ZT - z) / 0.01, 0, 1)
    yc = (yb + yf) / 2; by = np.maximum((yb - yf) / 2, 1e-4)
    ne = NE + sstep(1.36, 1.42, z) * sstep(1.63, 1.59, z) * (np.where(eta < 0, P.get('nef', 2.2), P.get('neb', 2.2)) - NE)   # r4: fuller front quadrant, slimmer rear quadrant (3/4 views: far side was thin, near side fat)
    x = xs * np.maximum(1 - np.abs(eta) ** ne, 0) ** (1 / ne)
    return np.stack([x, yc + by * eta, z - inset * np.clip((z - 1.56) / 0.08, 0, 1)], -1)
def nout(Pp):
    """smooth proxy normal: spherical above z 1.52, cylindrical below, axis through (0, .008)"""
    Pp = np.asarray(Pp, float); n = np.stack([Pp[..., 0], (Pp[..., 1] - 0.008) * 0.85, np.maximum(Pp[..., 2] - 1.52, 0) * 1.3], -1)
    return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
def nprox(Pp):
    """r11 pn=1: ONE smooth band normal for every lock / sheet = the normal of a smooth convex volume shell (dome above ~z 1.52, upright cylinder below, soft transition), NOT made perpendicular to the strand. The lofted rings flare outwards over the ear (z 1.50 -> 1.44) and at the shoulders: a normal perpendicular to the strand tilts up there and caught the highlight band as a level stripe at ear height"""
    Pp = np.asarray(Pp, float); dz = Pp[..., 2] - P.get('pn_z0', 1.52); hz = 0.5 * (dz + np.sqrt(dz * dz + P.get('pn_s', 0.03) ** 2))
    n = np.stack([Pp[..., 0], (Pp[..., 1] - 0.008) * 0.85, hz * P.get('pn_k', 1.3)], -1); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# hair tucked behind the ear: below the temple no hair lies in front of eta_tuck(z)
TUCK = tab([(0.9, .62), (1.20, .55), (1.26, .40), (1.30, .22), (1.34, .10), (1.42, .05), (1.445, .22), (ZT, .22)])
def resample(pl, n):
    pl = np.asarray(pl); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pl, axis=0), axis=1))]); t = np.linspace(0, d[-1], n)
    return np.stack([np.interp(t, d, pl[:, i]) for i in range(3)], 1)
def resample_r(pl, n, Lr=0.032, nr=7):
    """like resample, plus nr extra samples in the first Lr metres (r4: the part groove needs short segments at the lock roots)"""
    pl = np.asarray(pl); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pl, axis=0), axis=1))]); t = np.concatenate([np.linspace(0, Lr, nr + 1)[:-1], np.linspace(Lr, d[-1], n)])
    return np.stack([np.interp(t, d, pl[:, i]) for i in range(3)], 1)
def resample_top(pl, n, Lt=0.26, nt=21):
    """r5: nt samples in the first Lt metres (the curved crown: 34 even samples left 18 mm facets on the silhouette), the rest evenly below"""
    pl = np.asarray(pl); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pl, axis=0), axis=1))])
    if d[-1] < Lt * 1.6: return resample(pl, n)
    t = np.concatenate([np.linspace(0, Lt, nt)[:-1], np.linspace(Lt, d[-1], n - nt + 1)])
    return np.stack([np.interp(t, d, pl[:, i]) for i in range(3)], 1)
def resample_curv(pl, n, c=None, kmax=40.0):
    """r11: n samples spaced by curvature (weight 1 + c * kappa, kappa in 1/m): the crown AND the bend behind the ear get short segments, the straight lengths long ones (resample_top spent its fine samples on the first 26 cm only; with fewer rows the bend behind the ear was cut by 7 cm chords = stair steps where locks cross)"""
    c = P.get('rc_c', 0.6) if c is None else c; pl = np.asarray(pl); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pl, axis=0), axis=1))]); t = np.gradient(pl, d, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    k = np.linalg.norm(np.gradient(t, d, axis=0), axis=1); kk_ = np.ones(9) / 9; k = np.convolve(np.pad(k, 4, mode='edge'), kk_, 'valid'); w = 1 + c * np.minimum(k, kmax)
    W = np.concatenate([[0], np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(d))]); tt = np.interp(np.linspace(0, W[-1], n), W, d)
    return np.stack([np.interp(tt, d, pl[:, i]) for i in range(3)], 1)
def arclen(pl): return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pl, axis=0), axis=1))])
def lap(pl, it=1, keep=None):
    pl = pl.copy()
    for _ in range(it):
        q = pl.copy(); q[1:-1] = (pl[:-2] + pl[2:]) * 0.25 + pl[1:-1] * 0.5
        if keep is not None: q[keep] = pl[keep]
        pl = q
    return pl
bvh_body = BVHTree.FromPolygons([tuple(v) for v in D['pV']], [tuple(int(i) for i in t) for t in D['pT']])
cV2 = np.concatenate([D['jV'], D['tV']]); cT2 = np.concatenate([D['jT'], D['tT'] + len(D['jV'])])
bvh_cloth = BVHTree.FromPolygons([tuple(v) for v in cV2], [tuple(int(i) for i in t) for t in cT2])
def push1(p, clr):
    r = bvh_body.find_nearest(Vector(p)); loc = np.array(r[0]); nr = np.array(r[1])
    if np.dot(p - loc, nr) < 0 or r[3] < clr: p = loc + nr * clr
    r = bvh_cloth.find_nearest(Vector(p), 0.035)
    if r[0] is not None:
        loc = np.array(r[0]); nr = np.array(r[1]); ax = loc - np.array([0, 0.02, loc[2]]); 
        if loc[2] > 1.30: ax[2] = 0.35 * max(loc[2] - 1.30, 0)       # shoulders / collar top: outward also means up
        if np.dot(nr, ax) < 0: nr = -nr
        if np.dot(p - loc, nr) < 0 or r[3] < clr: p = loc + nr * clr
    return p
def clear_(p, clr):
    r = bvh_body.find_nearest(Vector(p)); loc = np.array(r[0]); nr = np.array(r[1])
    if np.dot(p - loc, nr) < 0 or r[3] < clr: return False
    r = bvh_cloth.find_nearest(Vector(p), clr)
    return r[0] is None
def collide(pl, clr, zmax=9.0, it=3, mode='back', zmin=-9.0):
    """mode 'back': slide the point backwards (+y, a little outwards) until clear -> neighbouring strands stay parallel. 'near': nearest-surface push"""
    pl = pl.copy()
    if mode == 'back':
        dy = np.zeros(len(pl))
        for i, p in enumerate(pl):
            if p[2] > zmax: continue
            q = p.copy(); k = 0
            while k < 60 and not clear_(q, clr): q = q + np.array([np.sign(p[0]) * 0.0006, 0.002, 0.0]); k += 1
            dy[i] = k
        # smooth the push along the strand (max-preserving)
        for _ in range(6): dy[1:-1] = np.maximum(dy[1:-1], (dy[:-2] + dy[2:]) * 0.5 * 0.92)
        return pl + dy[:, None] * np.array([0.0006, 0.002, 0.0]) * np.array([np.sign(pl[:, 0]), np.ones(len(pl)), np.ones(len(pl))]).T
    for k in range(it):
        for i, p in enumerate(pl):
            if p[2] > zmax or p[2] < zmin: continue   # r11 zmin: below the shoulders the nearest-surface push threw panel points onto the sleeve's inner face (kinks); ride11 handles the chest
            pl[i] = push1(p, clr)
        if k < it - 1: pl[1:-1] = lap(pl, 1)[1:-1]
    return pl

ETA_F0 = 0.22
def strand(q, inset=0.0, tipz=None, n=72, tuck=True, sway=0.0, clr=0.008, swf=9.0, swp=0.0):
    """polyline root -> tip on the ring surface (right side). q in [0,1]: 0 = rooted at the front of the part and swept back behind the ear, 1 = back midline"""
    tipz = P['tipz'] if tipz is None else tipz
    yp = -0.112 + 0.224 * q ** 0.9                                      # root position along the part
    eta_f = ETA_F0 + (1 - ETA_F0) * q ** 1.25
    def zat(T, yv):
        m = T[0] > 1.59; o = np.argsort(T[1][m]); return float(np.interp(yv, T[1][m][o], T[0][m][o]))
    y0c = 0.015 * CRN
    if yp < -0.035 + y0c: zr = zat(YFs, yp); er = -1.0
    elif yp > 0.035 + y0c: zr = zat(YBs, yp); er = 1.0
    else: zr = ZT; er = (yp - y0c) / 0.035
    t = np.linspace(0, 1, 400) ** 1.6; z = zr - (zr - tipz) * t
    g = 1 - (1 - np.clip((zr - z) / (zr - 1.465), 0, 1)) ** P['sweep']
    eta = er + (eta_f - er) * g
    if tuck:
        eta = eta - 0.17 * sstep(1.45, 1.41, z) * sstep(1.26, 1.34, z) * (1 - q) ** 3      # front strands swing forward under the ear lobe
        et = np.interp(z, *TUCK) + P.get('tuckd', 0.09) * sstep(1.30, 1.35, z) * sstep(1.50, 1.44, z) + P.get('tuckhi', 0.0) * np.exp(-((z - P.get('tuckhz', 1.462)) / 0.022) ** 2); eta = eta + (np.maximum(eta, et) - eta) * sstep(1.485 + 0.02 * (P.get('tuckhi', 0.0) > 0), 1.43, z)   # r5 tuckd: the mass behind the ear starts ~11 mm further back (locks are 2-3 cm wide: their front half covered the rear of the ear)
    eta = eta + sway * np.sin((zr - z) * swf + q * 7 + swp) * sstep(1.45, 1.25, z)
    if P.get('etasm', 24):      # r4: the tuck table and the max() put kinks in every strand at the same heights (zig-zag bands behind the ear): smooth eta along the strand
        sg = int(P.get('etasm', 24)); kk_ = np.exp(-0.5 * (np.arange(-3 * sg, 3 * sg + 1) / sg) ** 2); kk_ /= kk_.sum()
        es = np.convolve(np.concatenate([np.full(3 * sg, eta[0]), eta, np.full(3 * sg, eta[-1])]), kk_, 'valid'); wz = sstep(1.50, 1.47, z); eta = eta * (1 - wz) + es * wz
    p0 = ring(z, eta, 0.0); pl = ring(z, eta, inset * sstep(0.0, 0.05, arclen(p0)))
    if DISP is not None:
        k = dispf(q, pl[:, 2]); pl = pl + k[:, None] * np.stack([0.0006 * np.clip(pl[:, 0] / 0.05, 0, 1), np.full(len(pl), 0.002), np.zeros(len(pl))], 1)
    return resample(pl, n)

DISP = None
def dispf(q, z):
    qi = np.clip(q, 0, 1) * (DQ - 1); i0 = int(min(np.floor(qi), DQ - 2)); f = qi - i0
    zi = np.clip((DZ0 - np.asarray(z)) / (DZ0 - DZ1), 0, 1) * (DZN - 1); j0 = np.minimum(np.floor(zi).astype(int), DZN - 2); g = zi - j0
    return (DISP[i0, j0] * (1 - g) + DISP[i0, j0 + 1] * g) * (1 - f) + (DISP[i0 + 1, j0] * (1 - g) + DISP[i0 + 1, j0 + 1] * g) * f
DQ, DZN, DZ0, DZ1 = 41, 56, 1.42, 0.98
def build_disp():
    """back-push needed to clear body + jacket, on a (q, z) grid of the deepest layer; dilated and blurred so neighbouring strands move together"""
    global DISP
    Dd = np.zeros((DQ, DZN)); zz = np.linspace(DZ0, DZ1, DZN)
    for i, q in enumerate(np.linspace(0, 1, DQ)):
        pl = strand(q, P['shell_in'] + 0.003, tipz=DZ1 - 0.01, n=300); o = np.argsort(pl[:, 2]); pts = np.stack([np.interp(zz, pl[o, 2], pl[o, c]) for c in range(3)], 1)
        for j, p in enumerate(pts):
            k = 0; qq = p.copy()
            while k < 45 and not clear_(qq, 0.009): qq = qq + np.array([0.0006, 0.002, 0.0]); k += 1
            Dd[i, j] = k
    def blur(a, sig, ax):
        kk = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2); kk /= kk.sum()
        return np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3 * sig, mode='edge'), kk, 'valid'), ax, a)
    mx = Dd.copy()
    for _ in range(2):
        m2 = mx.copy(); m2[1:] = np.maximum(m2[1:], mx[:-1]); m2[:-1] = np.maximum(m2[:-1], mx[1:]); m2[:, 1:] = np.maximum(m2[:, 1:], mx[:, :-1]); m2[:, :-1] = np.maximum(m2[:, :-1], mx[:, 1:]); mx = m2
    sm = blur(blur(mx, 2, 0), 3, 1); DISP = np.maximum(sm, Dd * 0.0 + sm)
    print('DISP max steps', Dd.max(), 'smoothed max', DISP.max())
build_disp()

# ------------------------------------------------------------------ authored curtain edge guide K (right side)
K_UP = np.array([(0.002, -0.094, 1.5785), (0.013, -0.106, 1.5790), (0.027, -0.113, 1.5765), (0.036, -0.118, 1.5670), (0.040, -0.120, 1.552), (0.043, -0.118, 1.537),
                 (0.047, -0.111, 1.523), (0.055, -0.100, 1.509), (0.068, -0.082, 1.497), (0.078, -0.058, 1.488), (0.087, -0.032, 1.484), (0.0905, -0.012, 1.482),
                 (0.090, 0.008, 1.489), (0.087, 0.028, 1.487), (0.081, 0.043, 1.474)])
K_BACK = np.array([(0.081, 0.043, 1.474), (0.075, 0.051, 1.452), (0.067, 0.055, 1.425), (0.058, 0.057, 1.398), (0.050, 0.058, 1.372), (0.055, 0.075, 1.34), (0.062, 0.10, 1.30),
                   (0.066, 0.115, 1.25), (0.068, 0.118, 1.15), (0.066, 0.115, 1.05)])
K_FRONT = np.array([(0.081, 0.043, 1.474), (0.102, 0.079, 1.447), (0.095, 0.068, 1.412), (0.091, 0.038, 1.385), (0.094, 0.004, 1.36), (0.100, -0.030, 1.335), (0.104, -0.062, 1.30),
                    (0.107, -0.088, 1.26), (0.108, -0.105, 1.21), (0.106, -0.112, 1.16), (0.102, -0.112, 1.115)])
_kd = P.get('kdrop', 0.008); K_UP[:, 2] -= _kd * np.array([0, 0, 0, 0, 0, 0, 0, .15, .5, .9, 1, .7, .3, .1, 0])   # r5: the hem dips over the temple instead of running level above the ear
if P.get('earcov', 1):   # r6: the hem dips ~10 mm below the ear top and passes OUTSIDE the helix (drawing: the hair covers the ear top and tucks behind it); was level 6 mm above the ear top
    ez = P.get('ear_dz', 0.006)
    K_UP[9] = (0.079, -0.056, 1.479 + ez * .3); K_UP[10] = (0.088, -0.031, 1.473 + ez * .7); K_UP[11] = (0.097, -0.011, 1.470 + ez); K_UP[12] = (0.102, 0.008, 1.468 + ez); K_UP[13] = (0.1025, 0.024, 1.463 + ez); K_UP[14] = (0.094, 0.040, 1.455 + ez * .5)
    K_BACK[0] = K_UP[14]; K_FRONT[0] = K_UP[14]; K_BACK[1] = (0.080, 0.050, 1.438)
if P.get('kfw', 0):   # r8: the hem between the brow tail and the ear sits further FORWARD on the temple skin (front + 3/4 drawings: hair covers the temple's silhouette edge; hug() keeps it on the skin)
    K_UP[7:11, 1] -= P['kfw'] * np.array([.3, .8, 1.0, .6]); K_UP[7:11, 2] -= P.get('kfz', 0.0) * np.array([.3, .8, 1.0, .6])
if P.get('earbk', 0):   # r8: the hem stays ABOVE the ear top until it is behind the helix, then drops (profile drawings: the whole ear shows, hair tucked behind it; h12 covered the rear third)
    eb_ = P['earbk']; K_UP[11][2] += 0.002 * eb_; K_UP[12] = (0.100, 0.010, 1.4810 + 0.002 * eb_); K_UP[13] = (0.098, 0.030, 1.482); K_UP[14] = (0.090, 0.046, 1.466)
    K_BACK[0] = K_UP[14]; K_FRONT[0] = K_UP[14]; K_BACK[1] = (0.078, 0.056, 1.440)
def cr(pts, n):
    """centripetal-ish Catmull-Rom through pts, resampled to n"""
    p = np.asarray(pts, float); q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); out = []
    for i in range(len(p) - 1):
        a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
        for t in np.linspace(0, 1, 12, endpoint=False):
            out.append(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    out.append(p[-1]); return resample(np.array(out), n)

# ------------------------------------------------------------------ mesh accumulator
class Acc:
    def __init__(s): s.V = []; s.N = []; s.UV = []; s.FL = []; s.A = []; s.F = []; s.n = 0; s.tag = []
    def grid(s, Pg, Ng, UVg, Ag, tag=0, flip=False):
        """Pg (ns, nr, 3) strands x rows; flow = along rows index"""
        ns, nr = Pg.shape[:2]; fl = np.gradient(Pg, axis=1); fl /= np.maximum(np.linalg.norm(fl, axis=-1, keepdims=True), 1e-9)
        b = s.n; s.V.append(Pg.reshape(-1, 3)); s.N.append(Ng.reshape(-1, 3)); s.UV.append(UVg.reshape(-1, 2)); s.FL.append(fl.reshape(-1, 3)); s.A.append(Ag.reshape(-1))
        i = np.arange(ns - 1)[:, None] * nr + np.arange(nr - 1)[None, :]; i = i.reshape(-1) + b
        q = np.stack([i, i + 1, i + nr + 1, i + nr], 1) if not flip else np.stack([i, i + nr, i + nr + 1, i + 1], 1)
        s.F.append(q); s.tag.append(np.full(len(q), tag)); s.n += ns * nr
    def cat(s): return [np.concatenate(x) for x in (s.V, s.N, s.UV, s.FL, s.A, s.F, s.tag)]
M = Acc()
UW = 0.064   # metres across the hair per UV unit
def mirror(pl): q = np.array(pl, float).copy(); q[..., 0] *= -1; return q

def grid_normals(Pg, sign):
    du = np.gradient(Pg, axis=0); dv = np.gradient(Pg, axis=1); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    o = nout(Pg); n = n * np.sign((n * o).sum(-1, keepdims=True) + 1e-9)
    if P.get('pn', 0): return nprox(Pg)
    n = n * 0.55 + o * 0.45; return n / np.linalg.norm(n, axis=-1, keepdims=True)

def tip_alpha(pl, fade=0.07, lo=0.38):
    d = arclen(pl); return 1 - (1 - lo) * sstep(d[-1] - fade, d[-1], d)

def add_sheet(strands, side, tag, u0=0.0, fade=0.08, lo=0.35, edge_lo=None, proxy=False):
    Pg = np.stack(strands)
    if side < 0: Pg = mirror(Pg)
    ns, nr = Pg.shape[:2]
    w = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pg[:, nr // 2], axis=0), axis=1))])   # across distance at mid length
    wmax = np.concatenate([np.zeros((1, nr)), np.cumsum(np.linalg.norm(np.diff(Pg, axis=0), axis=2), axis=0)]).max(1)
    u = np.maximum(w, wmax * 0.6)
    UV = np.stack([np.repeat((u0 + u / UW)[:, None], nr, 1), np.stack([arclen(s) for s in Pg])], -1)
    A = np.stack([tip_alpha(s, fade, lo) for s in Pg])
    if edge_lo is not None: A[0] = np.minimum(A[0], edge_lo); A[1] = np.minimum(A[1], 0.5 + 0.5 * edge_lo)
    M.grid(Pg, nout(Pg) if proxy else grid_normals(Pg, side), UV, A, tag, flip=(side < 0))

def add_lock(pl, width, thick, side, tag, lift=0.0, taper=0.30, root_taper=0.06, round_=P.get('round', 0.45), fade=0.05, lo=0.55, m=5, twist=0.0, nfn=None, edge_lo=None, alpha=None, soft=0.0, sink=None, rootw=0.0, uflag=0.0, uc=None):
    """arched strip swept along pl (already on the right side unless side<0 -> mirrored at the end). width/thick scalars or arrays"""
    pl = np.asarray(pl, float); n = len(pl); d = arclen(pl); L = d[-1]; s = d / L
    t = np.gradient(pl, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    no = (nfn or nout)(pl); no = no - t * (no * t).sum(1, keepdims=True); no /= np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9)
    b = np.cross(t, no)
    prof = np.minimum(1, ((1 - s) / taper).clip(0, 1) ** 0.75) * np.minimum(1, rootw + (1 - rootw) * (s / root_taper).clip(0, 1) ** 0.6)
    wv = np.broadcast_to(width, (n,)) * prof; hv = np.broadcast_to(thick, (n,)) * np.minimum(1, ((1 - s) / taper).clip(0, 1) ** 0.5) * np.minimum(1, (s / root_taper).clip(0, 1))
    a = np.linspace(-1, 1, m); c = 1 - np.abs(a) ** 1.8 * 1.35          # centre proud, edges dip below
    tw = twist * s
    Pg = np.zeros((m, n, 3)); Ng = np.zeros((m, n, 3)); npx_ = nprox(pl) if (P.get('pn', 0) and nfn is None) else None
    for j in range(m):
        off = a[j] * wv / 2
        Pg[j] = pl + (b * np.cos(tw)[:, None] + no * np.sin(tw)[:, None]) * off[:, None] + no * (lift + hv * c[j] - (0 if sink is None else sink))[:, None]
        nn = (npx_ if npx_ is not None else no) + b * (a[j] * round_) * sstep(0.0, 0.22, s)[:, None]; Ng[j] = nn / np.linalg.norm(nn, axis=1, keepdims=True)
    u0 = rng.uniform(0, 8); v0 = rng.uniform(0, 1)
    if uc is not None and P.get('uvc', 0): u0 = uc; v0 = 0.0   # r10 uvc=1: UV.x continues from lock to lock (u0 = the lock's across-coordinate on the head, v from the root), so lock-scale shader tone (clump_*) runs across overlapping locks instead of giving every lock tip its own flat tone ('dabs')
    UV = np.stack([np.repeat((u0 + a * np.max(wv) / 2 / UW)[:, None], n, 1), np.repeat(d[None, :] + v0, m, 0)], -1)
    A = np.repeat((tip_alpha(pl, fade, lo) if alpha is None else np.asarray(alpha, float))[None, :], m, 0)
    if edge_lo is not None: el_ = np.broadcast_to(np.asarray(edge_lo, float), (n,)); A = np.minimum(A, el_[None, :] + (1 - el_[None, :]) * ((1 - np.abs(a)) ** 1.0)[:, None])
    if soft: A = A * (1 - soft * np.abs(a) ** 2)[:, None]
    Pg[..., 0] = np.maximum(Pg[..., 0], 0.0004)
    UV[..., 0] += uflag
    if side < 0: Pg = mirror(Pg); Ng = mirror(Ng)
    M.grid(Pg, Ng, UV, A, tag, flip=(side > 0))

def ride11(pl, clr=None, i0=12):
    """r11: keep a front-panel strand ON the jacket front. FOUND: below z ~1.25 the i20 / l10 panel ran 3-8 cm INSIDE the jacket chest (collide 'near' only sees cloth within 35 mm), so its 'chopped blocky ends' at chest height were the panel plunging into the jacket.
    Ray from the front per point; below the most forward point the strand hangs (never swings back under the bust faster than 0.25 m/m)"""
    clr = P.get('ride_clr', 0.010) if clr is None else clr; pl = pl.copy()
    for i in range(i0, len(pl)):
        if pl[i][1] > 0.03 or pl[i][2] > 1.36: continue
        h_ = bvh_all.ray_cast(Vector((pl[i][0], -0.40, pl[i][2])), Vector((0, 1, 0)))
        if h_[0] is not None and pl[i][1] > h_[0][1] - clr: pl[i][1] = h_[0][1] - clr
    for i in range(i0 + 1, len(pl)):
        if pl[i][2] < 1.30: pl[i][1] = min(pl[i][1], pl[i - 1][1] + 0.25 * abs(pl[i - 1][2] - pl[i][2]))
    return pl
TP = int(P.get('tips', 0))   # r11 tips=1: solid pointed lock tips (no comb-thinned alpha), longer tapers, 1-2 fine pointed strands that leave each lock tip at their own length, fewer / lower short locks, panel carried below the head-shot frame, ragged fully faded sheet ends
def tip_strands(pl, wd, th, tp, side, tag, rt, ns, lift0=0.0, uc=None, wsc=1.0):
    """r11: ns fine pointed strands riding on the last half of a lock; they taper slower than the lock and end before / beyond its point, so the tip breaks into separate strand ends instead of one polygon point"""
    pl = np.asarray(pl, float); d = arclen(pl); L = d[-1]; t = np.gradient(pl, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    no = nout(pl); no = no - t * (no * t).sum(1, keepdims=True); no /= np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9); b = np.cross(t, no); n7 = int(P.get('tip_n', 7))
    for j in range(ns):
        aj = rt.uniform(0.35, 0.85) * (1 if (j + int(rt.integers(2))) % 2 == 0 else -1); s0 = rt.uniform(0.42, 0.60); fe = rt.uniform(0.84, 1.07) if j else rt.uniform(0.96, 1.09)
        ext = max(fe - 1.0, 0.0) * L; base = pl; bb = b; nn = no
        if ext > 0:
            e = pl[-1] + np.outer(np.linspace(0, 1, 4)[1:], t[-1] * ext * 0.9 + np.array([0.0, 0.0, -ext * 0.35])); base = np.concatenate([pl, e]); bb = np.concatenate([b, np.repeat(b[-1:], 3, 0)]); nn = np.concatenate([no, np.repeat(no[-1:], 3, 0)])
        dd = arclen(base); ss = np.linspace(s0, fe, n7) * L; ip = lambda A_: np.stack([np.interp(ss, dd, A_[:, c]) for c in range(3)], 1)
        pts, bq, nq = ip(base), ip(bb), ip(nn); u = np.linspace(0, 1, n7); sl = ss / L
        off = aj * wd * 0.5 * (1.0 - P.get('tip_cv', 0.5) * u) + P.get('tip_wav', 0.0015) * np.sin(u * rt.uniform(3, 7) + rt.uniform(0, 6.3)) * u
        wl = wd * np.minimum(1, ((1 - np.minimum(sl, 1)) / tp).clip(0, 1) ** 0.75); ae = np.minimum(np.abs(off) / np.maximum(wl * 0.5, 1e-5), 1.0)
        hh = th * np.clip(1 - ae ** 1.8 * 1.35, 0, 1) * np.minimum(1, ((1 - np.minimum(sl, 1)) / tp).clip(0, 1) ** 0.5)
        l0_ = np.interp(ss, d, lift0) if np.ndim(lift0) else lift0   # r14: lift0 may be an array along the lock (wav3)
        path = pts + bq * off[:, None] + nq * (l0_ + hh + 0.0007)[:, None]
        add_lock(path, rt.uniform(0.0032, 0.0058) * wsc, 0.0011, side, tag, taper=0.8, root_taper=0.3, m=3, alpha=np.ones(n7), rootw=0.15, uc=None if uc is None else uc + aj * wd * 0.5 / UW)
# ------------------------------------------------------------------ build
NS = int(P['nshell']); NR = int(P.get('nr', 50))
qs = np.linspace(0, 1, NS)
def k_full(kind):
    low = K_BACK if kind == 'back' else K_FRONT
    return np.concatenate([cr(K_UP, 40), cr(low, 50)[1:]])
KB = k_full('back'); KF = k_full('front')
def skin_clear(pl, clr=0.003, zmin=1.40):
    pl = pl.copy()
    for i, p in enumerate(pl):
        if p[2] < zmin: continue
        loc, nr, _, dist = bvh_skin.find_nearest(Vector(p)); loc = np.array(loc); nr = np.array(nr)
        if np.dot(p - loc, nr) < 0 or dist < clr: pl[i] = loc + nr * clr
    return pl
def hug(K_):
    K_ = K_.copy()
    for i_ in range(17, 40):
        loc, nr, _, dist = bvh_skin.find_nearest(Vector(K_[i_])); w_ = float(sstep(17, 23, i_)) * P.get('hug', 1.0); K_[i_] = K_[i_] * (1 - w_) + (np.array(loc) + np.array(nr) * min(dist, 0.0022)) * w_
    if P.get('prd', 1.0) < 1.0:   # r8: the curtain edge below the hairline stands less proud of the forehead (h12: up to 16 mm; in profile it hid the whole forehead, in 3/4 it covered 10-19 mm too much of the near side and too little of the far side)
        K0 = K_.copy()
        for i_ in range(2, 20):
            loc, nr, _, dist = bvh_skin.find_nearest(Vector(K0[i_])); w_ = float(sstep(1, 5, i_))
            if dist > 0.0022: K_[i_] = K0[i_] * (1 - w_) + (np.array(loc) + (K0[i_] - np.array(loc)) / dist * (0.0022 + P['prd'] * (dist - 0.0022))) * w_
        K_[:22] = lap(K_[:22], 2, keep=[0, 21])
    return K_
KB = hug(KB); KF = hug(KF)   # r5: the hem stood 4-6 mm off the skin above the ear (a shell with a black void under it)
KB = skin_clear(KB, 0.0022); KB[40:] = collide(KB[40:], 0.007); KF = skin_clear(KF, 0.0022); KF[40:] = collide(KF[40:], 0.006, mode='near')

CUTDZ = P.get('cutdz', 0.022 if P.get('earcov', 1) else 0.0)   # r6: the hem is ~2 cm lower at the ear now, so the tucked curtain ends lower too
def curt_cut(pl, zc, sink=0.006, Ls=0.05):
    """end a curtain strand behind the ear at height zc; the last Ls metres sink under the shell locks"""
    k = 40 + int(np.argmax(pl[40:, 2] < zc)) if (pl[40:, 2] < zc).any() else len(pl); pl = pl[:k].copy(); d = arclen(pl)
    pl = pl - nout(pl) * (sink * sstep(d[-1] - Ls, d[-1], d))[:, None]
    ts_ = P.get('tsink', 0.007 if P.get('earcov', 1) else 0.0)   # r6: past the back of the ear the curtain is already well UNDER the outer locks (it crossed them at their own level = stair chips where the hem meets the mass)
    if ts_: pl = ear_clear(pl - nout(pl) * (ts_ * sstep(P.get('ts_y0', 0.018), P.get('ts_y1', 0.040), pl[:, 1]) * sstep(1.50, 1.47, pl[:, 2]))[:, None], 0.003)
    return pl
def sheet_strand(bw, inset=0.0):
    """curtain sheet: blend from the edge guide (bw=0) to the first shell strand (bw=1), matched by height below the ear, by arclength above"""
    S = strand(0.0, inset, n=200); iz = int(np.argmin(np.abs(S[:, 2] - float(K_UP[14][2]))))
    Su = resample(S[:iz + 1], 40); Sl = resample(S[iz:], 50)[1:]
    Ku, Kl = KB[:40], KB[40:]
    # lower part matched by z
    zl = np.linspace(float(K_UP[14][2]), P['tipz'], 51)[1:]
    def byz(pl): o = np.argsort(pl[:, 2]); return np.stack([np.interp(zl, pl[o, 2], pl[o, i]) for i in range(3)], 1)
    w = bw ** 0.8
    up = Ku * (1 - w) + Su * w
    # bulge: the sheet is not a flat ramp, it bellies outwards a little
    bel = np.sin(np.pi * w) * 0.006; up = up + nout(up) * bel
    lo = byz(Kl) * (1 - w) + byz(Sl) * w; lo = lo + nout(lo) * bel
    return ear_clear(lap(np.concatenate([up, lo]), 5))

# r12 per-side curtain edge: the solid mass edge RETREATS from the face over the temple (kretL / kretR metres at K index kr_c, zero outside kr_a..kr_b) so a skin crescent opens between the mass and the
# side-bang lock, which stays on the pre-retreat edge frame (K0u / Ko0). Drawings: on the character's left the gap is wide, on the right the mass comes in to the lock.
def kframe(Ku):
    Kt_ = np.gradient(Ku, axis=0); Kt_ /= np.linalg.norm(Kt_, axis=1, keepdims=True)
    Kn_ = np.array([np.array(bvh_skin.find_nearest(Vector(p))[1]) for p in Ku]); Kn_ = lap(Kn_, 3); Ko_ = np.cross(Kn_, Kt_); Ko_ /= np.maximum(np.linalg.norm(Ko_, axis=1, keepdims=True), 1e-9)
    Ko_ *= np.sign(Ko_ @ np.array([-0.6, 0.0, -1.0]))[:, None]; Ko_ = lap(Ko_, 2); Ko_ /= np.linalg.norm(Ko_, axis=1, keepdims=True)   # in the skin plane, out of the hair onto the face (towards the midline / down)
    return Kt_, Kn_, Ko_, np.array([bvh_skin.find_nearest(Vector(p))[3] for p in Ku])
K0u = sheet_strand(0.0)[:40]; Kt0, Kn0, Ko0, Kd0 = kframe(K0u); KSIDE = {}
for side in (1, -1):
    amt = P.get('kretL' if side > 0 else 'kretR', P.get('kret', 0.0)); KBs, KFs = KB.copy(), KF.copy()
    if amt:
        ii = np.arange(40); bump = sstep(P.get('kr_a', 9.0), P.get('kr_a', 9.0) + P.get('kr_r', 5.0), ii) * sstep(P.get('kr_b', 25.0), P.get('kr_b', 25.0) - P.get('kr_f', 5.0), ii)
        for K_ in (KBs, KFs):   # smooth displacement in the skin plane, then a smooth height correction along the SMOOTHED normals (per-point nearest-face snapping left a stair-stepped hem)
            Kq = K_[:40] - Ko0 * (amt * bump)[:, None]; dh = np.zeros(40)
            for i_ in range(40):
                if bump[i_] <= 0: continue
                loc, nr, _, dist = bvh_skin.find_nearest(Vector(Kq[i_])); dh[i_] = max(Kd0[i_], 0.0012) - float((Kq[i_] - np.array(loc)) @ Kn0[i_])
            dh = lap(dh[:, None], int(P.get('kr_sm', 3)))[:, 0]; K_[:40] = Kq + Kn0 * dh[:, None]
    if P.get('k12sm', 0):   # the guide has a kink at index 20-21 (hug's fixed end point; height over the skin .5 -> 2 mm): a notch in the hem once the edge is solid
        ht = lap(np.maximum(Kd0, 0.0014)[:, None], 4)[:, 0]   # smooth target height over the skin
        for K_ in (KBs, KFs):
            K_[14:29] = lap(K_[14:29], int(P['k12sm']), keep=[0, 14])
            for it_ in range(2):
                dh = np.zeros(40)
                for i_ in range(13, 30):
                    loc, nr, _, dist = bvh_skin.find_nearest(Vector(K_[i_])); dh[i_] = ht[i_] - float((K_[i_] - np.array(loc)) @ Kn0[i_])
                K_[:40] += Kn0 * lap(dh[:, None], 1)[:, 0][:, None]
    if P.get('kdump', 0): print('K12', side, 'bend mm', np.round(np.linalg.norm(KBs[:38] - 2 * KBs[1:39] + KBs[2:40], axis=1) * 1000, 1).tolist(), 'base', np.round(np.linalg.norm(KB[:38] - 2 * KB[1:39] + KB[2:40], axis=1) * 1000, 1).tolist())
    KSIDE[side] = (KBs, KFs)
KB0_, KF0_ = KB, KF

for side in (1, -1):
    KB, KF = KSIDE[side]
    # shell (inset under the locks)
    sh = [strand(q, P['shell_in'], sway=0.0, n=NR, **(dict(tipz=P['tipz'] + 0.055 * float(np.modf(np.sin(iq_ * 12.9898) * 43758.5453)[0] % 1.0)) if TP else {})) for iq_, q in enumerate(qs)]   # r11 tips: ragged shell end (was one level cut at tipz)
    rs_ = P.get('rootsink', 0.0028); sh = [s_ - nout(s_) * (rs_ * (1 - sstep(0.0, 0.06, arclen(s_))))[:, None] for s_ in sh]   # r5: under the lock roots at the part (the shell was level with them there: z-fight dashes once the hair is lit)
    add_sheet(sh, side, tag=1, u0=3.0 if side > 0 else 11.0, **(dict(fade=0.07, lo=0.0) if TP else {}))
    # curtain sheet
    cs = [resample(curt_cut(sheet_strand(b, P['shell_in'] * b), 1.425 - CUTDZ + (P.get('c9', 0) * [0.0, 0.014, 0.004, 0.018, 0.008, 0.016, 0.002, 0.012, 0.006][kb_])), int(P.get('sheet_rows', 36))) for kb_, b in enumerate(np.linspace(0, 1, 9))]   # r9 c9: the tucked sheet ended in one level cut (a dark rectangle behind the ear from the front): ragged end heights + full alpha fade
    cs = [c_ - nout(c_) * (rs_ * sstep(0.0, 0.3, b_) * (1 - sstep(0.0, 0.06, arclen(c_))))[:, None] for c_, b_ in zip(cs, np.linspace(0, 1, 9))]
    add_sheet(cs, side, tag=2, u0=0.0 if side > 0 else 8.0, edge_lo=P.get('shelo', 0.06), **(dict(fade=0.05, lo=0.0) if P.get('c9', 0) else {}))

if P['locks']:
    for side in (1, -1):
        KB, KF = KSIDE[side]
        r = np.random.default_rng(int(P['seed']) * 10 + (side > 0)); r4 = np.random.default_rng(int(P['seed']) * 131 + (side > 0)); RT11 = globals().setdefault('RT11', {}); RT11[side] = np.random.default_rng(int(P['seed']) * 1213 + (side > 0))
        # locks over the shell
        nl = int(P['lock_n']); base = (np.arange(nl) + 0.5) / nl
        for i, e in enumerate(base):
            e = float(np.clip(e + r.normal(0, 0.006), 0.0, 0.995)); tier = i % 3
            tz = P['tipz'] + [0.0, 0.07, 0.16][tier] + r.uniform(-0.03, 0.03)
            if tier == 2 and r.uniform() < 0.5: tz = r.uniform(1.25, 1.40); tz = tz if not TP else P.get('tip_sz', 1.08) + (tz - 1.25) * P.get('tip_sk', 1.2)   # r11 tips: the short layer ends lower (drawing: no layer ends at collar height)
            sw_ = r.uniform(-0.010, 0.010); r5v = P.get('swv', 1.0)
            pl = strand(e, P['shell_in'] - 0.003 - 0.002 * tier, tipz=tz, n=(160 if r5v else 40), sway=sw_ * (1 + r5v * r4.uniform(-0.2, 1.4)), swf=9.0 + r5v * r4.uniform(-3, 9), swp=r5v * r4.uniform(0, 6.3)); pl = (resample_r(resample(pl, 160), 30) if P.get('groove', 0) else ((resample_top(pl, 35) if not TP else resample_curv(pl, int(P.get('tip_rows', 30)))) if r5v else resample(pl, 34)))
            wd = r.uniform(0.016, 0.030) * (1.25 if tier == 0 else 1.0)
            th3 = r.uniform(0.004, 0.0075); cf3 = P.get('crownflat', 0.5) * sstep(1.52, 1.60, pl[:, 2]); s3 = arclen(pl) / arclen(pl)[-1]   # r6: flatter lock arches over the crown (each lock was a 4-7 mm bump on the silhouette = 'facets'); the crest keeps its height (lift takes what the arch loses)
            tp3 = r.uniform(0.18, 0.4); tw3 = r.uniform(-0.18, 0.18); lf3 = float(r4.uniform(-0.6, 0.4) * P.get('stag3', 0.0018)); uc3 = e * P.get('uvc_L', 0.30) / UW + (0.0 if side > 0 else 9.0)
            if TP: tp3 = min(tp3 * P.get('tip_tp', 1.5), 0.7)
            lw3 = 0.0
            if P.get('wav3', 0.0):   # r14 wav3: each mass lock rides its own slow wave in and out of the surface below the ear (metres; wavelength 20-45 cm, own phase): the outline of the lengths is the envelope of different locks instead of one straight polygon edge
                R14 = globals().setdefault('R14', {}); r14 = R14.setdefault(side, np.random.default_rng(int(P['seed']) * 1901 + (side > 0))); d3_ = arclen(pl)
                lw3 = P['wav3'] * r14.uniform(0.35, 1.0) * np.sin(d3_ * r14.uniform(14.0, 30.0) + r14.uniform(0, 6.3)) * sstep(1.47, 1.36, pl[:, 2])
            add_lock(pl, wd, th3 * (1 - cf3), side, tag=3, taper=tp3, root_taper=0.16, twist=tw3, rootw=P.get('rootw3', 0.3), uc=uc3, lift=lf3 + lw3 + th3 * cf3 * np.minimum(1, s3 / 0.16), **(dict(alpha=np.ones(len(pl))) if TP else {}))
            if TP: tip_strands(pl, wd, th3, tp3, side, 3, RT11[side], int(P.get('tip_ns', 2)) if (e < P.get('tip_q2', 0.62) or tier == 0) else 1, lift0=lf3 + lw3, uc=uc3)
        # curtain locks (edge lock is the visible face frame)
        CB = [P.get('eb0', 0.10), 0.18, 0.27, 0.38, 0.52, 0.70, 0.88]; CW = [P.get('ew0', 0.009), 0.014, 0.020, 0.024, 0.026, 0.026, 0.026]; CT = [0.0045, 0.006, 0.006, 0.0065, 0.007, 0.007, 0.007]
        CP = [sheet_strand(b_, (P['shell_in'] - 0.003) * b_) for b_ in [0.0] + CB + [1.0]]
        for j, b in enumerate([] if not P['curt'] else CB):
            pl = CP[j + 1]
            # r4 fan: where the curtain locks converge on the part their width follows the local spacing (no stacked full-width roots z-fighting into card rectangles)
            sp = 0.5 * (np.linalg.norm(CP[j + 1] - CP[j], axis=1) + np.linalg.norm(CP[j + 2] - CP[j + 1], axis=1)); kk_ = len(curt_cut(pl, [1.452, 1.44, 1.432, 1.425, 1.418, 1.41, 1.405][j] - CUTDZ, sink=0.009, Ls=0.06))
            NJ12 = int(P.get('edge_rows', 30)) if j == 0 else 30   # r12 edge_rows: the face-edge lock had 1 cm rows = a polygonal temple edge
            d_ = arclen(pl[:kk_]); sp = np.interp(np.linspace(0, d_[-1], NJ12), d_, sp[:kk_]); wv_ = np.minimum(CW[j], P.get('fan', 1.9) * sp + 0.0015); tv_ = CT[j] * np.clip(wv_ / CW[j], 0.3, 1)
            pl = resample(curt_cut(pl, [1.452, 1.44, 1.432, 1.425, 1.418, 1.41, 1.405][j] - CUTDZ, sink=0.009, Ls=0.06), NJ12)
            if j == 0: tv_ = tv_ * (1 - P.get('lipflat', 0.6) * sstep(-0.085, -0.055, pl[:, 1]))   # r7: the face-edge lock was a round tube above the ear (a lit lip with a hard lower edge)
            add_lock(pl, wv_, tv_, side, tag=4,
                     taper=0.30, root_taper=0.10, lift=0.0005 + 0.001 * j, edge_lo=((P.get('elo', 0.18) + (P.get('hem_lo', P.get('elo', 0.18)) - P.get('elo', 0.18)) * sstep(-0.085, -0.055, pl[:, 1])) if j == 0 else None),   # r9 hem_lo: softer (see-through) hem edge from the temple back over the ear
                     m=(7 if j == 0 else 5), rootw=P.get('rootw4', 1.0), uc=30.0 + b * P.get('uvc_C', 0.10) / UW + (0.0 if side > 0 else 9.0))
        # front panel: one sheet that leaves the mass behind the ear and falls in front of the shoulder (a sheet shades continuously; separate ribbons read as slats)
        if P['front'] and P.get('fp9', 0):
            # r9: the panel is a FAN of locks behind the ear: the inner half (tag 15, rides the side chains) hangs straight down behind the lobe / beside the neck and goes on BEHIND the collar and shoulder;
            # the outer half (tag 5, Front chains) comes down onto the shoulder top and only there turns forward onto the chest (i20: one sheet wrapping the collar ring = a ribbon under the chin in profile)
            x9 = P.get('f9_x', 0.0); y9 = P.get('f9_y', 0.0)
            gA = cr([(0.091, 0.050 + y9, 1.478), (0.088, 0.040 + y9, 1.455), (0.084 - x9 * .4, 0.038 + y9, 1.43), (0.076 - x9, 0.040 + y9, 1.405), (0.068 - x9, 0.045, 1.38), (0.066 - x9, 0.056, 1.36), (0.068, 0.075, 1.34), (0.070, 0.088, 1.31), (0.070, 0.092, 1.27)], 60)
            gCb = cr([(0.093, 0.068, 1.47), (0.098, 0.062, 1.44), (0.104, 0.054, 1.403), (0.104, 0.052, 1.375), (0.105, 0.058, 1.352), (0.107, 0.072, 1.33), (0.108, 0.082, 1.30), (0.108, 0.086, 1.26), (0.108, 0.088, 1.22)], 60)
            gCf = cr([(0.093, 0.068, 1.47), (0.098, 0.062, 1.44), (0.103, 0.054, 1.403), (0.103, 0.045, 1.372), (0.104, 0.020, 1.356), (0.106, -0.012, 1.348), (0.106, -0.042, 1.322), (0.105, -0.068, 1.290), (0.104, -0.094, 1.25), (0.102, -0.118, 1.21), (0.099, -0.130, 1.16), (0.097, -0.128, 1.12)], 60)
            gB = cr([(0.094, 0.080, 1.468), (0.106, 0.079, 1.44), (0.122, 0.068, 1.403), (0.134, 0.052, 1.37), (0.143, 0.024, 1.35), (0.148, -0.008, 1.338), (0.150, -0.034, 1.312), (0.150, -0.058, 1.285), (0.149, -0.080, 1.25), (0.147, -0.100, 1.215), (0.143, -0.114, 1.18), (0.138, -0.118, 1.14)], 60)
            if P.get('f9_fx', 0):   # chest locks cross the shoulder further OUT (lower shoulder, chest less far forward there): in profile they stay below / behind the neck base. Path = ray-cast shoulder top, then the jacket front
                def surf9(x0, x1, root):
                    clr = P.get('f9_clr', 0.009); pts = [tuple(q_) for q_ in root]; zc = None
                    for yv in np.arange(0.046, -0.14, -0.004):
                        xx = x0 + (x1 - x0) * sstep(0.04, -0.06, yv); h_ = bvh_all.ray_cast(Vector((xx, yv, 1.50)), Vector((0, 0, -1)))
                        if h_[0] is None: break
                        zt = h_[0][2]
                        if zc is not None and zt < zc - 0.022: break
                        zc = zt if zc is None else max(zc, zt); pts.append((xx, yv, zt + clr)); yl = yv
                    for zv in np.arange(pts[-1][2] - 0.012, 1.125, -0.012):
                        xx = x1 + (P.get('f9_x2', -0.012)) * sstep(1.30, 1.14, zv); h_ = bvh_all.ray_cast(Vector((xx, -0.40, zv)), Vector((0, 1, 0)))
                        if h_[0] is None: continue
                        pts.append((xx, min(h_[0][1] - clr, yl + 0.004), zv))
                    return resample(lap(np.array(pts), 3), 60)
                fx = P['f9_fx']
                gCf = surf9(0.103 + fx * 0.6, 0.106 + fx, [(0.093, 0.068, 1.47), (0.098, 0.062, 1.44), (0.103 + fx * 0.3, 0.056, 1.403), (0.103 + fx * 0.5, 0.058, 1.366)])
                gB = surf9(0.136 + fx * 0.8, 0.148 + fx, [(0.094, 0.080, 1.468), (0.106, 0.079, 1.44), (0.122 + fx * 0.4, 0.068, 1.403), (0.134 + fx * 0.7, 0.060, 1.362)])
            GIN8 = globals().setdefault('GIN8', {}); GIN8[side] = (gA.copy(), gB.copy())
            r9 = np.random.default_rng(int(P['seed']) * 977 + (side > 0))
            def fin9(pl, fwd, cut):
                pl = pl.copy()
                if fwd: pl[14:] = collide(pl[14:], 0.007 if not P.get('f9_fx', 0) else P.get('f9_clr', 0.009) - 0.001, mode='near'); pl[10:] = lap(pl[10:], 4 if not P.get('f9_fx', 0) else 2)
                else: pl[18:] = collide(pl[18:], 0.006, mode='back'); pl[14:] = lap(pl[14:], 3)
                d = arclen(pl); return resample(pl[d <= d[-1] * (1 - cut)], int(P.get('f9_n', 28)))
            nb9 = int(P.get('f9_nb', 5)); nf9 = int(P.get('f9_nf', 6)); fs_b = []; fs_f = []
            for k, w in enumerate(np.linspace(0, 1, nb9)):
                pl = fin9(gA * (1 - w) + gCb * w, False, [0.10, 0.0, 0.16, 0.05, 0.0, 0.1, 0.0][k % 7])
                fs_b.append(fin9(gA * (1 - w) + gCb * w, False, 0.0))
                add_lock(pl, P.get('f9_wb', 0.017) * (0.8 if k == 0 else 1.0), 0.0050, side, tag=15, taper=0.4, root_taper=0.10, lift=0.0005 + 0.0007 * (k % 2), fade=0.07, lo=0.7, twist=r9.uniform(-0.12, 0.12), m=5)
            add_sheet([f - nout(f) * 0.004 + np.array([0, 0.003, 0]) for f in fs_b], side, tag=15, u0=5.0 if side > 0 else 13.0, fade=0.08, lo=0.6)
            for k, w in enumerate(np.linspace(0, 1, nf9) if nf9 > 1 else []):
                cutf = [0.03, 0.16, 0.0, 0.11, 0.05, 0.22, 0.08, 0.18][k % 8]
                pl = fin9(gCf * (1 - w) + gB * w, True, cutf); fs_f.append(fin9(gCf * (1 - w) + gB * w, True, max(cutf - 0.03, 0.0) + 0.04))
                add_lock(pl, P.get('f9_wf', 0.019), P.get('f9_tf', 0.0055), side, tag=5, taper=0.5, root_taper=0.10, lift=0.0005 + 0.0006 * (k % 2), fade=0.08, lo=P.get('fpl_lo', 0.72), twist=r9.uniform(-0.15, 0.15), m=5)
            if nf9 > 1: add_sheet([f - nout(f) * 0.003 for f in fs_f], side, tag=5, u0=6.0 if side > 0 else 14.0, fade=0.10, lo=P.get('fp_lo', 0.5))
            # loose strands of the neck-side edge lock (front drawings: separate strands beside the jaw / neck; r8's 1-2 mm alpha cards there were invisible): narrow solid locks that leave the edge lock and end at different heights
            for k in range(int(P.get('f9_ns', 3))):
                n9 = 26; t = np.linspace(0, 1, n9); i0 = r9.uniform(4, 9); i1 = r9.uniform(26, 36) - 5 * k; ii = i0 + (i1 - i0) * t
                base = np.stack([np.interp(ii, np.arange(60), gA[:, c]) for c in range(3)], 1); wv_ = np.sin(np.pi * np.minimum(t * 1.15, 1.0) * 0.5) ** 1.5
                off = P.get('f9_so', 0.006) * (0.5 + 0.55 * k) * wv_ + 0.0012 * np.sin(t * r9.uniform(4, 8) + r9.uniform(0, 6.3)) * wv_
                pl = base + np.outer(off, [-0.8, -0.45, 0.0]) + np.outer(wv_, [0.0, -0.0015, 0.0]); pl = lap(pl, 2, keep=[0, n9 - 1])
                add_lock(pl, P.get('f9_sw', 0.0045) * r9.uniform(0.75, 1.2), 0.0016, side, tag=15, taper=0.6, root_taper=0.15, lift=0.0008, fade=0.03, lo=0.6, m=5, twist=r9.uniform(-0.2, 0.2))
        elif P['front']:
            G_in = cr([(0.092, 0.076, 1.468), (0.092, 0.073, 1.44), (0.090, 0.052, 1.403), (0.090, 0.012, 1.366), (0.094, -0.022, 1.338), (0.098, -0.055, 1.305), (0.101, -0.082, 1.265), (0.102, -0.100, 1.215), (0.100, -0.108, 1.16), (0.097, -0.108, 1.12)], 60)
            G_out = cr([(0.094, 0.080, 1.468), (0.106, 0.077, 1.44), (0.120, 0.054, 1.403), (0.124, 0.020, 1.366), (0.130, -0.010, 1.338), (0.135, -0.040, 1.305), (0.137, -0.066, 1.265), (0.136, -0.086, 1.215), (0.132, -0.096, 1.17), (0.128, -0.098, 1.14)], 60)
            if P.get('pwide', 0):   # r5: the outer edge of the panel stays back over the shoulder, so in side view the panel is a broad drape joined to the mass, not a thin strap over the collar
                G_out = cr([(0.094, 0.080, 1.468), (0.106, 0.079, 1.44), (0.122, 0.064, 1.403), (0.130, 0.046, 1.366), (0.138, 0.028, 1.338), (0.146, 0.010, 1.305), (0.150, -0.010, 1.265), (0.150, -0.028, 1.215), (0.146, -0.040, 1.17), (0.142, -0.046, 1.14)], 60)
            if P.get('fpv', 0):   # r8: the panel hangs straight down behind the ear lobe / jaw angle to the collar and only then drapes forward (profile drawings: vertical front edge behind the ear; h12 = a strap crossing the neck with bare neck behind it)
                fv_ = P['fpv']
                Gi2 = cr([(0.092, 0.076, 1.468), (0.092, 0.073, 1.44), (0.089, 0.056, 1.403), (0.088, 0.042, 1.375), (0.092, 0.015, 1.356), (0.098, -0.020, 1.338), (0.102, -0.052, 1.300), (0.103, -0.080, 1.255), (0.102, -0.100, 1.21), (0.100, -0.108, 1.16), (0.097, -0.108, 1.12)], 60)
                Go2 = cr([(0.094, 0.080, 1.468), (0.106, 0.079, 1.44), (0.121, 0.064, 1.403), (0.126, 0.046, 1.375), (0.130, 0.022, 1.354), (0.134, -0.008, 1.335), (0.137, -0.036, 1.30), (0.137, -0.062, 1.26), (0.136, -0.082, 1.215), (0.132, -0.094, 1.17), (0.128, -0.098, 1.14)], 60)
                G_in = G_in * (1 - fv_) + Gi2 * fv_; G_out = G_out * (1 - fv_) + Go2 * fv_
            po = P.get('pout', 0.0) * sstep(1.44, 1.34, G_out[:, 2]); G_out = G_out + np.outer(po, [1.0, -0.4, 0]); G_in = G_in + np.outer(po * 0.4, [1.0, -0.4, 0])
            GIN8 = globals().setdefault('GIN8', {}); GIN8[side] = (G_in.copy(), G_out.copy())
            if TP:   # r11 tips: the panel ended in a blunt comb cut at z 1.12-1.14, inside every head-shot frame (frame bottom ~1.09); the drawings' front hair runs out of frame. Carried on down the jacket front to ~1.0
                pz = P.get('tip_pz', 1.0)
                def ext11(G, end):   # extension on the jacket front: ray-cast from the front (the nearest-surface push only finds cloth within 35 mm: a straight chord ran inside the chest)
                    E_ = np.linspace(G[-1], end, 9)[1:]
                    for e_ in E_:
                        h_ = bvh_all.ray_cast(Vector((e_[0], -0.40, e_[2])), Vector((0, 1, 0)))
                        if h_[0] is not None: e_[1] = h_[0][1] - 0.008
                    return resample(np.concatenate([G[:-1], lap(np.concatenate([G[-6:], E_]), 2)[5:]]), 78)
                G_in = ext11(G_in, (0.093, -0.106, pz)); G_out = ext11(G_out, (0.122, -0.097, pz + 0.02))
            fs = []
            for k, w in enumerate(np.linspace(0, 1, 7)):
                pl = G_in * (1 - w) + G_out * w; pl[12:] = collide(pl[12:], 0.007, mode='near', **(dict(zmin=1.29) if TP else {})); pl = ride11(pl) if TP else pl; pl[9:] = lap(pl[9:], 4); pl = ride11(pl, P.get('ride_clr', 0.010) - 0.0015) if TP else pl
                pl = pl + nout(pl) * 0.004 * np.sin(np.pi * w)                          # slight belly across
                cut = [0.0, 0.05, 0.02, 0.09, 0.03, 0.10, 0.16][k] + (P.get('tip_sc', 0.10) if TP else 0.0); d = arclen(pl); pl = pl[d <= d[-1] * (1 - cut)]
                fs.append(resample(pl, 40))
            add_sheet([f - nout(f) * (0.003 if not TP else 0.0015) for f in fs], side, tag=5, u0=5.0 if side > 0 else 13.0, fade=0.10, lo=P.get('fp_lo', 0.5) if not TP else 0.0)
            for k, w in enumerate([0.08, 0.26, 0.44, 0.62, 0.80, 0.94] if not P.get('pwide', 0) else [0.06, 0.19, 0.32, 0.45, 0.58, 0.71, 0.84, 0.95]):
                pl = G_in * (1 - w) + G_out * w; pl[12:] = collide(pl[12:], 0.007, mode='near', **(dict(zmin=1.29) if TP else {})); pl = ride11(pl) if TP else pl; pl[9:] = lap(pl[9:], 4); pl = ride11(pl, P.get('ride_clr', 0.010) - 0.0015) if TP else pl
                pl = pl + nout(pl) * 0.004 * np.sin(np.pi * w); d = arclen(pl); pl = resample(pl[d <= d[-1] * (1 - [0.03, 0.16, 0.0, 0.11, 0.05, 0.22, 0.08, 0.18][k])], 40)
                lfp = 0.0005 + 0.0006 * (k % 2); wdp = 0.019 if not P.get('pwide', 0) else 0.024
                add_lock(pl, wdp, 0.0055, side, tag=5, taper=0.5 if not TP else 0.6, root_taper=0.12, lift=lfp, fade=0.08, lo=P.get('fpl_lo', 0.72), twist=r.uniform(-0.15, 0.15), **(dict(alpha=np.ones(len(pl))) if TP else {}))
                if TP: tip_strands(pl, wdp, 0.0055, 0.6, side, 5, RT11[side], 2, lift0=lfp)

# r11 ul=1: under-layer of narrow locks on the skull / neck behind and below the ear lobe (profile: a bare skin slab between the lobe and the hard vertical front edge of the mass, with the scalp cap's cut-off edge in it).
# They lie on the skin INSIDE the ear's outer rim (the ear occludes them, they never cover it), leave the mass behind the ear, pass behind / under the lobe and swing back behind the collar
if P.get('ul', 0):
    for side in (1, -1):
        ru = np.random.default_rng(int(P['seed']) * 1709 + (side > 0)); uy = P.get('ul_y', 0.0); ux = P.get('ul_x', 0.0)
        gU0 = cr([(0.088, 0.058, 1.468), (0.084, 0.050 + uy * .3, 1.445), (0.078 + ux, 0.040 + uy * .7, 1.42), (0.071 + ux, 0.031 + uy, 1.40), (0.066 + ux, 0.025 + uy, 1.38), (0.064 + ux, 0.024 + uy, 1.36), (0.065, 0.036, 1.338), (0.068, 0.058, 1.31), (0.070, 0.080, 1.28)], 44)
        gU1 = cr([(0.094, 0.074, 1.468), (0.092, 0.066, 1.445), (0.089, 0.058, 1.42), (0.086, 0.052, 1.40), (0.083, 0.048, 1.38), (0.082, 0.050, 1.36), (0.083, 0.062, 1.338), (0.085, 0.078, 1.31), (0.086, 0.094, 1.28)], 44)
        nu_ = int(P.get('ul', 4)); us = []
        for k, w in enumerate(np.linspace(0, 1, nu_)):
            pl = gU0 * (1 - w) + gU1 * w; pl = collide(pl, P.get('ul_clr', 0.0045), mode='near'); pl = ear_clear(lap(pl, 2, keep=[0]), 0.0032); us.append(pl.copy())
            d = arclen(pl); pl = resample(pl[d <= d[-1] * (1 - [0.0, 0.14, 0.05, 0.2, 0.09, 0.0][k % 6])], 18)
            add_lock(pl, P.get('ul_w', 0.012) * ru.uniform(0.85, 1.15), 0.0028, side, tag=16, taper=0.45, root_taper=0.12, lift=0.0004 + 0.0006 * (k % 2), twist=ru.uniform(-0.12, 0.12), m=5, alpha=np.ones(18), rootw=0.6, uc=40.0 + w * 0.03 / UW + (0.0 if side > 0 else 9.0))
        add_sheet([resample(u_, 18) - nout(resample(u_, 18)) * 0.0015 for u_ in us], side, tag=16, u0=41.0 if side > 0 else 50.0, fade=0.06, lo=0.0)
# ------------------------------------------------------------------ r3: feather row, face strands, sideburn fan, apex patch, fine cap
def skin_path(pts, n, clr=0.0022):
    pl = cr(np.array(pts), n) if len(pts) != n else np.array(pts, float)
    for i, p in enumerate(pl):
        loc, nr, _, dist = bvh_skin.find_nearest(Vector(p)); pl[i] = np.array(loc) + np.array(nr) * clr
    return pl
def skin_n(pl):
    return np.array([np.array(bvh_skin.find_nearest(Vector(p))[1]) for p in pl])
def card(pl, wd, side, alpha, tag=9, nfn=None, taper=0.5, root_taper=0.3, soft=0.45, uflag=0.0):
    add_lock(pl, wd, 0.0003, side, tag=tag, taper=taper, root_taper=root_taper, round_=0.3, m=3, nfn=nfn, alpha=alpha, soft=soft, uflag=uflag)
_V = np.concatenate(M.V); _F = np.concatenate(M.F)[np.concatenate(M.tag) <= 5]; BVH_SOLID = BVHTree.FromPolygons([tuple(v) for v in _V], [tuple(int(i) for i in f if i >= 0) for f in _F])   # r7: outer surface of the solid layers (flow sideburn, root lift)
Ku40 = sheet_strand(0.0)[:40]; Ks1 = sheet_strand(0.125)[:40]
Kt = np.gradient(Ku40, axis=0); Kt /= np.linalg.norm(Kt, axis=1, keepdims=True)
Kn = np.array([np.array(bvh_skin.find_nearest(Vector(p))[1]) for p in Ku40]); Kn = lap(Kn, 3); Ko = np.cross(Kn, Kt); Ko /= np.maximum(np.linalg.norm(Ko, axis=1, keepdims=True), 1e-9)
Ko *= np.sign(Ko @ np.array([-0.6, 0.0, -1.0]))[:, None]; Ko = lap(Ko, 2); Ko /= np.linalg.norm(Ko, axis=1, keepdims=True)   # in the skin plane, out of the hair onto the face (towards the midline / down)
Kd = np.array([bvh_skin.find_nearest(Vector(p))[3] for p in Ku40])                                                               # edge height over the skin
print('KD', (Kd * 1000).round(1).tolist()); Kf = np.linspace(0, 39, 157); Kfine = np.stack([np.interp(Kf, np.arange(40), Ku40[:, c]) for c in range(3)], 1)
def kat(f, A_=None): A_ = Ku40 if A_ is None else A_; return np.stack([np.interp(f, np.arange(40), A_[:, c]) for c in range(3)], -1)
if P.get('kdump', 0): np.savez(H3 + f'/out/{TAG}_K.npz', Ku40=Ku40, Ko=Ko, Kt=Kt, Kn=Kn, Kd=Kd)   # r12: curtain edge frame for tm12.py
if P['wisps']:
    for side in (1, -1):
        KB, KF = KSIDE[side]; Ku40 = sheet_strand(0.0)[:40]; Kt, Kn, Ko, Kd = kframe(Ku40)   # r12: this side's edge frame
        r = np.random.default_rng(int(P['seed']) * 77 + (side > 0))
        # (a) edge strands: fine cards that run with the curtain edge, 0.5-4 mm outside it, fading in and out (break the razor edge)
        for k in range(int(P.get('nedge', 9))):
            i0 = r.uniform(3, 16); ln = r.uniform(3, 9); f = np.linspace(i0, min(i0 + ln, 39), 12); t = np.linspace(0, 1, 12)
            off = r.uniform(0.0002, 0.0016) * np.sin(np.pi * t) ** 0.8 * (1 - 0.6 * sstep(14, 22, i0)) + 0.0002
            pl = kat(f) + kat(f, Ko) * off[:, None] + nout(kat(f)) * r.uniform(-0.0012, 0.0006); pl = skin_clear(pl, 0.0014, zmin=1.3)
            am = r.uniform(*((0.45, 0.8) if not P.get('r5', 1) else (0.8, 0.97))); card(pl, r.uniform(0.0014, 0.0022), side, am * np.sin(np.pi * t) ** 0.7, taper=0.35, root_taper=0.35, soft=1.0, uflag=2000.0)
        # (b) baby hairs: short cards rooted on the skin just outside the hairline, bending into the flow, root alpha ~0
        for k in range(int(P.get('nbaby', 0))):
            i0 = r.uniform(0.3, 9.5)
            if np.interp(i0, np.arange(40), Kd) > 0.006: continue                 # the forelock stands proud of the forehead there: no roots
            root = kat(i0) + kat(i0, Ko) * r.uniform(0.0005, 0.0045); ln = r.uniform(0.006, 0.014)
            d0 = -kat(i0, Ko) * r.uniform(0.3, 1.0) + kat(i0, Kt) * r.uniform(-0.3, 1.2); d1 = kat(i0, Kt) - kat(i0, Ko) * 0.15
            t = np.linspace(0, 1, 7)[:, None]; dd = d0 * (1 - t) + d1 * t; dd /= np.linalg.norm(dd, axis=1, keepdims=True)
            pl = root + np.cumsum(dd, 0) * ln / 7; pl = skin_path(pl, 7, 0.0012); sn_ = skin_n(pl)
            card(pl, r.uniform(0.0008, 0.0015), side, 0.05 + r.uniform(0.22, 0.42) * np.linspace(0, 1, 7) ** 0.8, nfn=lambda q, sn_=sn_: sn_, taper=0.2, root_taper=0.5)
        # (b2) r5 root feather: fine cards rooted on the forehead skin 0.5-4 mm outside the hairline that run INTO the hair (alpha 0 at the root -> solid under the mass)
        rr = np.random.default_rng(int(P['seed']) * 307 + (side > 0))
        zh_ = lambda x: np.interp(abs(x), [0, .02, .035, .05, .062, .075], [1.5800, 1.5805, 1.5790, 1.5690, 1.5540, 1.5380])   # same table as hair_sd
        for k in range(int(P.get('nroot', 80))):
            x0 = 0.003 + (P.get('root_x1', 0.048) - 0.003) * (k + rr.uniform(0, 1)) / P.get('nroot', 80); z0 = zh_(x0) - rr.uniform(0.001, P.get('root_out', 0.006)); ln = rr.uniform(0.006, 0.011)
            dd = np.array([rr.uniform(-0.1, 0.6) + 1.2 * sstep(0.03, 0.05, x0), 0.0, 1.0]); dd /= np.linalg.norm(dd); t = np.linspace(0, 1, 4)
            p0 = np.array(bvh_skin.find_nearest(Vector((x0, -0.11, z0)))[0]); pl = skin_path(p0 + np.outer(t * ln, dd), 4, 0.0021 + 0.0005 * rr.uniform()); sn_ = skin_n(pl)
            add_lock(pl, rr.uniform(0.0006, 0.0012), 0.0002, side, tag=13, taper=0.05, root_taper=0.6, round_=0.2, m=3, nfn=lambda q, sn_=sn_: sn_, alpha=P.get('root_a', 0.75) * sstep(0.0, 0.45, t), soft=0.8, uflag=2000.0)
        # (c) two long fine strands that leave the forelock and hang past the brow tail (in the drawing), free soft tip
        for (i0, i1, offm, wd) in ([(6.5, 15.0, 0.0035, 0.0022)] if P.get('long', 1) else []):
            f = np.linspace(i0, i1, 18); t = np.linspace(0, 1, 18)
            pl = kat(f) + kat(f, Ko) * (offm * t ** 1.3)[:, None] + np.array([0, 0, -0.004]) * (t ** 2)[:, None]; pl = skin_clear(pl, 0.0025, zmin=1.3)
            card(pl, P.get('long_w', 0.0021), side, P.get('long_a', 0.97) * sstep(0.0, 0.15, t) * (1 - t ** 3.0), taper=0.6, root_taper=0.2, soft=1.0, uflag=2000.0)
        # r12 side-bang lock (tag 17): the drawn loose lock that leaves the mass above the brow, crosses the brow tail on the temple skin a few mm in front of the mass edge (a skin crescent between) and runs into the
        # sideburn at eye level, + fine companions. Real geometry on the skin (agrees in front, 3/4 and profile); every strand swells and tapers (uniform-width cards read as wire outlines, r11 lesson).
        if P.get('sbang', 0):
            rst12 = rng.bit_generator.state   # add_lock draws UV offsets from the shared rng: restore it afterwards so everything built later is the same as without this block
            r12 = np.random.default_rng(int(P['seed']) * 1733 + (side > 0)); sd_ = 'L' if side > 0 else 'R'; g12 = lambda k_, d_: P.get(f'{k_}{sd_}', P.get(k_, d_)); DN12 = np.array([0.0, 0.0, -1.0])
            kr12 = P.get('kretL' if side > 0 else 'kretR', P.get('kret', 0.0))
            def bang12(i0, i1, offm, wd, al, clr, ext=0.008, n=26, root_in=0.002, rj=0.45, tag=17, tp=0.5, soft=0.5, flag=None, gapu=None):
                f = np.linspace(i0, i1, n); t = np.linspace(0, 1, n); off = -root_in + (offm + root_in) * sstep(0.0, 0.42, t) - rj * offm * sstep(g12('sb12_rj0', 0.72), 1.0, t)
                off = off + max(-kr12, 0.0) * sstep(P.get('kr_a', 9.0), P.get('kr_a', 9.0) + P.get('kr_r', 5.0), f) * sstep(P.get('kr_b', 25.0), P.get('kr_b', 25.0) - P.get('kr_f', 5.0), f)   # offm = stand-off from this side's (advanced) mass edge; the lock comes back to that edge at its end (rj): it must not run on into the lashes
                if gapu is not None: off = offm - gapu * np.maximum(kr12 * sstep(P.get('kr_a', 9.0), P.get('kr_a', 9.0) + P.get('kr_r', 5.0), f) * sstep(P.get('kr_b', 25.0), P.get('kr_b', 25.0) - P.get('kr_f', 5.0), f) - 0.0015, 0.0)   # inside the skin crescent, a fraction gapu of the way from the lock to the retreated mass edge
                pl = kat(f, K0u) + kat(f, Ko0) * off[:, None]
                if ext > 0:   # tip: turns down along the sideburn's front edge
                    d1 = pl[-1] - pl[-2]; d1 /= np.linalg.norm(d1); te = np.linspace(0, 1, 7)[1:, None]; dd = d1 * (1 - te) + (DN12 * 0.9 + d1 * 0.3) * te; dd /= np.linalg.norm(dd, axis=1, keepdims=True); pl = np.concatenate([pl, pl[-1] + np.cumsum(dd, 0) * ext / 6])
                pl = lap(pl, 2, keep=[0, len(pl) - 1]); pl = resample(pl, n); sp_ = skin_path(pl, n, 0.0); sn_ = lap(skin_n(pl), 6); sn_ /= np.linalg.norm(sn_, axis=1, keepdims=True); h_ = lap(((pl - sp_) * sn_).sum(1)[:, None], 6)[:, 0]; pl = lap(sp_, 5, keep=[0, n - 1]); pl = pl + sn_ * (clr - np.minimum(((pl - skin_path(pl, n, 0.0)) * sn_).sum(1), 0.0))[:, None]; pl = lap(pl, 2, keep=[0, n - 1]); s_ = arclen(pl) / arclen(pl)[-1]   # snap to the skin, then smooth the path AND the normals (nearest-point snapping on the low-poly temple gave wrinkled strands)
                add_lock(pl, wd * (0.5 + 0.5 * np.sin(np.pi * np.clip(s_, 0, 1) ** 0.8) ** 0.7), 0.0004, side, tag=tag, taper=tp, root_taper=0.22, round_=0.3, m=5, nfn=lambda q, sn_=sn_: sn_,
                         alpha=np.minimum(1.0, al * (1 - 0.75 * sstep(1 - g12('sb12_tf', 0.18), 1.0, s_))), soft=soft, uflag=(g12('sb12_flag', 0.0) if flag is None else flag), uc=(40.0 + 3.0 * r12.uniform() + (0.0 if side > 0 else 9.0))); M.UV[-1][..., 1] += g12('sb12_v0', 0.06)   # v offset: these locks leave the mass far from the part, they must not get the root shadow (root_amount darkens the first root_len of v: a jet-black lock beside a grey mass)
                # solid along the length (coverage falls off much faster than alpha under alpha-to-coverage: a .9 alpha strand read as a brown see-through ribbon); the strand thins out by WIDTH, alpha only fades the last tip
            i0_, i1_, om_ = g12('sb12_i0', 12.5), g12('sb12_i1', 24.0), g12('sb12_off', 0.0022); kr12 = P.get('kretL' if side > 0 else 'kretR', P.get('kret', 0.0))
            for k in range(int(g12('sb12_g', 0))):   # sparse see-through strands in the crescent (drawing: tan-brown streaks between the lock and the mass, not bare skin): soft half-coverage cards, each swelling and tapering
                ng_ = int(g12('sb12_g', 0)); u_ = (k + r12.uniform(0.2, 0.8)) / ng_
                bang12(i0_ + r12.uniform(0.5, 3.0), i1_ - r12.uniform(0.5, 4.5), om_ * 0.5, r12.uniform(0.0010, 0.0020) * g12('sb12_gw', 1.0), g12('sb12_ga', 0.6) * r12.uniform(0.75, 1.1), 0.0010 + 0.0002 * k, ext=0.0, soft=0.6, flag=g12('sb12_gflag', 2000.0), gapu=u_, root_in=0.0)
            bang12(i0_, i1_, om_, g12('sb12_w', 0.0030), g12('sb12_a', 1.0), g12('sb12_clr', 0.0016), ext=g12('sb12_ext', 0.006), soft=g12('sb12_soft', 0.0), rj=g12('sb12_rj', 0.85))
            for k in range(int(g12('sb12_n', 3))):
                ja = r12.uniform(0.0, 2.5); jb = r12.uniform(0.5, 4.0); om = om_ + [0.0017, -0.0016, 0.0009, -0.0008, 0.0024][k % 5] * g12('sb12_sp', 1.0) + r12.uniform(-0.0003, 0.0003)
                bang12(i0_ + ja, i1_ - jb, om, r12.uniform(0.0009, 0.0015) * g12('sb12_fw', 1.0), g12('sb12_fa', 1.0), 0.0012 + 0.0003 * k, ext=r12.uniform(0.0, 0.004), soft=g12('sb12_fsoft', 0.0), rj=g12('sb12_rj', 0.85) * r12.uniform(0.8, 1.1))
            rng.bit_generator.state = rst12
        # r9 hem fringe: short fine strands that leave the hem on the temple between the brow tail and the sideburn and lie on the skin, pointing down-back along the flow (profile: the hem was one hard level line = a shelf)
        if P.get('hf', 0):
            rh9 = np.random.default_rng(int(P['seed']) * 613 + (side > 0)); DN9 = np.array([0.0, 0.0, -1.0])
            for k in range(int(P['hf'])):
                fi = P.get('hf_i0', 17.0) + (P.get('hf_i1', 31.0) - P.get('hf_i0', 17.0)) * (k + rh9.uniform(0.1, 0.9)) / P['hf']; H_ = kat(fi); d0 = kat(fi, Kt) * rh9.uniform(0.5, 1.0) + DN9 * rh9.uniform(0.5, 0.9); d0 /= np.linalg.norm(d0)
                L9 = rh9.uniform(0.007, 0.016) * P.get('hf_l', 1.0); t = np.linspace(0, 1, 7); pl = H_ - d0 * 0.004 + np.outer(t, d0 * (L9 + 0.004)) + np.outer(t ** 2, DN9 * L9 * 0.35)
                pl = skin_clear(pl, 0.0016, zmin=1.3); sn_ = skin_n(pl)
                add_lock(pl, rh9.uniform(0.0016, 0.0028), 0.0002, side, tag=9, taper=0.7, root_taper=0.05, round_=0.2, m=3, nfn=lambda q, sn_=sn_: sn_, alpha=P.get('hf_a', 0.85) * sstep(0.0, 0.2, t) * (1 - t ** 2.2), soft=0.6, uflag=2000.0)
        # r8 cheek wisps: a few fine soft strands that leave the inner edge of the hair beside the cheek / jaw and rejoin it (drawings: loose strands along the face-side edge; h12: a razor-straight polygon edge)
        if P.get('cw', 0) and P['front']:
            rc8 = np.random.default_rng(int(P['seed']) * 811 + (side > 0)); Gi_, Go_ = GIN8[side]
            for k in range(int(P['cw'])):
                i0 = int(rc8.integers(5, 16)); i1 = int(rc8.integers(30, 50)); n8 = 14; ii = np.linspace(i0, i1, n8); t = np.linspace(0, 1, n8)
                base = np.stack([np.interp(ii, np.arange(60), Gi_[:, c]) for c in range(3)], 1); wv_ = np.sin(np.pi * t) ** 0.8
                off = (P.get('cw_in', 0.0045) * rc8.uniform(0.35, 1.0)) * wv_ + 0.0012 * np.sin(t * rc8.uniform(5, 11) + rc8.uniform(0, 6.3)) * wv_
                pl = base + np.outer(off, [-1.0, -0.55, 0.0]) + np.outer(wv_, [0.0015, -0.002, 0.0]); pl = collide(pl, 0.004, mode='near'); pl = lap(pl, 2, keep=[0, n8 - 1])
                card(pl, rc8.uniform(0.0010, 0.0017), side, P.get('cw_a', 0.9) * sstep(0.0, 0.18, t) * (1 - t ** 3.0), tag=9, nfn=lambda q: np.tile(np.array([0.35, -0.94, 0.0]), (len(q), 1)), taper=0.5, root_taper=0.3, soft=1.0, uflag=2000.0)
        # (d) r4 sideburn: soft underlay wedge on the skin (fine grid, cap-style gradient) + a fan of fine tapering hairs (UV flag 2000 = pure soft alpha)
        nh = int(P.get('sbn', 44)); ya, yb_ = P.get('sb_y0', -0.036), P.get('sb_y1', -0.012); SBL = P.get('sb_len', 0.046)
        def sb_root(yv):
            i0 = float(np.interp(yv, Ku40[14:34, 1], np.arange(14, 34))); return kat(i0) - kat(i0, Ko) * P.get('sb_in', 0.008)
        sbprof = (lambda u: 0.62 + 0.38 * np.sin(np.pi * np.clip(u, 0, 1) ** 0.9)) if P.get('sbwisp', 1) else (lambda u: (0.40 + 0.60 * np.clip(u, 0, 1) ** 0.8) * (1 - 0.35 * np.clip((u - 0.8) / 0.2, 0, 1) ** 2))   # r5: longest near the ear, strands lean back towards it (a wedge, not a fan)
        def sb_path(u, L, n, clr, bend=0.16):
            t = np.linspace(0, 1, n); dr = np.array([0.0, P.get('sb_dy0', 0.30) - P.get('sb_dyu', 0.24) * u, -1.0]); dr /= np.linalg.norm(dr)
            if P.get('sbwisp', 1):
                r0 = sb_root(ya + (yb_ - ya) * u); tip = np.array([r0[0], P.get('sb_ty', -0.019), P.get('sb_tz', 1.441)]); mid = r0 * 0.5 + tip * 0.5 + np.array([0, -0.004 - 0.006 * (1 - u), 0.004]) * (1 + bend)
                f_ = t * min(L / SBL, 1.0); pl = np.outer((1 - f_) ** 2, r0) + np.outer(2 * f_ * (1 - f_), mid) + np.outer(f_ ** 2, tip); return skin_path(pl, n, clr)
            pl = sb_root(ya + (yb_ - ya) * u) + np.outer(t * L, dr) + np.outer(t ** 2 * L * bend, [0, 1.0, 0]); return skin_path(pl, n, clr)
        if nh:
            if not int(P.get('sbflow', 60)):
                cols = []; nu = 13; ru = r.uniform(0.75, 1.15, nu)
                for iu, u in enumerate(np.linspace(0, 1, nu)): cols.append(sb_path(u, SBL * P.get('sb_ul', 0.80) * sbprof(u) * ru[iu], 12, 0.0008))
                Pg = np.stack(cols); tt = np.linspace(0, 1, 12)[None, :]; uu = np.linspace(-1, 1, nu)[:, None]
                Ag = (P.get('sb_a', 0.97) * (1 - tt ** 2.2) * (1 - np.abs(uu) ** 3) ** 0.8) ** P.get('sb_p', 0.62); Ag = np.minimum(Ag, 0.97)
                if P.get('sb_sig', 0): Ag = np.minimum(sstep(P.get('sb_s0', 0.30), P.get('sb_s1', 0.72), P.get('sb_a', 0.97) * (1 - tt ** 2.2) * (1 - np.abs(uu) ** 3) ** 0.8) ** (1 / 2.6), 0.97)   # r6: short steep fade (a long half-alpha tail over skin = the brown haze); ^(1/2.6) undoes cap_pow
                # r5: ^.45 undoes the shader's cap_pow 2.6 (the underlay is drawn like the cap)
                Ng = np.stack([skin_n(c) for c in cols]); UVg = np.stack([np.repeat(1000.0 + np.linspace(0, 0.5, nu)[:, None], 12, 1), np.repeat(np.linspace(0, 0.03, 12)[None, :], nu, 0)], -1)
                if side < 0: Pg = mirror(Pg); Ng = mirror(Ng)
                M.grid(Pg, Ng, UVg, Ag, 7, flip=(side > 0))
            # r7 flow sideburn: fine dark strands that START on top of the curtain 1-2 cm above the hem, cross the hem lip along the flow and turn down into the wisp (drawing: one continuous sweep; g20: a lip with a separate patch under it)
            rs7 = np.random.default_rng(int(P['seed']) * 409 + (side > 0)); nf7 = int(P.get('sbflow', 60)); DN = np.array([0.0, 0.0, -1.0])
            def sf_curve(u, fL, up, n7, clr, jy=0.0, cb=0.07, lift=True):
                yh = P.get('sf_y0', -0.050) + (P.get('sf_y1', -0.013) - P.get('sf_y0', -0.050)) * u
                ih = float(np.interp(yh, Ku40[14:36, 1], np.arange(14, 36))); H_ = kat(ih); d0 = kat(ih, Kt) * P.get('sf_kt', 0.75) + DN * P.get('sf_dn', 0.65); d0 /= np.linalg.norm(d0)
                S_ = H_ - d0 * up; tipc = np.array([H_[0], P.get('sf_ty', -0.0185), P.get('sb_tz', 1.441)])
                tipc[1] += (H_[1] - tipc[1]) * P.get('sf_par', 0.55) * sstep(0.45, 1.0, u); T_ = H_ + (tipc - H_) * fL + np.array([0, jy, 0]); ell = np.linalg.norm(T_ - H_); C2 = T_ + np.array([0, -0.10 * ell * (1 - 2 * u) - cb * ell, 0.45 * ell])   # rear strands hang along the ear front instead of crossing to the tip (herringbone)
                t = np.linspace(0, 1, n7)[:, None]; pl = (1 - t) ** 3 * S_ + 3 * (1 - t) ** 2 * t * H_ + 3 * (1 - t) * t ** 2 * C2 + t ** 3 * T_
                pl = skin_path(pl, n7, clr); off = np.zeros(n7)
                for i_ in range(n7):
                    h_ = BVH_SOLID.ray_cast(Vector((pl[i_][0] + 0.05, pl[i_][1], pl[i_][2])), Vector((-1, 0, 0)), 0.06)
                    if h_[0] is not None and h_[0][0] + 0.0009 > pl[i_][0]: off[i_] = h_[0][0] + 0.0009 - pl[i_][0]
                for _ in range(3): off[1:-1] = np.maximum(off[1:-1], (off[:-2] + off[2:]) * 0.5 * 0.9)
                pl[:, 0] += off * (1.0 if lift else 0.0); return pl
            if nf7:   # solid core under the strands, same footprint (replaces the g20 underlay wedge): hem -> tip, short fade at the sides and the tip
                nu = 11; cols = [sf_curve(u, P.get('sf_ul', 0.72) * (0.7 + 0.3 * np.sin(np.pi * u)), 0.004, 10, 0.0008) for u in np.linspace(0.06, 0.06 + 0.88 * P.get('sf_umax', 1.0), nu)]   # r10 sf_umax < 1: the core and the flow strands stop short of the ear root (rear strands were pushed off the ear root into kinked 'wire kites' beside the helix)
                Pg = np.stack(cols); tt = np.linspace(0, 1, 10)[None, :]; uu = np.linspace(-1, 1, nu)[:, None]
                Ag = np.minimum(sstep(0.0, P.get('sf_us', 0.7), (1 - tt ** 2.5) * (1 - np.abs(uu) ** 2.5)), P.get('sf_cap', 0.97)) * P.get('sf_ua', 1.0)
                Ng = np.stack([skin_n(c) for c in cols]); UVg = np.stack([np.repeat(2000.0 + np.linspace(0, 0.5, nu)[:, None], 10, 1), np.repeat(np.linspace(0, 0.03, 10)[None, :], nu, 0)], -1)   # flag 2000: pure soft alpha, shaded like hair (cap flag = flat black: read as a hole)
                if side < 0: Pg = mirror(Pg); Ng = mirror(Ng)
                M.grid(Pg, Ng, UVg, Ag, 7, flip=(side > 0))
            for k in range(int(P.get('sbl', 0)) if nf7 else 0):   # r8 sideburn LOCKS: 3-4 small solid pointed locks shaded like the rest of the hair (the drawings show a dark solid wedge with pointed tips in front of the ear; h12 = see-through comb lines over a dithered core)
                nl8 = int(P['sbl']); u = [0.16, 0.42, 0.66, 0.88, 0.5][k] if nl8 <= 5 else (k + 0.5) / nl8; fL = [0.62, 0.86, 1.0, 0.72, 0.9][k % 5] * P.get('sbl_f', 1.0)
                pl = resample(sf_curve(u, fL, 0.012, 14, 0.0012 + 0.0003 * (k % 2), cb=0.05), 14); sn_ = skin_n(pl) * 0.6 + np.array([1.0, 0, 0]) * 0.4
                add_lock(pl, P.get('sbl_w', 0.0075) * [0.9, 1.0, 1.0, 0.8, 1.0][k % 5], P.get('sbl_t', 0.0012), side, tag=7, taper=P.get('sbl_tp', 0.62), root_taper=0.05, round_=0.3, m=5, nfn=lambda q, sn_=sn_: sn_, fade=0.012, lo=P.get('sbl_lo', 0.7), rootw=1.0, lift=0.0003 * k)
            for k in range(nf7):
                u = (k + rs7.uniform(0.1, 0.9)) / nf7; fL = rs7.uniform(P.get('sf_f0', 0.5), 1.05) * (1 - 0.35 * sstep(0.7, 1.0, u))
                pl = sf_curve(u, fL, rs7.uniform(0.010, 0.022) * P.get('sf_up', 1.3), 9, 0.0012 + 0.0006 * rs7.uniform(), jy=rs7.uniform(-0.003, 0.003), cb=rs7.uniform(0, 0.15))
                sn_ = skin_n(pl) * 0.5 + np.array([1.0, 0, 0]) * 0.5; t = np.linspace(0, 1, 9); w7 = rs7.uniform(0.0014, 0.0026) * P.get('sf_w', 1.0)
                if u > P.get('sf_umax', 1.0): continue
                add_lock(pl, w7, 0.0002, side, tag=7, taper=0.6, root_taper=0.02, round_=0.2, m=3, nfn=lambda q, sn_=sn_: sn_,
                         alpha=P.get('sf_a', 0.97) * sstep(0.0, 0.22, t) * (P.get('sf_c0', 0.8) + (1 - P.get('sf_c0', 0.8)) * (1 - t ** 2.0)), soft=P.get('sf_soft', 0.4), uflag=2000.0)
            if nf7 and P.get('sb14', 0):   # r14 sb14=N: the sideburn GROWS OUT OF THE MASS: N solid pointed locks shaded like the mass (no flag, alpha 1, taper by width) that start 12-20 mm above the hem ON the curtain surface, cross the hem along the flow and converge on the tip (centre longest). hm9: a separate soft triangle under a hard level hem with see-through strand roots
                rst14 = rng.bit_generator.state; rb14 = np.random.default_rng(int(P['seed']) * 2203 + (side > 0)); n14 = int(P['sb14'])
                for k in range(n14):
                    ur = (k + 0.5) / n14; u = 0.06 + 0.88 * P.get('sf_umax', 1.0) * ur; fL = (P.get('sb14_f0', 0.70) + (1 - P.get('sb14_f0', 0.70)) * np.sin(np.pi * ur) ** 0.8) * rb14.uniform(0.92, 1.0) * P.get('sb14_f', 1.0)
                    pl = resample(sf_curve(u, fL, rb14.uniform(0.012, 0.020) * P.get('sb14_up', 1.0), 22, 0.0010 + 0.0003 * (k % 3), cb=0.05, lift=not P.get('sb14_under', 0)), 18)   # sb14_under=1: roots stay on the skin UNDER the hem lip (over the hem they read as a knot of blades from the front)
                    add_lock(pl, P.get('sb14_w', 0.005) * rb14.uniform(0.85, 1.15), 0.0008, side, tag=7, taper=P.get('sb14_tp', 0.75), root_taper=0.12, round_=0.15, m=3, alpha=np.ones(18), rootw=0.5, lift=0.0002 * (k % 4)); M.UV[-1][..., 1] += 0.06   # v offset: no root shadow on a lock that leaves the mass far from the part
                rng.bit_generator.state = rst14
            for k in range(nh if not nf7 else 0):
                u = (k + 0.5) / nh + r.uniform(-0.02, 0.02); L = SBL * sbprof(u) * r.uniform(0.78, 1.12)
                pl = sb_path(u, L, 7, 0.0011 + 0.0005 * r.uniform(), bend=r.uniform(0.06, 0.26)); sn_ = skin_n(pl); t = np.linspace(0, 1, 7)
                add_lock(pl, r.uniform(0.0022, 0.0036), 0.0002, side, tag=7, taper=0.85, root_taper=0.02, round_=0.2, m=3, nfn=lambda q, sn_=sn_: sn_,
                         alpha=P.get('sb_c0', 0.38) + (0.98 - P.get('sb_c0', 0.38)) * (1 - t ** 1.5) ** 0.6, soft=P.get('sb_soft', 0.55), uflag=2000.0)   # r6: tips stay dark and thin out by WIDTH (alpha .15 tips over skin = brown)
        # r5 hem fringe (tag 12): pointed soft locks that leave the hem along the flow (down and back) over the temple: the hem ends in strand tips, not in a level cut
        rh = np.random.default_rng(int(P['seed']) * 211 + (side > 0))
        for k in range(int(P.get('nhem', 0))):
            i0 = P.get('hem_i0', 25.0) + (P.get('hem_i1', 36.0) - P.get('hem_i0', 25.0)) * (k + rh.uniform(0.1, 0.9)) / P.get('nhem', 0); L = rh.uniform(0.006, 0.015) * P.get('hem_len', 1.0); t = np.linspace(0, 1, 9)
            ang = np.radians(rh.uniform(8, 30)); dr = kat(i0, Kt) * np.cos(ang) + kat(i0, Ko) * np.sin(ang); root = kat(i0) - kat(i0, Ko) * 0.004 - kat(i0, Kt) * 0.004
            pl = root + np.outer(t * (L + 0.006), dr) + np.outer(t ** 2 * L * rh.uniform(-0.15, 0.25), kat(i0, Ko)); pl = skin_path(pl, 9, 0.0016 + 0.0008 * rh.uniform()); sn_ = skin_n(pl)
            add_lock(pl, rh.uniform(0.0030, 0.0055), 0.0003, side, tag=12, taper=0.9, root_taper=0.02, round_=0.2, m=3, nfn=lambda q, sn_=sn_: sn_, alpha=np.minimum(1.0, 0.25 + 0.9 * (1 - t ** 1.3) ** 0.7), soft=0.5, rootw=1.0, uflag=2000.0)
        # r4 flyaways: fine crossed soft cards (a card lying in the surface is edge-on at the silhouette) that arc 3-9 mm off the outer surface: sides, back and crown
        rf = np.random.default_rng(int(P['seed']) * 53 + (side > 0))
        for k in range(int(P.get('nfly', 5))):
            q = float(rf.uniform(0.12, 0.98)); crown = k % 3 == 0
            pl = strand(q, -0.001, tipz=rf.uniform(1.15, 1.40), n=90, sway=rf.uniform(-0.02, 0.02))
            if crown: k0 = int(rf.uniform(2, 8)); k1 = k0 + int(rf.uniform(14, 24))
            else: k0 = int(rf.uniform(20, 60)); k1 = min(k0 + int(rf.uniform(12, 24)), 89)
            pl = resample(pl[k0:k1], 14); t = np.linspace(0, 1, 14); h_ = rf.uniform(0.0025, 0.0065) * (0.6 if crown else 1.0) * P.get('fly_h', 0.8)
            pl = pl + nout(pl) * (P.get('fly_b', 0.0002) + h_ * np.sin(np.pi * t ** 0.8) ** 1.2 + (h_ * 0.8 * t ** 2 if rf.uniform() < 0.4 else 0))[:, None]
            al = P.get('fly_a', 1.25) * rf.uniform(0.35, 0.6) * np.sin(np.pi * np.clip(t, 0.02, 0.98)) ** 0.6; tg = np.gradient(pl, axis=0)
            for nfn in (None, lambda q_, tg=tg: np.cross(tg, nout(q_))):
                card(pl, rf.uniform(0.0011, 0.0016) * P.get('fly_w', 1.0), side, al, tag=8, nfn=nfn, taper=0.4, root_taper=0.4, soft=1.0, uflag=2000.0)
        # r11 nstray: a few long single strands that leave the outer surface of the lengths and run beside the outline (drawings: fine strays along the lower silhouette; the r4 flyaways are 5 cm long and 3-5 mm off = not seen)
        rs11 = np.random.default_rng(int(P['seed']) * 1451 + (side > 0))
        for k in range(int(P.get('nstray', 0))):
            q = float(np.clip([0.03, 0.97, 0.12, 0.86, 0.24, 0.62, 0.40, 0.75][k % 8] + rs11.uniform(-0.025, 0.025), 0.0, 1.0)); pl = strand(q, -0.001, tipz=rs11.uniform(1.07, 1.28), n=140, sway=rs11.uniform(-0.02, 0.02))
            z0 = rs11.uniform(1.30, 1.47); k0 = int(np.argmax(pl[:, 2] < z0)); k1 = k0 + max(int((len(pl) - k0) * rs11.uniform(0.35, 0.7)), 12); pl = resample(pl[k0:k1], 12); t = np.linspace(0, 1, 12); h_ = rs11.uniform(0.003, 0.009) * P.get('stray_h', 1.0)   # hm1: full-length strays ran parallel to the outline = a wire contour; shorter, leaving at an angle
            pl = pl + nout(pl) * (0.0003 + (h_ * 1.6 * t ** 1.6 if rs11.uniform() < 0.65 else h_ * np.sin(np.pi * t ** 0.7) ** 1.1))[:, None]
            al = P.get('stray_a', 0.75) * sstep(0.0, 0.15, t) * (1 - t ** 3); tg = np.gradient(pl, axis=0); wst = rs11.uniform(0.0011, 0.0016) * P.get('stray_w', 1.0)
            for nfn in (None, lambda q_, tg=tg: np.cross(tg, nout(q_))):
                card(pl, wst, side, al, tag=8, nfn=nfn, taper=0.4, root_taper=0.3, soft=1.0, uflag=2000.0)
        # r13 npeel: thin SOLID tapered locks that follow the mass strands, leave the outer surface gradually (peel_h mm at the tip, with a slow wave) and end in a point by width: the outline of the lengths
        # becomes separate strands peeling off a wavy edge instead of a straight cut-out polygon (drawings: every view). Soft-flag cards (alpha-1 centre, soft edges), crossed pair so they show at the silhouette too. Default 0 = hm8.
        rs13 = np.random.default_rng(int(P['seed']) * 977 + (side > 0)); npl = int(P.get('npeel', 0))
        for k in range(npl):
            q = 0.06 + 0.90 * (k + rs13.uniform(0.15, 0.85)) / npl; pl = strand(q, -0.001, tipz=rs13.uniform(P.get('peel_z1', 1.10), 1.26), n=160, sway=rs13.uniform(-0.03, 0.03), swf=rs13.uniform(7, 14), swp=rs13.uniform(0, 6.3))
            z0 = rs13.uniform(P.get('peel_zl', 1.30), P.get('peel_z0', 1.50)); k0 = int(np.argmax(pl[:, 2] < z0)); k1 = min(k0 + max(int((len(pl) - k0) * rs13.uniform(P.get('peel_f0', 0.45), 0.95)), 20), len(pl) - 1)
            if k1 - k0 < 8: continue
            pl = resample(pl[k0:k1], 30); t = np.linspace(0, 1, 30); h_ = rs13.uniform(0.004, 0.012) * P.get('peel_h', 1.0)
            pl = pl + nout(pl) * (0.0004 + h_ * t ** 1.5 * (1 + P.get('peel_wv', 0.35) * np.sin(t * rs13.uniform(4, 9) + rs13.uniform(0, 6.3))))[:, None]
            al = sstep(0.0, 0.10, t) * P.get('peel_a', 1.0); tg = np.gradient(pl, axis=0); wst = rs13.uniform(0.0016, 0.0032) * P.get('peel_w', 1.0)
            for nfn in ((None, lambda q_, tg=tg: np.cross(tg, nout(q_))) if P.get('peel_x', 1) else (lambda q_, tg=tg: np.cross(tg, nout(q_)),)):
                card(pl, wst, side, al, tag=8, nfn=nfn, taper=P.get('peel_tp', 0.6), root_taper=0.3, soft=P.get('peel_soft', 0.5), uflag=2000.0)
# r14 nloose=N (tag 18): loose OUTER locks. Real solid tapered locks that leave the mass between the ear top and the jaw, swing lo_h x 8-22 mm outwards, come back towards the mass and flick out again at the tip (S profile,
# own sway), so every view's outline of the lengths has separate locks with background between them and the mass (drawings: every view). Bold ones (7-12 mm, 5 across) and thin ones (2.5-4.5 mm), twisted so they are not edge-on at the outline.
if P.get('nloose', 0):
    rst14 = rng.bit_generator.state
    for side in (1, -1):
        rl = np.random.default_rng(int(P['seed']) * 2311 + (side > 0)); nlo = int(P['nloose'])
        nel = int(P.get('lo_ear', 0))   # lo_ear=N: the first N locks per side are EAR locks: they leave the mass above the ear top right behind the ear, stand lo_eh m off it down to the lobe and rejoin the mass at jaw height (3/4 far side: the hair pinched to a waist at eye level where it tucks behind the ear)
        for k in range(nel + nlo):
            ear = k < nel
            if ear:
                q = P.get('lo_eq', 0.02) + P.get('lo_edq', 0.07) * k; bold = True; pl = strand(q, -0.001, tipz=rl.uniform(1.16, 1.28), n=220, sway=rl.uniform(-0.008, 0.008), swf=rl.uniform(6, 10), swp=rl.uniform(0, 6.3))
                z0 = P.get('lo_ez0', 1.515) - 0.006 * k; h1 = P.get('lo_eh', 0.014) * rl.uniform(0.8, 1.15); tw = rl.uniform(-1, 1) * 0.4; wd = rl.uniform(0.007, 0.010) * P.get('lo_ew', 1.0); rl.uniform(size=3)
            else:
                q = 0.04 + 0.93 * (k - nel + rl.uniform(0.2, 0.8)) / nlo; bold = rl.uniform() < P.get('lo_bold', 0.45)
                pl = strand(q, -0.001, tipz=rl.uniform(P.get('lo_t0', 1.04), P.get('lo_t1', 1.26)), n=220, sway=rl.uniform(-0.02, 0.02), swf=rl.uniform(6, 12), swp=rl.uniform(0, 6.3))
                z0 = rl.uniform(P.get('lo_z1', 1.40), P.get('lo_z0', 1.50)); h1 = rl.uniform(0.008, 0.022) * P.get('lo_h', 1.0); tw = rl.uniform(-1, 1) * P.get('lo_tw', 0.9)
                wd = rl.uniform(0.007, 0.012) if bold else rl.uniform(0.0025, 0.0045)
            tb = rl.uniform(0.25, 0.45); bk = rl.uniform(0.15, 0.5); fk = rl.uniform(0.3, 1.0); k0 = int(np.argmax(pl[:, 2] < z0))
            if len(pl) - k0 < 40: continue
            n = int(P.get('lo_rows', 34)); pl = resample(pl[k0:], n); t = np.linspace(0, 1, n)
            if ear: zz_ = pl[:, 2]; hh = h1 * (sstep(z0, z0 - 0.035, zz_) * (0.25 + 0.75 * sstep(1.30, 1.37, zz_)) - 0.15 * (1 - sstep(z0, z0 - 0.012, zz_)))
            else: hh = h1 * np.interp(t, [0, tb * 0.5, tb, 0.72, 1.0], [-0.15, 0.55, 1.0, bk, fk])
            hh = lap(hh[:, None], 3, keep=[0])[:, 0]; no_ = nout(pl); tg_ = np.gradient(pl, axis=0); tg_ /= np.linalg.norm(tg_, axis=1, keepdims=True); bb_ = np.cross(tg_, no_)
            wt_ = P.get('lo_wt', 0.0) * (P.get('lo_ewt', 0.3) if ear else 1.0) * rl.uniform(0.4, 1.0) * np.sin(t * rl.uniform(4.0, 8.0) + rl.uniform(0, 6.3)) * sstep(0.0, 0.35, t)   # lo_wt: sideways S wave (m), growing from the root
            pl = pl + no_ * hh[:, None] + bb_ * wt_[:, None]
            add_lock(pl, wd * P.get('lo_w', 1.0), 0.003 if bold else 0.0012, side, tag=18, taper=P.get('lo_tp', 0.55), root_taper=0.12, rootw=0.4, twist=tw, m=(5 if bold else 3), alpha=np.ones(n), uc=q * P.get('uvc_L', 0.30) / UW + (0.0 if side > 0 else 9.0)); M.UV[-1][..., 1] += 0.30   # v offset: no root shadow where they leave the mass
    rng.bit_generator.state = rst14
# apex patch: one smooth comb-over sheet per side over the converging lock roots at the front of the part (the "grey fan")
KB, KF = KB0_, KF0_; Ku40 = sheet_strand(0.0)[:40]; Kt, Kn, Ko, Kd = kframe(Ku40)   # r12: back to the shared (unretreated) frame
if P.get('apex', 0):
    AL = P.get('apex_len', 0.075); AH = P.get('apex_lift', 0.008)
    for side in (1, -1):
        rows = []
        if int(P.get('apex', 1)) == 2:    # whole-part cover (c7: slabby, lowers IoU; kept as an option)
            src = [(sheet_strand(bw, (P['shell_in'] - 0.003) * bw), 0.25 + 0.75 * np.sin(np.pi / 2 * bw) ** 0.6) for bw in np.linspace(0, 1, 9)[:-1]] + \
                  [(strand(q, P['shell_in'] - 0.003, n=240), 1.0) for q in np.linspace(0, 1, 17) ** 1.15]
        else:                             # apex only: over the converging curtain roots between the hairline and the front end of the part
            src = [(sheet_strand(bw, (P['shell_in'] - 0.003) * bw), 0.25 + 0.75 * np.sin(np.pi * bw ** 0.7) ** 0.6) for bw in np.linspace(0, 1, 9)]
        for pl, fk in src:
            d = arclen(pl); pl = resample(pl[d <= AL * (0.8 + 0.2 * fk)], 14); d = arclen(pl)
            lift = 0.0028 + AH * fk * sstep(0.0, 0.026, d) * (1 - sstep(d[-1] * 0.55, d[-1], d) * 1.2)
            q_ = pl + nout(pl) * lift[:, None]; q_[:, 0] = np.maximum(q_[:, 0], 0.0); q_[0, 0] = 0.0; rows.append(q_)
        add_sheet(rows, side, tag=10, u0=1.7 if side > 0 else 9.3, fade=0.03, lo=0.30, edge_lo=0.30, proxy=True)

# r7 root shadow: a dark translucent sheet (cap flag = no sheen, albedo x cap_dark) lying 0.7 mm over the roof between the hairline lip and ~3 cm up: the flat grey ledge reads as hair rising out of shadow (drawing: darkest at the roots, volume above). Its midline carries the part down to the hairline
if P.get('rootsh', 0):   # r7 judge: OFF by default (the part kinked in 3/4 and the shadow was not read; see LOG)
    nx_, nz_ = 25, 11; XW = P.get('rs_xw', 0.056); HH = P.get('rs_h', 0.030); xs_ = np.linspace(-XW, XW, nx_); _ai = np.linspace(0, 0.97, 200); _at = (_ai / 0.97) ** 2 * (3 - 2 * _ai / 0.97); _at = _at ** 2.6
    def fhit(x_, z_):
        ys7 = [float(h_[0][1]) for h_ in (BVH_SOLID.ray_cast(Vector((x_ + dx_, -0.25, z_)), Vector((0, 1, 0)), 0.3) for dx_ in (-0.0013, 0.0013)) if h_[0] is not None and h_[0][1] < -0.06]; return min(ys7) if ys7 else None   # two rays: the mirrored halves leave a crack at x = 0
    zl = []
    for x_ in xs_:
        z_ = 1.53
        while z_ < 1.62 and fhit(x_, z_) is None: z_ += 0.0005
        zl.append(z_)
    zl = np.array(zl); zl = np.minimum(zl, np.concatenate([[zl[0]], np.minimum(zl[:-2], zl[2:]) + 0.002, [zl[-1]]])); zl = lap(np.stack([zl] * 3, 1), 2)[:, 0] + 0.0004; G = np.zeros((nx_, nz_, 3)); TT = np.zeros((nx_, nz_))
    zc_ = np.interp(np.abs(xs_), [0, .02, .035, .05, .062, .075], [1.5800, 1.5805, 1.5790, 1.5690, 1.5540, 1.5380]) + P.get('rs_zc', -0.002); z0_ = np.minimum(zc_, zl) if P.get('rs_ramp', 1) else zl   # ramp: the sheet starts ON the scalp at the cap hairline and rises to the lip of the overhanging forelock (the lip sat 12 mm proud over a flat cap triangle = the 'ledge')
    for i_, x_ in enumerate(xs_):
        hs_ = bvh_skin.ray_cast(Vector((x_, -0.25, z0_[i_])), Vector((0, 1, 0)), 0.3); ps_ = np.array(hs_[0]) + np.array(hs_[1]) * 0.0030; ys_ = float(ps_[1]); z0_[i_] = float(ps_[2]) if z0_[i_] < zl[i_] else z0_[i_]; yl_ = fhit(x_, zl[i_] + 0.0003)
        for j_ in range(nz_):
            z_ = z0_[i_] + (zl[i_] + HH - z0_[i_]) * (j_ / (nz_ - 1)) ** 1.15; y_ = None; zz = z_; TT[i_, j_] = (z_ - z0_[i_]) / (zl[i_] + HH - z0_[i_])
            if z_ < zl[i_] and yl_ is not None: y_ = ys_ + (yl_ - ys_) * ((z_ - z0_[i_]) / max(zl[i_] - z0_[i_], 1e-5)) ** P.get('rs_rp', 0.8)
            while y_ is None and zz < z_ + 0.01: y_ = fhit(x_, zz); zz += 0.001
            G[i_, j_] = (x_, (y_ if y_ is not None else G[i_, j_ - 1][1] if j_ else -0.11), z_)
    for _ in range(2): G[1:-1, :, 1] = np.minimum(G[1:-1, :, 1], (G[:-2, :, 1] + G[2:, :, 1]) * 0.5 + 0.0003); G[:, 1:-1, 1] = np.minimum(G[:, 1:-1, 1], (G[:, :-2, 1] + G[:, 2:, 1]) * 0.5 + 0.0003)   # min-preserving (stay in front of the hair)
    G[..., 1] -= P.get('rs_off', 0.0008); tt = TT; ux = np.abs(xs_)[:, None] / XW
    At = P.get('rs_a', 0.9) * sstep(0.0, 0.06, tt) * (1 - tt) ** P.get('rs_p', 1.2) * (1 - sstep(0.6, 1.0, ux)) * (1 - P.get('rs_mid', 0.25) * (1 - sstep(0.0, 0.012, np.abs(xs_)[:, None])) * tt); Ag = np.interp(At, _at, _ai)
    print('R7 rootsh mid zl %.4f z0 %.4f' % (zl[nx_ // 2], z0_[nx_ // 2]), 'G mid', G[nx_ // 2].round(4).tolist()[:6], 'At', At[nx_ // 2].round(2).tolist(), 'skin y', [round(float(bvh_skin.ray_cast(Vector((0.0, -0.25, z__)), Vector((0, 1, 0)), 0.3)[0][1]), 4) for z__ in (1.58, 1.585, 1.59)])
    Ng = np.zeros_like(G); Ng[..., 1] = -0.35; Ng[..., 2] = -P.get('rs_nz', 0.94); Ng /= np.linalg.norm(Ng, axis=-1, keepdims=True)   # faces forward-DOWN like the underside of an overhang: unlit = a shadow (the cap flag alone is not dark: albedo follows the strand noise)
    M.grid(G, Ng, np.stack([np.full((nx_, nz_), 1000.0), tt * HH], -1), Ag, 14, flip=True)   # constant u: no strand stripes on the shadow
    if P.get('rs_part', 1):   # part line on the sheet: lip -> top of the sheet (the f13 strip above starts ~13 mm over the hairline behind a notch)
        im = nx_ // 2; pp_ = G[im].copy()
        for j_ in range(nz_):   # the strip must clear every lock surface within 3 mm of the midline (lock faces between vertices buried it)
            hs7 = [float(h_[0][1]) for h_ in (BVH_SOLID.ray_cast(Vector((dx_, -0.25, pp_[j_][2])), Vector((0, 1, 0)), 0.3) for dx_ in (-0.003, -0.002, -0.001, 0.001, 0.002, 0.003)) if h_[0] is not None and h_[0][1] < -0.06]
            pp_[j_, 1] = min([pp_[j_, 1]] + hs7) - P.get('rs_pf', 0.0010)
        pp_[1:-1, 1] = np.minimum(pp_[1:-1, 1], (pp_[:-2, 1] + pp_[2:, 1]) * 0.5); sk7 = np.array([np.array(r__[0]) + np.array(r__[1]) * 0.0038 for r__ in (bvh_skin.ray_cast(Vector((0.0, -0.25, z__)), Vector((0, 1, 0)), 0.3) for z__ in np.arange(P.get('rs_pz0', 1.577), pp_[0][2] - 0.002, 0.0015))]); pp_ = np.concatenate([sk7, pp_]) if len(sk7) else pp_; d7 = arclen(pp_); hw7 = P.get('rs_pw', 0.0011) * (0.8 + 0.2 * sstep(0.0, 0.012, d7))
        Pg7 = np.stack([pp_ + np.array([sx, 0.0003 * abs(sx), 0]) * hw7[:, None] for sx in (-1, 0, 1)]); Ap7 = P.get('rs_pa', 0.95) * sstep(0.0, 0.0015, d7) * (1 - 0.5 * sstep(d7[-1] * 0.5, d7[-1], d7))
        M.grid(Pg7, np.tile(np.array([0, -1.0, 0.2]) / 1.02, (3, len(pp_), 1)), np.stack([np.repeat(np.array([3000.0, 3000.02, 3000.04])[:, None], len(pp_), 1), np.repeat(d7[None, :] + 0.5, 3, 0)], -1), np.stack([Ap7 * 0, Ap7, Ap7 * 0]), 11)
# r4 part line: a thin skin-coloured strip floating just above the part from the hairline over the crown (UV flag 3000 -> shader blends to part_color)
if P.get('part', 1):
    s0 = strand(0.0, 0.0, n=200)[0]; zz_ = np.linspace(s0[2], ZT, 14)[1:]; fr = ring(zz_, -np.ones(len(zz_))); tp = ring(np.full(12, ZT), np.linspace(-1, P.get('part_back', 0.9), 12))[1:]
    k0 = Ku40[0].copy(); pp = np.concatenate([[k0 + (k0 - s0) * 0.25], [k0], [(k0 + s0) / 2], [s0], fr, tp]); pp[:, 0] = 0; pp = resample(lap(pp, 3), 44); d_ = arclen(pp); pzz = P.get('part_zig', 0.0005) * (np.sin(d_ * 310 + 1.3) * 0.6 + np.sin(d_ * 127 + 0.4))
    aV = np.concatenate(M.V); aV = aV[np.abs(aV[:, 0]) < P.get('part_xw', 0.003)]; no_ = nout(pp); lf = np.zeros(len(pp))   # r6: was 3 mm: lock faces spanning from the midline verts to prouder verts 5 mm out covered all but a sub-pixel sliver of the strip near the hairline (the 'notch')
    for i_, p_ in enumerate(pp):       # hug the real top of the hair at the midline (locks stack up to several mm over the ring surface)
        m_ = np.linalg.norm(aV[:, 1:] - p_[1:], axis=1) < 0.007
        if m_.any(): lf[i_] = max(float(((aV[m_] - p_) @ no_[i_]).max()), 0.0)
    for _ in range(3): lf[1:-1] = np.maximum(lf[1:-1], 0.5 * (lf[:-2] + lf[2:]))
    pp_o, d_o = pp.copy(), d_.copy()
    if P.get('part_ray', 1):   # r6: the strip follows the real outer envelope of the hair at the midline, found by rays from outside (the old chord hairline -> first shell root ran up to 13 mm INSIDE the forelock overhang: the part 'stopped at a notch' 1.5 cm above the hairline)
        V_ = np.concatenate(M.V); F_ = np.concatenate(M.F)[np.concatenate(M.tag) <= 5]; bvp = BVHTree.FromPolygons([tuple(v) for v in V_], [tuple(int(i) for i in f if i >= 0) for f in F_]); Cc = np.array([0.0, -0.02, 1.555]); hp = []
        for th in np.radians(np.linspace(P.get('part_th0', 2.0), P.get('part_th1', 150.0), 90)):
            dr_ = np.array([0.0, -np.cos(th), np.sin(th)]); rm = 0.0
            for xo in (-0.004, -0.002, 0.002, 0.004):
                h_ = bvp.ray_cast(Vector(Cc + dr_ * 0.25 + np.array([xo, 0, 0])), Vector(-dr_), 0.25)
                if h_[0] is not None: rm = max(rm, 0.25 - h_[3])
            if rm > 0.03: hp.append(Cc + dr_ * (rm + P.get('part_lift', 0.0007)))
        hp = np.array(hp); print('R6 part ray: first hit', hp[0].round(4).tolist(), 'n', len(hp)); hp = lap(hp, 6)
        sk_ = [np.array(r_[0]) + np.array(r_[1]) * P.get('part_sk', 0.0028) for r_ in (bvh_skin.find_nearest(Vector((0.0, -0.11, z_))) for z_ in np.arange(P.get('part_z0', 1.5685), hp[0][2] - 0.001, 0.002))]   # the cap's root gradient reads as hair ~1 cm below the nominal hairline: the strip runs down the scalp to the VISIBLE hairline
        if sk_: hp = np.concatenate([np.array(sk_), hp])
        hp[:, 0] = 0; pp = resample_r(hp, 44, 0.035, 14); d_ = arclen(pp); pzz = P.get('part_zig', 0.0003) * (np.sin(d_ * 310 + 1.3) * 0.6 + np.sin(d_ * 127 + 0.4))   # 44 even samples were 7 mm apart: the scalp stretch got one vertex
        kpath, kd_ = pp.copy(), d_.copy()
    if int(P.get('part_ray', 1)) != 2:   # r6 judge: the envelope strip read as a wide jagged staircase; the f13 strip (partly under the lock roots) reads as a thin clean part. The ray path is kept for the keel only
        pp, d_ = pp_o, d_o; pzz = P.get('part_zz', 0.0) * (np.sin(d_ * 310 + 1.3) * 0.6 + np.sin(d_ * 127 + 0.4))   # r11 part_zz: the f13 strip was ruler-straight
        pp = pp + no_ * (lf + P.get('part_lift', 0.0007) + P.get('part_lift0', 0.0022) * (1 - sstep(0.02, 0.045, d_)))[:, None]; 
    PR2 = int(P.get('part_ray', 1)) == 2; pp = lap(pp, 0 if PR2 else 2); hw_ = P.get('part_w', 0.0013) * (1 - 0.7 * sstep(0.01, d_[-1] * 0.6, d_))   # r5: extra lift over the first 3 cm (lock surfaces between vertices hid the strip: the part stopped short of the hairline)
    if P.get('keel', 1) and P.get('part_ray', 1):   # r6: opaque sheet in the midline plane under the part, envelope -> 7 mm down. In profile the background showed through between the lifted lock roots of both sides (pale dashes on the crown silhouette; the shell is sunk 2.8 mm there). Edge-on from the front
        km = kd_ > 0.03; kp = kpath[km] - nout(kpath[km]) * 0.0004; Kg = np.stack([kp, kp - nout(kp) * 0.007]); M.grid(Kg, nout(Kg), np.stack([np.stack([np.full(km.sum(), 2.0), np.full(km.sum(), 2.1)]), np.stack([kd_[km], kd_[km]]) * (0.0 if TP else 1.0)], -1), np.ones(Kg.shape[:2]), 1)   # r11: keel v = 0 with tips=1, so the shader's root shadow keeps it dark (it showed as a grey bow-tie at the front end of the part)
    hw_ = hw_ * (1 + (P.get('part_wn', 0.35) if PR2 else 0.0) * np.sin(d_ * 443 + 2.1)); pp[:, 0] += pzz * sstep(0.004, 0.02, d_)
    Pg = np.stack([pp + np.array([sx * 1.0, 0, 0]) * hw_[:, None] - (np.abs(sx) * 0.0008) * nout(pp) for sx in (-1, 0, 1)])
    Ap = P.get('part_a', 0.8) * sstep(0.0, 0.003, d_) * (1 - 0.85 * sstep(d_[-1] * 0.08, d_[-1] * 0.6, d_)) * (1 - sstep(d_[-1] * P.get('part_f0', 0.37 if PR2 else 0.6), d_[-1] * P.get('part_f1', 0.58 if PR2 else 0.85), d_)) ; Ag = np.stack([Ap * 0.0, Ap, Ap * 0.0])
    UVg = np.stack([np.repeat(np.array([3000.0, 3000.02, 3000.04])[:, None], len(pp), 1), np.repeat(d_[None, :] + P.get('part_v0', 0.0), 3, 0)], -1)
    if P.get('part_dbg', 0):
        V_ = np.concatenate(M.V); F_ = np.concatenate([f[:, :4] if f.shape[1] == 4 else f for f in M.F]); TGd = np.concatenate(M.tag)
        bv = BVHTree.FromPolygons([tuple(v) for v in V_], [tuple(int(i) for i in f if i >= 0) for f in F_])
        for i_ in range(0, 16):
            p_ = Pg[1, i_]; h = bv.ray_cast(Vector(p_ + np.array([0, -0.05, 0.0])), Vector((0, 1, 0)), 0.2)
            print('PARTDBG', i_, 'd %.4f' % d_[i_], 'p', p_.round(4).tolist(), 'A %.2f' % Ap[i_], 'lf %.4f' % lf[i_], 'hit dy mm %.2f tag %s' % ((h[0][1] - p_[1]) * 1000, TGd[h[2]]) if h[0] is not None else 'nohit')
    M.grid(Pg, nout(Pg), UVg, Ag, 11)
# ------------------------------------------------------------------ scalp cap with soft hairline (head skin, offset; subdivided near the hairline so the alpha ramp is smooth)
CAP_EB = P.get('cap_eb', 0.0)
def hair_sd(p):
    """signed 'inside the hair-covered scalp' distance (m, + = scalp)"""
    x, y, z = abs(p[0]), p[1], p[2]
    zh = np.interp(x, [0, .02, .035, .05, .062, .075], [1.5800, 1.5805, 1.5790, 1.5690, 1.5540, 1.5380])           # forehead hairline height
    ys = np.interp(z, [1.38, 1.40, 1.455, 1.468, 1.482, 1.50, 1.53, 1.56], [0.075 - CAP_EB, 0.052 - CAP_EB, 0.047 - CAP_EB, 0.042 - CAP_EB, -0.014, -0.028, -0.048, -0.062])   # side hairline (front limit), j2 ear; r10 cap_eb: the hairline BEHIND the ear moves forward with the ear (the table was made for the j2 ear, 15 mm further back: a bare skin strip behind the q8 ear)
    front = (z - zh) * 1.3; sidev = (y - ys)
    sb = max(0.0068 * np.clip((z - 1.455) / 0.030, 0, 1) ** 1.1 - abs(y + 0.0165) - 1.5 * max(1.455 - z, 0), 0.0048 * np.clip((z - 1.468) / 0.020, 0, 1) ** 1.1 - abs(y + 0.0265) - 1.5 * max(1.468 - z, 0)) if (z < 1.497 and P.get('sbtongue', 0)) else -1.0   # sideburn: two soft pointed tongues in front of the ear
    return max(front, sidev) if z > 1.50 else max(sidev, sb)
print('R5 K edge hair_sd mm', [round(float(hair_sd(p)) * 1000, 1) for p in Ku40[:20]])
if P['cap']:
    ears = D['bG_ears']; Vb = D['bV']; Nb = D['bN']; Tb = D['bT']
    sd = np.array([hair_sd(p) for p in Vb]); ok = (Vb[:, 2] > 1.385) & (ears < 0.2) & (sd > -0.030)   # r5: was -0.010: the cap ended inside its own alpha ramp at the forehead (alpha .6 at its last vertex row = a hard hairline)
    ft = Tb[ok[Tb].all(1)]; used = np.unique(ft); re = -np.ones(len(Vb), int); re[used] = np.arange(len(used))
    cp = list(Vb[used] + Nb[used] * 0.0018); cn = list(Nb[used]); tri = [tuple(t) for t in re[ft]]
    for lvl in range(int(P.get('capsub', 2))):
        csd = np.array([hair_sd(p) for p in cp]); mid = {}; out = []
        def mp(i, j):
            k = (min(i, j), max(i, j))
            if k not in mid:
                mid[k] = len(cp); cp.append((cp[i] + cp[j]) / 2); n_ = cn[i] + cn[j]; cn.append(n_ / np.linalg.norm(n_))
            return mid[k]
        for (i, j, k) in tri:
            if min(abs(csd[i]), abs(csd[j]), abs(csd[k])) < (0.013, 0.0075, 0.004)[lvl] or min(csd[i], csd[j], csd[k]) < 0 < max(csd[i], csd[j], csd[k]):
                a_, b_, c_ = mp(i, j), mp(j, k), mp(k, i); out += [(i, a_, c_), (a_, j, b_), (c_, b_, k), (a_, b_, c_)]
            else: out.append((i, j, k))
        tri = out
    cp = np.array(cp); cn = np.array(cn); csd = np.array([hair_sd(p) for p in cp]); tri = np.array(tri)
    tri = tri[(csd[tri] > -(P.get('cap_lo', 0.012) + P.get('capoff', 0.002) + 0.0005)).any(1)]
    dn = np.stack([np.sign(cp[:, 0] + 1e-9) * 0.6, np.zeros(len(cp)), -np.ones(len(cp))], 1); dn -= cn * (dn * cn).sum(1, keepdims=True); dn /= np.maximum(np.linalg.norm(dn, axis=1, keepdims=True), 1e-9)
    az = np.arctan2(cp[:, 0], -(cp[:, 1] - 0.0)); uv = np.stack([az * 0.09 / UW * 11.0 + 1000.0, 1.62 - cp[:, 2]], 1)   # u >= 500 flags the cap for the shader (soft gradient, no sharpened comb)
    Ac = 0.03 + 0.97 * sstep(-P.get('cap_lo', 0.012), P.get('cap_hi', 0.0035), csd + P.get('capoff', 0.002) * (cp[:, 2] > 1.50))                    # alpha-atlas v: sparse fine comb at the hairline -> solid
    _m = (np.abs(cp[:, 0]) < 0.004) & (cp[:, 1] < 0) & (cp[:, 2] > 1.55) & (cp[:, 2] < 1.60); _o = np.argsort(cp[_m, 2]); print('R5 capmid z/csd/A', np.round(np.stack([cp[_m, 2][_o], csd[_m][_o] * 1000, Ac[_m][_o]], 1), 3).tolist()[:14])
    b = M.n; M.V.append(cp); M.N.append(cn); M.UV.append(uv); M.FL.append(dn); M.A.append(Ac); M.F.append(np.concatenate([tri + b, -np.ones((len(tri), 1), int)], 1)); M.tag.append(np.full(len(tri), 6)); M.n += len(cp)

# ------------------------------------------------------------------ assemble
V, N, UV, FL, A, F, TG = M.cat()
if P.get('raydbg', 0):
    bvd = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in f if i >= 0) for f in F])
    for x__ in (0.0005, 0.010):
        for z__ in (1.570, 1.574, 1.578, 1.582, 1.586, 1.590):
            o_ = np.array([x__, -0.25, z__]); hits = []
            for _ in range(8):
                h = bvd.ray_cast(Vector(o_), Vector((0, 1, 0)), 0.3)
                if h[0] is None or h[0][1] > -0.05: break
                hits.append('t%d y%.4f a%.2f' % (TG[h[2]], h[0][1], A[[i for i in F[h[2]] if i >= 0]].mean())); o_ = np.array(h[0]) + np.array([0, 0.0001, 0])
            sk = bvh_skin.ray_cast(Vector((x__, -0.25, z__)), Vector((0, 1, 0)), 0.3); print('RAYDBG x %.4f z %.3f skin y %.4f |' % (x__, z__, sk[0][1]), ' '.join(hits))
if P.get('hide'):
    kp = ~np.isin(TG, [int(c) for c in str(int(P['hide']))]); F = F[kp]; TG = TG[kp]
dsk = np.array([bvh_skin.find_nearest(Vector(p))[3] if p[2] > 1.38 else 0.03 for p in V]); V[:, 0] += (P['xoff'] + corr('dxo', V[:, 2])) * sstep(0.004, 0.022, dsk)
# r6 part gap: below the first envelope hit the comb fringes of the curtain sheet / lock roots of both sides met at x = 0 in front of the scalp and hid the part's last cm; keep them 1 mm either side so the strip on the scalp shows down to the hairline
if P.get('pgap', 0.0):
    TGg = np.zeros(len(V), int)
    for k_ in range(F.shape[1]): m_ = F[:, k_] >= 0; TGg[F[m_, k_]] = TG[m_]
    gw_ = P.get('pgap', 0.0) * sstep(P.get('pgap_z1', 1.600), P.get('pgap_z0', 1.588), V[:, 2]) * (V[:, 1] < -0.085) * ((TGg >= 1) & (TGg <= 5))
    mg = np.abs(V[:, 0]) < gw_; V[mg, 0] = np.where(V[mg, 0] >= 0, 1.0, -1.0) * gw_[mg]; print('R6 part gap verts', int(mg.sum()))
# r4 part groove: near the midline the hair sinks to the scalp over the forehead slope so the part line sits ON the scalp (no parallax in 3/4 views) and the hair swells up either side of it
if P.get('groove', 0):
    TGv0 = np.zeros(len(V), int)
    for k_ in range(F.shape[1]): m_ = F[:, k_] >= 0; TGv0[F[m_, k_]] = TG[m_]
    gw = P.get('gw', 0.009); gi = np.nonzero((np.abs(V[:, 0]) < gw) & (V[:, 1] < -0.03) & (V[:, 2] > 1.565) & (TGv0 != 6) & (TGv0 != 7))[0]
    for i in gi:
        loc, nr, _, dist = bvh_skin.find_nearest(Vector(V[i])); loc = np.array(loc)
        g_ = (1 - (abs(V[i, 0]) / gw) ** 1.5) ** P.get('gpow', 2.0) * float(sstep(P.get('g_y1', -0.040), P.get('g_y0', -0.085), V[i, 1])) * P.get('gdepth', 1.0) * float(sstep(1.5815, 1.593, V[i, 2]))
        if dist > 0.0016: V[i] = loc + (V[i] - loc) * ((0.0016 + (dist - 0.0016) * (1 - g_)) / dist)
        if TGv0[i] == 11: V[i] = V[i] + np.array(nr) * 0.0012 * g_
    print('R4 groove verts', len(gi))
wp = (1 - sstep(0.0, 0.032, np.abs(V[:, 0]))) * sstep(1.50, 1.54, V[:, 2]) * (TG_v_ok if False else 1.0)
Nc = N.copy(); Nc[:, 0] = 0; Nc /= np.maximum(np.linalg.norm(Nc, axis=1, keepdims=True), 1e-9); N = N * (1 - wp[:, None]) + Nc * wp[:, None]; _nn = np.linalg.norm(N, axis=1); _bad = ~(_nn > 1e-6); N[_bad] = (0.0, 0.0, 1.0); _nn[_bad] = 1.0; N /= _nn[:, None]; print('R6 degenerate midline normals fixed', int(_bad.sum()))   # r6: a normal pointing straight sideways at the part became 0/0 = NaN = white slivers on the crown silhouette in profile (in every build up to f13)
Fc = np.tile(np.array([0.0, 1.0, 0.0]), (len(V), 1)); Fc -= N * (Fc * N).sum(1, keepdims=True); Fc /= np.maximum(np.linalg.norm(Fc, axis=1, keepdims=True), 1e-9)
wf = (wp * 0.9)[:, None]; FL = FL * (1 - wf) + Fc * wf; FL /= np.maximum(np.linalg.norm(FL, axis=1, keepdims=True), 1e-9)
# optional: clear the ear of a newer face build (EARNPZ = npz written by earchk.py with EAROUT=...): verts inside or within 3 mm are pushed out along the ear normal
if os.environ.get('EARNPZ'):
    TGv = np.zeros(len(V), int)
    for k_ in range(F.shape[1]): m_ = F[:, k_] >= 0; TGv[F[m_, k_]] = TG[m_]
    E_ = np.load(os.environ['EARNPZ']); eb = BVHTree.FromPolygons([tuple(v) for v in E_['V']], [tuple(int(i) for i in p) for p in E_['P']] + [tuple(int(i) for i in p) for p in E_['Q']]); npush = 0
    for it in range(2):
        for i in np.nonzero((V[:, 2] > 1.39) & (V[:, 2] < 1.50) & (np.abs(V[:, 0]) > 0.05) & ((TGv < 6) | (TGv == 15) | (TGv == 16) | (TGv == 18)))[0]:
            r_ = eb.find_nearest(Vector(V[i]), 0.02)
            if r_[0] is None: continue
            loc, nr, _, d = r_; loc = np.array(loc); nr = np.array(nr); ins = (V[i] - loc) @ nr < 0
            if ins or d < 0.003: V[i] = loc + nr * 0.003; npush += 1
    print('EARPUSH', npush)
# skin weights: Head above the collar; spring chains below
BN = ['Head'] + [f'Spring_Hair{c}{i}' for c in ('SideR', 'BackR', 'BackC', 'BackL', 'SideL', 'FrontL', 'FrontR') for i in (1, 2, 3, 4)]
Wt = np.zeros((len(V), len(BN)), np.float32)
z = V[:, 2]; x = V[:, 0]; y = V[:, 1]
cx = np.array([-0.125, -0.065, 0.0, 0.065, 0.125]); cw = np.exp(-0.5 * ((x[:, None] - cx[None]) / 0.038) ** 2); cw /= cw.sum(1, keepdims=True)
front = (y < 0.0) & (z < 1.40);
if P.get('fpv', 0):   # r8: the panel now starts BEHIND the ear (y > 0): the whole panel (tag 5) rides the Front chains, not only its y < 0 part (a lock crossing y = 0 would be split between two chains)
    TGw = np.zeros(len(V), int)
    for k_ in range(F.shape[1]): m_ = F[:, k_] >= 0; TGw[F[m_, k_]] = TG[m_]
    front = ((y < 0.0) | (TGw == 5)) & (z < 1.40)
zj = np.array([1.40, 1.30, 1.20, 1.10]);
hb = [0.055, 0.03, 0.03, 0.03]
seg = np.stack([sstep(zj[i] + hb[i], zj[i] - hb[i], z) - (sstep(zj[i + 1] + hb[i + 1], zj[i + 1] - hb[i + 1], z) if i < 3 else 0) for i in range(4)], 1)   # weight of chain bone i
hw = 1 - seg.sum(1); Wt[:, 0] = hw
for ci in range(5):
    for i in range(4): Wt[:, 1 + ci * 4 + i] = seg[:, i] * cw[:, ci] * (~front)
for i in range(4):
    Wt[:, 1 + 5 * 4 + i] = seg[:, i] * (front & (x > 0)); Wt[:, 1 + 6 * 4 + i] = seg[:, i] * (front & (x <= 0))
if P.get('fp9', 0) and P.get('f9_body', 1):   # r9: chest locks LIE on the jacket: forward of the shoulder crest they follow the body (Spine2 / shoulder), behind it the head. No Front spring chain (it dragged the panel across the chest when the head turned)
    BN += ['Spine2', 'LeftShoulder', 'RightShoulder']; Wt = np.concatenate([Wt, np.zeros((len(V), 3), np.float32)], 1)
    m5 = TGw == 5; wb = sstep(0.040, -0.010, y) * m5; shw = 0.5 * sstep(1.26, 1.32, z)
    Wt[m5] = 0; Wt[m5, 0] = (1 - wb)[m5]; Wt[m5, -3] = (wb * (1 - shw))[m5]; Wt[m5, -2] = (wb * shw * (x > 0))[m5]; Wt[m5, -1] = (wb * shw * (x <= 0))[m5]
Wt /= Wt.sum(1, keepdims=True)

def _tgv14():   # r14: per-vertex layer tag
    t_ = np.zeros(len(V), int)
    for k_ in range(F.shape[1]): m_ = F[:, k_] >= 0; t_[F[m_, k_]] = TG[m_]
    return t_
np.savez(H3 + f'/out/{TAG}_hair.npz', V=V, F=F, TG=TG, A=A)   # r8: for the CPU probe (cpu8.py)
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new('JadeHair')
faces = [tuple(int(i) for i in f if i >= 0) for f in F]
me.from_pydata([tuple(v) for v in V], [], faces); me.update()
lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv)
u1 = me.uv_layers.new(name='UVMap'); u1.data.foreach_set('uv', UV[lv].reshape(-1).astype(np.float64))
if P.get('uv2', 0):   # r13 uv2=1: second UV = (turns around the head axis from the front, -0.5..0.5; height z in metres) of the REST position: a coordinate that is continuous in space across every card and layer (UVMap jumps at each lock overlap), for lock-scale tone in the shader (film_hair3 streak_uv2)
    U2 = np.stack([np.arctan2(V[:, 0], -(V[:, 1] - 0.008)) / (2 * np.pi), V[:, 2]], 1); U2[:, 1] += 10.0 * (np.isin(_tgv14(), [16]) if P.get('ul_ns', 0) else 0.0); u2 = me.uv_layers.new(name='UV2'); u2.data.foreach_set('uv', U2[lv].reshape(-1).astype(np.float64)); me.uv_layers.active = u1
ca = me.color_attributes.new('Flow', 'FLOAT_COLOR', 'POINT')
ca.data.foreach_set('color', np.concatenate([FL * 0.5 + 0.5, A[:, None]], 1).reshape(-1).astype(np.float64)); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
for p in me.polygons: p.use_smooth = True
me.normals_split_custom_set_from_vertices([tuple(n) for n in N])
o = bpy.data.objects.new('JadeHair', me); bpy.context.scene.collection.objects.link(o)
for gi, g in enumerate(BN):
    vg = o.vertex_groups.new(name=g); nz = np.nonzero(Wt[:, gi] > 1e-4)[0]
    for i in nz: vg.add([int(i)], float(Wt[i, gi]), 'REPLACE')
o.modifiers.new('Armature', 'ARMATURE')
img = bpy.data.images.load(H3 + '/out/hair3_alpha.png'); img.pack()
m = bpy.data.materials.new('JadeHair3Alpha'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
bs.inputs['Roughness'].default_value = 0.6
vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Flow'
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
nt.links.new(tx.outputs['Color'], mx.inputs[6]); nt.links.new(vc.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], bs.inputs['Base Color'])
ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; nt.links.new(tx.outputs['Alpha'], ml.inputs[0]); nt.links.new(vc.outputs['Alpha'], ml.inputs[1]); nt.links.new(ml.outputs[0], bs.inputs['Alpha'])
try: m.surface_render_method = 'DITHERED'
except Exception: pass
me.materials.append(m)
me.calc_loop_triangles()
bpy.ops.wm.save_as_mainfile(filepath=f'{H3}/out/{TAG}_hair.blend')
cnt = {int(t): int((TG == t).sum()) for t in np.unique(TG)}
print('GEN', TAG, 'verts', len(V), 'tris', len(me.loop_triangles), 'faces by tag', cnt)
json.dump(dict(tag=TAG, params=P, verts=len(V), tris=len(me.loop_triangles), by_tag=cnt), open(f'{H3}/out/{TAG}_gen.json', 'w'))
