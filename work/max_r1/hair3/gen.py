# blender -b build/m38.blend -P gen.py (hair2: newuv=1 -> flagged UVs for the hair2 shader) -- TAG [k=v ...] : build Max's hair -> out/TAG_hair.blend (object JadeHair, material JadeHairAlpha)
# Method: star-shaped fields over a direction grid around a head centre C:
#   rs = scalp radius (ray cast of Body), rh = visual hull of the drawings' silhouettes (all views), hcov = "the drawing shows hair here"
#   (hair matte at the hull point, views weighted by facing). Locks = tapered diamond blades rooted on the scalp, walking away from a crown
#   whorl, rising to the hull, trimmed where the drawing stops showing hair (fringe points, side points above the ears, nape points).
#   Under them an opaque inner mass. One mesh, one material, Flow colours, custom normals from the smooth radial proxy, Head-bone skinned.
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]
P = dict(cx=0.0, cy=-0.015, cz=1.50, nt=120, nf=240, thr=0.5, tmin=0.005, nlock=420, spacing=0.0075, lmin=0.035, lmax=0.075, w0=0.016, wj=0.35,
         wy=0.45, wz=1.0, grav=0.5, twist=18.0, lift=0.0, etip=0.30, hrat=0.30, massf=0.55, erode=3, seed=3, browz=1.522, hullviews='head_front,head_q34_l,head_q34_r,head_profile_l,head_profile_r,head_q34_low,head_q34_high,head_back', sig=0.3, wprof=1.5, soft=2, topoff=0.0, tau=0.008, hcw=0.1, sig3=0.2, cap3=0.025,
         nproxy=0.55, nring=16, a0=0.12, ra=0.24, wl=0.022, lenf=1.8, wover=1.25, wmax=0.03, smin=0.014, eroot=0.25, mdepth=0.0, mstep=2, edgew=1.0, cap=1, cap_lo=0.2, cap_hi=0.8, caperode=4, capoff=0.0008, browx=0.068, earclr=0.012, hblur=1, corr='none', mdtop=0.0, tuft=0, thrtrim=0.3, overshoot=0.004, epow=1.0, erise=0.85, tpow=0.8, tb=0.0, rgrow=0.0, frontlen=1.0, inset=0.0015, pinch=0.75, roof=2.0, newuv=1, rb0=-0.002, hcback=0.7, capdil=0, capblur=2, guided=0, gdy=0.0, gwf=1.1, gwmax=0.03, glen=0.045, gtrim=0.25, gx=0.075, gz=1.60, glift=0.002, grise=0.35, earcap=0.004, gtemple=0, gtdy=6.0, gtlen=0.04, gtw=0.014, pvk=0.0, pg0=0.45, pg1=0.75, nape=0.0, znape=1.40, thrside=0.0, ovside=1.0, vetov='', vetopx=4, vf=-0.1, vetoy0=0, vetomass=0, vetog=0, spk=0.0, spz0=0.5, spz1=0.8, spt0=0.5, lenb=1.0, lbz=1.0, ajit=0.2, ljit0=0.85, ljit1=1.2, pjit=0.15, gtilt=0.0, spdn=0.0, sspk='', spoff=0.012, sdep=0.006, swf=0.9, stp=0.9, sjit=0.0, smaxw=0.03, sminh=0.002, smode=1, slen=0.04, shr=0.5, szm=0.0, spw=1.5, protv='', protx=0.6, protf=0.1)
for kv in a[1:]:
    k, v = kv.split('='); P[k] = type(P[k])(v) if not isinstance(P[k], str) else v
rng = np.random.default_rng(P['seed'])
C = np.array([P['cx'], P['cy'], P['cz']])
def sstep(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- Body BVH
body = bpy.data.objects['Body']; dg = bpy.context.evaluated_depsgraph_get(); be = body.evaluated_get(dg); bm = be.to_mesh()
BV = np.array([body.matrix_world @ v.co for v in bm.vertices]); BT = [tuple(p.vertices) for p in bm.polygons]
bvh = BVHTree.FromPolygons([tuple(v) for v in BV], BT)
from mathutils.kdtree import KDTree
EARV = BV[(np.abs(BV[:, 0]) > 0.083) & (BV[:, 2] > 1.40) & (BV[:, 2] < 1.53)]
if 'ears' in body.vertex_groups and len(body.data.vertices) == len(BV):   # hair2: the face build's ear vertex group (the |x|>.083 box missed the inner ear)
    gi_ = body.vertex_groups['ears'].index
    ew = np.array([max([g.weight for g in v.groups if g.group == gi_] + [0]) for v in body.data.vertices])
    EARV = np.concatenate([EARV, BV[ew > 0.5]])
kde = KDTree(len(EARV)); print('EARV', len(EARV))
for i, p in enumerate(EARV): kde.insert(Vector(p), i)
kde.balance()
def near_ear(p, r): return len(EARV) > 0 and kde.find(Vector(p))[2] < r

# ---------------------------------------------------------------- direction grid (pole at -z, under the chin)
NT, NF = P['nt'], P['nf']
th = (np.arange(NT) + 0.5) / NT * np.pi; ph = (np.arange(NF) + 0.5) / NF * 2 * np.pi - np.pi
TH, PH = np.meshgrid(th, ph, indexing='ij')
D = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), -np.cos(TH)], -1)          # (NT, NF, 3)
def dir2grid(d):
    d = d / np.linalg.norm(d, axis=-1, keepdims=True)
    t = np.arccos(np.clip(-d[..., 2], -1, 1)) / np.pi * NT - 0.5; f = (np.arctan2(d[..., 1], d[..., 0]) + np.pi) / (2 * np.pi) * NF - 0.5
    return t, f
def look(G, d):
    t, f = dir2grid(np.atleast_2d(d)); t = np.clip(t, 0, NT - 1.001); t0 = np.floor(t).astype(int); ft = t - t0
    f0 = np.floor(f).astype(int); ff = f - f0; f0 %= NF; f1 = (f0 + 1) % NF
    return (G[t0, f0] * (1 - ft) * (1 - ff) + G[t0 + 1, f0] * ft * (1 - ff) + G[t0, f1] * (1 - ft) * ff + G[t0 + 1, f1] * ft * ff)
# scalp radius
rs = np.full((NT, NF), np.nan)
for i in range(NT):
    for j in range(NF):
        hit = bvh.ray_cast(Vector(C), Vector(D[i, j]), 0.3)
        if hit[0] is not None: rs[i, j] = hit[3]
rs = np.where(np.isnan(rs), np.nanmedian(rs), rs)
# masks + cameras
MK = np.load(HD + '/out/refmask.npz'); CAMS = {v: cam(v) for v in VALL}
def mlook(v, kind, pts):
    p = proj(CAMS[v], pts); x = np.clip(np.round(p[..., 0]).astype(int), 0, 1023); y = np.clip(np.round(p[..., 1]).astype(int), 0, 1023)
    return MK[f'{v}_{kind}'][y, x]
HV = VALL if P['hullviews'] == 'all' else P['hullviews'].split(',')
steps = np.arange(-0.004, 0.10, 0.001)
pts = C + D[:, :, None, :] * (rs[:, :, None] + steps[None, None, :])[..., None]
# soft hull: each view's own exit radius, weighted by how much that view sees direction d edge-on (silhouette-relevant)
num = np.zeros((NT, NF)); den = np.zeros((NT, NF)) + 1e-9; hard = np.ones((NT, NF, len(steps)), bool)
for v in HV:
    iv = mlook(v, 'sil', pts); fo = np.argmax(~iv, axis=2); fo[iv.all(2)] = len(steps) - 1
    rv = rs + steps[np.maximum(fo - 1, 0)]
    w = np.exp(-((D @ camdir_b(CAMS[v])) / P['sig']) ** 2) * (P['wprof'] if 'profile' in v else 1.0)
    num += w * rv; den += w; hard &= iv
fo = np.argmax(~hard, axis=2); fo[hard.all(2)] = len(steps) - 1; rhard = rs + steps[np.maximum(fo - 1, 0)]
rmin = np.full((NT, NF), 9.0); RV = {}; DC = {}
for v in HV:
    iv = mlook(v, 'sil', pts); fo = np.argmax(~iv, axis=2); fo[iv.all(2)] = len(steps) - 1
    rv = rs + steps[np.maximum(fo - 1, 0)]; dc = D @ camdir_b(CAMS[v])
    if 'profile' not in v: rv = rv + P['topoff'] * np.clip(D[..., 2], 0, None) ** 2     # crown-height conflict: the profile drawings (through their cameras) are taller
    rmin = np.minimum(rmin, rv + P['tau'] * (1 - np.exp(-(dc / P['sig']) ** 2)) + P.get('off_' + v, 0.0))
    RV[v] = rv; DC[v] = dc
num3 = np.zeros((NT, NF)); den3 = np.zeros((NT, NF)) + 1e-9
for v in HV:
    w = np.exp(-(DC[v] / P['sig3']) ** 2) * (P['wprof'] if 'profile' in v else 1.0)
    num3 += w * np.minimum(RV[v], rhard + P['cap3']); den3 += w
rsoft3 = num3 / den3
rh = {1: num / den, 2: rmin, 3: rsoft3}.get(P['soft'], rhard)

# light smoothing of the hull radius (wrap in phi)
def blur(G, k=1):
    out = G.copy()
    for _ in range(k):
        out = (np.roll(out, 1, 1) + np.roll(out, -1, 1) + out * 2) / 4
        out[1:-1] = (out[:-2] + out[2:] + out[1:-1] * 2) / 4
    return out
rh = blur(rh, P['hblur']) + P['rgrow']
if P['corr'] != 'none': rh = rh + np.load(P['corr'])['corr']   # calib.py silhouette correction
Rout = np.maximum(rh, rs + P['tmin'])
# hair coverage
ph_ = C + D * np.maximum(rs + 0.003, np.minimum(Rout, rhard) - 0.003)[..., None]   # inside every silhouette
num = np.zeros((NT, NF)); den = np.zeros((NT, NF)) + 1e-6; VOTE = {}
for v in VALL:
    cd = camdir_b(CAMS[v]); w = np.clip((D @ cd) + P['hcw'], 0, None) ** 2
    if v == 'head_back': w *= P['hcback']
    VOTE[v] = mlook(v, 'hair', ph_).astype(float); num += w * VOTE[v]; den += w
hcov = num / den
# hair3: PROFILE GATE: where a profile drawing sees the scalp nearly face-on (temple, sideburn, behind the ear, nape side) it decides:
# hair only where that profile drawing shows hair (the front/q34 drawings see those cells edge-on and over-vote hair there)
WPG = np.zeros((NT, NF)); PVG = np.ones((NT, NF))
for v in ('head_profile_l', 'head_profile_r'):
    fp = sstep(P['pg0'], P['pg1'], D @ camdir_b(CAMS[v])); pick = fp > WPG; PVG = np.where(pick, blur(VOTE[v], 1), PVG); WPG = np.maximum(WPG, fp)
if P['pvk'] > 0: hcov = hcov * (1 - P['pvk'] * WPG) + P['pvk'] * WPG * np.minimum(hcov, PVG)
# hair3: NAPE cut: below znape (head-local z) the back drawing's vote is ANDed with the profile one (long tails over the neck)
if P['nape'] > 0:
    zc = (C + D * rs[..., None])[..., 2]; wn = sstep(P['znape'] + 0.01, P['znape'] - 0.01, zc) * (D[..., 1] > 0)
    hcov = hcov * (1 - P['nape'] * wn) + P['nape'] * wn * np.minimum(hcov, np.minimum(VOTE['head_back'], np.maximum(VOTE['head_profile_l'], VOTE['head_profile_r'])))
P3 = C + D * rs[..., None]
hcov[(P3[..., 2] < P['browz']) & (P3[..., 1] < -0.04) & (np.abs(P3[..., 0]) < P['browx'])] = 0           # never below the brows on the face
hcov[P3[..., 2] < 1.30] = 0
hcov = blur(hcov, 1)
HAIR = hcov > P['thr']
# hair3: SKIN VETO: a hair point that projects onto the DRAWN SKIN (inside the drawing's head silhouette, outside its hair matte dilated by vetopx)
# in a view that sees it (facing > vf) is not hair. VETOH = at the hull radius (locks), VETOS = at the scalp (mass, cap).
def _dil(m, r):
    o = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1): o |= np.roll(np.roll(m, dy, 0), dx, 1)
    return o
def _veto(R):
    out = np.zeros((NT, NF), bool)
    if not P['vetov']: return out
    for v in P['vetov'].split(','):
        skin = ~_dil(~MK[v + '_sil'], 3) & ~_dil(MK[v + '_hair'], P['vetopx'])
        skin[:P['vetoy0']] = False   # rows above vetoy0 (crown) never vetoed
        q = proj(CAMS[v], C + D * R[..., None]); x = np.clip(q[..., 0].round().astype(int), 0, 1023); y = np.clip(q[..., 1].round().astype(int), 0, 1023)
        out |= skin[y, x] & ((D @ camdir_b(CAMS[v])) > P['vf'])
    return out
VETOH = _veto(Rout); VETOS = _veto(rs + 0.002)
# hair3b: PROTECT the temple band the front/q34 drawings show: cells with |dir x| > protx that a protv view sees (facing > protf) and votes hair are never vetoed
if P['protv']:
    PROT = np.zeros((NT, NF), bool)
    for v in P['protv'].split(','): PROT |= (VOTE[v] > 0.5) & ((D @ camdir_b(CAMS[v])) > P['protf'])
    PROT &= np.abs(D[..., 0]) > P['protx']; VETOH &= ~PROT; VETOS &= ~PROT; print('PROT cells', int(PROT.sum()))
print('VETO cells hull', int((VETOH & HAIR).sum()), 'scalp', int((VETOS & HAIR).sum()))
if P['vetomass']: HAIR = HAIR & ~VETOS
EARD = np.array([[kde.find(Vector(C + D[i, j] * rs[i, j]))[2] for j in range(NF)] for i in range(NT)])
np.savez_compressed(HD + f'/out/{TAG}_fields.npz', rs=rs, rh=rh, hcov=hcov, WPG=WPG, HAIRF=HAIR, EARD=EARD, VETOH=VETOH, VETOS=VETOS, D=D, Rout=Rout, rhard=rhard)

# ---------------------------------------------------------------- flow
W_ = np.array([0, P['wy'], P['wz']]); W_ /= np.linalg.norm(W_)
def flow(d, tw):
    g = (d @ W_) * d - W_; n = np.linalg.norm(g)
    g = g / n if n > 1e-6 else np.cross(d, [1, 0, 0])
    dn = np.array([0, 0, -1.0]) - d * (-d[2]); dn /= max(np.linalg.norm(dn), 1e-6)
    low = sstep(0.55, 0.0, d[2]) * P['grav']; g = g + dn * low; g /= np.linalg.norm(g)
    b = np.cross(d, g); return g * np.cos(tw) + b * np.sin(tw)

# ---------------------------------------------------------------- mesh builder
VV, NN, UVs, FL, FF = [], [], [], [], []; nv = [0]
def addv(p, n, uv, fl): VV.append(p); NN.append(n); UVs.append(uv); FL.append(fl); nv[0] += 1; return nv[0] - 1
UW = 0.05
MS = P['mstep']   # mass / cap mesh resolution = every MS-th field cell
def mdep(dz): return P['mdepth'] + P['mdtop'] * sstep(0.3, 0.9, dz) + P['spdn'] * sstep(P['spz0'], P['spz1'], dz)   # hair3: spdn lowers the crown envelope under the spikes
# ---------------------------------------------------------------- inner mass
er = HAIR.copy()
for _ in range(P['erode']):
    e2 = er.copy(); e2[1:] &= er[:-1]; e2[:-1] &= er[1:]; e2 &= np.roll(er, 1, 1) & np.roll(er, -1, 1); er = e2
idx = -np.ones((NT, NF), int)
for i in range(0, NT, MS):
    for j in range(0, NF, MS):
        if er[i, j] and not near_ear(C + D[i, j] * rs[i, j], P['earcap']):
            d = D[i, j]; r = max(Rout[i, j] - mdep(d[2]), rs[i, j] + 0.0015) if P['mdepth'] > 0 else rs[i, j] + max(P['massf'] * (Rout[i, j] - rs[i, j]), 0.0015)
            idx[i, j] = addv(C + d * r, d, ((1000.0 if P['newuv'] else 0.0) + j * 0.002 / UW, i * 0.002), flow(d, 0.0))
for i in range(0, NT - MS, MS):
    for j in range(0, NF, MS):
        j1 = (j + MS) % NF; q = [idx[i, j], idx[i, j1], idx[i + MS, j1], idx[i + MS, j]]
        if min(q) >= 0: FF.append(q)
nmass = nv[0]
# ---------------------------------------------------------------- scalp cap with alpha hairline (alpha from hcov through the v-ramp of the texture: v in [.5,1) = alpha 0..1)
ncap0 = nv[0]
if P['cap']:
    ce = HAIR.copy()
    for _ in range(P['capdil']):   # hair2: grow the cap past the hairline (root shadow between fringe points, covers light painted skin)
        e2 = ce.copy(); e2[1:] |= ce[:-1]; e2[:-1] |= ce[1:]; e2 |= np.roll(ce, 1, 1) | np.roll(ce, -1, 1); ce = e2
    for _ in range(P['caperode']):
        e2 = ce.copy(); e2[1:] &= ce[:-1]; e2[:-1] &= ce[1:]; e2 &= np.roll(ce, 1, 1) & np.roll(ce, -1, 1); ce = e2
    ca_ = np.clip((blur(ce.astype(float), P['capblur']) - P['cap_lo']) / (P['cap_hi'] - P['cap_lo']), 0, 1)   # soft alpha edge inside the hairline: fringe points stay locks over skin
    cidx = -np.ones((NT, NF), int); near = blur((ca_ > 0).astype(float), 1) > 0
    for i in range(0, NT, MS):
        for j in range(0, NF, MS):
            if near[i, j] and not near_ear(C + D[i, j] * rs[i, j], P['earcap']):
                d = D[i, j]; cidx[i, j] = addv(C + d * (rs[i, j] + P['capoff']), d, ((2000.0 + j * 0.002 / UW, ca_[i, j]) if P['newuv'] else (j * 0.002 / UW, 0.5 + 0.49 * ca_[i, j])), flow(d, 0.0))
    for i in range(0, NT - MS, MS):
        for j in range(0, NF, MS):
            j1 = (j + MS) % NF; q = [cidx[i, j], cidx[i, j1], cidx[i + MS, j1], cidx[i + MS, j]]
            if min(q) >= 0 and max(ca_[i, j], ca_[i, j1], ca_[i + MS, j1], ca_[i + MS, j]) > 0: FF.append(q)

# ---------------------------------------------------------------- locks
# shingled rings around the crown whorl W: ring k at angular distance a_k from W, locks evenly spaced in azimuth (staggered), each spanning
# lenf ring steps so it covers the root of the next ring's locks; locks rise from the scalp to the hull and end in a point.
e1 = np.cross(W_, [1.0, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(W_, e1)
roots = []; Rm = float(np.median(Rout[HAIR]))
for q in range(P['tuft']):   # crown tuft at the whorl
    psi = (q + rng.uniform(-0.2, 0.2)) / max(P['tuft'], 1) * 2 * np.pi; aa = rng.uniform(0.02, 0.06)
    roots.append((np.cos(aa) * W_ + np.sin(aa) * (np.cos(psi) * e1 + np.sin(psi) * e2), P['lenf'] * P['ra'] * Rm * rng.uniform(0.7, 0.9), P['wl'] * 1.1))
for k, ak in enumerate(np.arange(P['a0'], np.pi * 0.95, P['ra'])):
    n = max(3, int(round(2 * np.pi * Rm * np.sin(ak) / P['wl'])))
    for q in range(n):
        psi = (q + 0.5 * (k % 2) + rng.uniform(-0.15, 0.15) * P['pjit'] / 0.15) / n * 2 * np.pi; aa = ak + rng.uniform(-0.2, 0.2) * P['ajit'] / 0.2 * P['ra']
        d0 = np.cos(aa) * W_ + np.sin(aa) * (np.cos(psi) * e1 + np.sin(psi) * e2)
        if look(hcov, d0)[0] < 0.6: continue
        L = P['lenf'] * P['ra'] * Rm * rng.uniform(P['ljit0'], P['ljit1']); wq = 2 * np.pi * Rm * np.sin(ak) / n * P['wover']
        L *= 1 - (1 - P['lenb']) * sstep(0.0, 0.3, d0[1]) * sstep(P['lbz'], P['lbz'] - 0.4, d0[2])   # hair3: shorter locks on the back (shingle rows)
        roots.append((d0, L, min(wq, P['wmax'])))
# hair2: GUIDED FRINGE spikes: tips at the drawn fringe tips of head_front (fringe_tips.py), base width = notch-to-notch, path traced backwards along the flow
GTIPS = []
if P['guided']:
    FT = json.load(open(HD + '/out/fringe_tips.json')); cf = CAMS['head_front']; S_ = cf['S']; notches = np.array([n[0] for n in FT['notches']], float)
    for (xt, yt) in FT['tips']:
        g = cf['t'] + cf['r'] * (xt - 512) * S_ / 1024 + cf['u'] * (512 - (yt + P['gdy'])) * S_ / 1024
        o = g2b(g + cf['d'] * 0.5); dr = g2b(-cf['d'])
        hit = bvh.ray_cast(Vector(o), Vector(dr), 2.0)
        if hit[0] is None: continue
        pt = np.array(hit[0]) + np.array(hit[1]) * 0.002; dt = (pt - C) / np.linalg.norm(pt - C)
        nl_ = notches[notches < xt]; nr_ = notches[notches > xt]
        wpx = ((nr_.min() if len(nr_) else xt + 25) - (nl_.max() if len(nl_) else xt - 25)); wq = min(P['gwf'] * wpx * S_ / 1024, P['gwmax'])
        path = [dt]; ds = 0.0025; tw = np.radians(rng.normal(0, P['twist'] * 0.5))
        for _ in range(int(P['glen'] / ds)):
            d = path[-1]; r = look(Rout, d)[0]; dn = d - flow(d, tw) * ds / r + g2b(cf['r']) * P['gtilt'] * ds / r; path.append(dn / np.linalg.norm(dn))   # gtilt: root drifts image-right (drawn locks lean)
        GTIPS.append((path[-1], P['glen'], wq, np.array(path[::-1])))
    if P['gtemple'] and os.path.exists(HD + '/out/temple_tips.json'):   # temple tongues (sideburn points in front of the ear) from the profile drawings
        for v, (xt, yt) in json.load(open(HD + '/out/temple_tips.json')).items():
            cv_ = CAMS[v]; S2 = cv_['S']
            g = cv_['t'] + cv_['r'] * (xt - 512) * S2 / 1024 + cv_['u'] * (512 - (yt + P['gtdy'])) * S2 / 1024
            sgn = -1 if v.endswith('_l') else 1; ok_ = False
            for step_ in range(40):   # the face build's mesh ear sits where the drawn tongue tip is: slide the tip toward the nose until clear of the ear
                g = cv_['t'] + cv_['r'] * (xt + sgn * 2 * step_ - 512) * S2 / 1024 + cv_['u'] * (512 - (yt + P['gtdy'])) * S2 / 1024
                hit = bvh.ray_cast(Vector(g2b(g + cv_['d'] * 0.5)), Vector(g2b(-cv_['d'])), 2.0)
                if hit[0] is not None and not near_ear(np.array(hit[0]), P['earclr']): ok_ = True; break
            print('TEMPLE', v, 'slid px', 2 * step_, ok_)
            if not ok_: continue
            pt = np.array(hit[0]) + np.array(hit[1]) * 0.002; dt = (pt - C) / np.linalg.norm(pt - C)
            for k_, sh_ in enumerate((0.0, -0.006, 0.006)):   # 3 overlapping spikes: the tongue + two shorter neighbours
                d_ = dt + np.array([0, sh_, abs(sh_) * 1.2]) / 0.1; d_ /= np.linalg.norm(d_)
                path = [d_]; ds = 0.0025; L_ = P['gtlen'] * (1.0 if k_ == 0 else 0.8)
                for _ in range(int(L_ / ds)):
                    d = path[-1]; r = look(Rout, d)[0]; dn = d - flow(d, 0.0) * ds / r; path.append(dn / np.linalg.norm(dn))
                GTIPS.append((path[-1], L_, P['gtw'] * (1.0 if k_ == 0 else 0.8), np.array(path[::-1])))
    roots = GTIPS + roots
    print('GUIDED', len(GTIPS))
nl = 0; lens = []
for li, R_ in enumerate(roots):
    d0, L, wq = R_[:3]; gp = R_[3] if len(R_) > 3 else None
    tw = np.radians(rng.normal(0, P['twist']))
    path = [d0]; ds = 0.0025; edge = False; s = 0.0; earstop = False
    if gp is not None:
        path = list(gp); edge = True; s = L
        if P['vetog'] and P['vetov']:   # guided spikes: cut the tip end where it would hang over drawn skin
            vv_ = [look(VETOH.astype(float), d_)[0] > 0.5 for d_ in path]; kk = next((i for i, x in enumerate(vv_) if x and i > len(path) // 3), len(path)); path = path[:kk]; s = L * kk / len(gp)
    P3d = C + d0 * look(rs, d0)[0]; xtra = P['gtrim'] if (P['guided'] and P3d[1] < -0.03 and abs(P3d[0]) < P['gx'] and P3d[2] < P['gz']) else 0.0
    while s < L:
        d = path[-1]; r = look(Rout, d)[0]; g = flow(d, tw); dn = d + g * ds / r; dn /= np.linalg.norm(dn)
        Pz = C + dn * look(rs, dn)[0]; xtra = P['gtrim'] if (P['guided'] and Pz[1] < -0.03 and abs(Pz[0]) < P['gx'] and Pz[2] < P['gz']) else 0.0
        if look(hcov, dn)[0] < P['thrtrim'] + xtra + P['thrside'] * look(WPG, dn)[0] + rng.uniform(-0.03, 0.03): edge = True; break
        if near_ear(C + dn * look(Rout, dn)[0], P['earclr']): edge = True; earstop = True; break
        if P['vetov'] and look(VETOH.astype(float), dn)[0] > 0.5: edge = True; break
        path.append(dn); s += ds
    if edge and not earstop and gp is None:   # thin tips cover little of a pixel: let the point run a little past the drawn edge
        for _ in range(int(P['overshoot'] * (1 - (1 - P['ovside']) * look(WPG, path[-1])[0]) / ds)):
            d = path[-1]; r = look(Rout, d)[0]; dn = d + flow(d, tw) * ds / r; dn /= np.linalg.norm(dn)
            if P['vetov'] and look(VETOH.astype(float), dn)[0] > 0.5: break
            path.append(dn); s += ds
    if s < P['smin']: continue
    path = np.array(path); n = len(path); nr = min(P['nring'], n); ii = np.linspace(0, n - 1, nr).round().astype(int); pd = path[ii]
    t = np.linspace(0, 1, nr); rsp = look(rs, pd); rop = look(Rout, pd) - P['spdn'] * sstep(P['spz0'], P['spz1'], pd[:, 2])
    e = P['eroot'] + (1 - P['eroot']) * np.clip(t / P['erise'], 0, 1) ** P['epow'] + P['lift'] / max(P['mdepth'], 1e-3) * sstep(0.7, 1.0, t)
    md = mdep(pd[:, 2])
    wsp = sstep(P['spz0'], P['spz1'], pd[-1][2]) if P['spk'] > 0 else 0.0   # hair3: crown SPIKES: tips of upper locks stand out of the hull
    if edge: e = e * (1 - (1 - P['etip']) * sstep(0.5, 1.0, t) * (1 - wsp))
    w0 = wq * rng.uniform(1 - P['wj'], 1 + P['wj']) * (P['edgew'] if (edge and not earstop) else 1.0)
    w = w0 * (P['pinch'] + (1 - P['pinch']) * sstep(0, 0.15, t)) * (np.minimum(1, (1 - t) / (1 - P['tb'])) ** P['tpow'] if P['tb'] > 0 else (1 - t) ** P['tpow'])
    h = P['hrat'] * w + 0.0008
    if P['mdepth'] > 0: rb = np.maximum(rop - md + P['rb0'], rsp + 0.001); Rr = rb + (rop - rb) * e - P['inset']
    else: Rr = rsp + (rop - rsp) * e - P['inset']
    Rr = np.maximum(Rr, rsp + 0.0015)
    if P['spk'] > 0 and gp is None: Rr = Rr + P['spk'] * wsp * sstep(P['spt0'], 1.0, t)
    if gp is not None: Rr = np.maximum(rb + (rop + P['glift'] - rb) * sstep(0.0, P['grise'], t) - P['glift'] * sstep(0.6, 1.0, t), rsp + 0.0015)   # guided fringe spikes: root sunk under the mass, top layer after grise   # guided fringe spikes: top layer
    # tangents along the path
    cen = C + pd * Rr[:, None]; tg = np.gradient(cen, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
    u0 = rng.uniform(0, 50); arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cen, axis=0), axis=1))])
    rings = []; SS = np.array([-1, -0.6, 0, 0.6, 1.0]); np_ = P['nproxy']
    def nb(x): x = np.asarray(x, float); return x / np.linalg.norm(x)
    for k in range(nr - 1):
        dk = pd[k]; b = np.cross(dk, tg[k]); b /= np.linalg.norm(b) + 1e-9; ring = []
        for sv in SS:   # elliptical top: height h*sqrt(1-s^2) above the edge radius
            hh = h[k] * (max(1 - abs(sv) ** P['roof'], 0) if P['newuv'] else np.sqrt(max(1 - sv * sv, 0))); r = max(Rr[k] - h[k] + hh, rsp[k] + 0.001)
            loc = nb(dk * (1 - sv * sv) ** 0.5 * w[k] / 2 / max(h[k], 1e-5) * 0 + dk * 1.0 + b * sv * (w[k] / 2) / max(h[k], 1e-5) * 0.35)
            ring.append(addv(C + dk * r + b * sv * w[k] / 2, nb(np_ * dk + (1 - np_) * loc), ((3000.0 + 2 * nl + (sv + 1) / 2, t[k]) if P['newuv'] else (u0 + (sv + 1) * w[k] / 2 / UW, arc[k])), tg[k]))
        rin = max(Rr[k] - 1.5 * h[k], rsp[k] + 0.0005)
        ring.append(addv(C + dk * rin, dk, ((3000.0 + 2 * nl + 0.5, t[k]) if P['newuv'] else (u0 + w[k] / 2 / UW, arc[k])), tg[k]))
        rings.append(ring)
    nq = len(rings[0])
    tip = addv(C + pd[-1] * Rr[-1], pd[-1], ((3000.0 + 2 * nl + 0.5, 1.0) if P['newuv'] else (u0 + w0 / 2 / UW, arc[-1])), tg[-1])
    FF.append(list(reversed(rings[0])))
    for k in range(len(rings) - 1):
        A_, B_ = rings[k], rings[k + 1]
        for q in range(nq): FF.append([A_[q], A_[(q + 1) % nq], B_[(q + 1) % nq], B_[q]])
    for q in range(nq): FF.append([rings[-1][q], rings[-1][(q + 1) % nq], tip])
    nl += 1; lens.append(s)

# ---------------------------------------------------------------- hair3: SILHOUETTE SPIKES (sil_tips.py): one blade per drawn outline spike of the views in sspk,
# tip at the drawn tip pixel in the plane through C facing that camera (pushed spoff toward it), root at the notch-midpoint pixel pulled under the envelope (sdep),
# blade plane = the view plane (full width seen in its own view, edge-on from 90 deg), width = notch-to-notch x swf.
nspk = 0
if P['sspk']:
    ST = json.load(open(HD + '/out/sil_tips.json')); Cg = b2g(C); ZTOP = float((C + D * Rout[..., None])[..., 2][HAIR].max())
    for v in P['sspk'].split(','):
        cv_ = CAMS[v]; S_ = cv_['S']; bn = camdir_b(cv_)
        def pix3(px, dd):
            g = cv_['t'] + cv_['r'] * (px[0] - 512) * S_ / 1024 + cv_['u'] * (512 - px[1]) * S_ / 1024
            g = g + cv_['d'] * ((Cg - g) @ cv_['d'] + dd); return g2b(g)
        for qi, rc in enumerate(ST[v]):
            dd = P['spoff'] + P['sjit'] * rng.uniform(-1, 1)
            ptip = pix3(rc['tip'], dd); bm_ = (np.array(rc['nl']) + np.array(rc['nr'])) / 2; pr_ = pix3(bm_, dd)
            dt_ = (ptip - C) / np.linalg.norm(ptip - C); rt = np.linalg.norm(ptip - C)
            if rt < look(Rout, dt_)[0] + P['sminh']: continue
            if P['szm'] > 0 and ptip[2] > ZTOP - P['szm']: continue   # tips in the top cap would poke above the other views' outlines (crown-height conflict)
            dr_ = (pr_ - C) / np.linalg.norm(pr_ - C); pr_ = C + dr_ * max(look(Rout, dr_)[0] - P['sdep'], look(rs, dr_)[0] + 0.002)
            w0 = min(np.linalg.norm(np.array(rc['nl']) - np.array(rc['nr'])) * S_ / 1024 * P['swf'], P['smaxw'])
            K = 10; ss_ = np.linspace(0, 1, K); cen = pr_[None] + (ptip - pr_)[None] * ss_[:, None]
            if P['smode'] >= 1:   # swept: trace back from the tip along -flow on the sphere, hug the envelope, rise to the drawn tip at the end
                pth = [dt_]; dsx = P['slen'] / (K - 1); gax = (pr_ - ptip) / np.linalg.norm(pr_ - ptip)   # smode 2: back along the drawn spike axis
                for _ in range(K - 1):
                    d = pth[-1]; r = look(Rout, d)[0]
                    if P['smode'] == 2: gg = gax - (gax @ d) * d; gg /= np.linalg.norm(gg) + 1e-9; dn = d + gg * dsx / r
                    else: dn = d - flow(d, 0.0) * dsx / r
                    pth.append(dn / np.linalg.norm(dn))
                pth = np.array(pth[::-1]); env = look(Rout, pth) - P['sdep']; rr = env + (rt - env[-1] + P['sdep'] * 0 - 0) * 0
                lift = ss_ ** P['spw']; rr = (env) * (1 - lift) + rt * lift
                cen = C + pth * rr[:, None]; cen[-1] = ptip
            for k in range(K):   # keep the blade outside the scalp
                dk = (cen[k] - C) / np.linalg.norm(cen[k] - C); cen[k] = C + dk * max(np.linalg.norm(cen[k] - C), look(rs, dk)[0] + 0.002)
            tg = np.gradient(cen, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
            w = w0 * (1 - ss_) ** P['stp']; h = (P['hrat'] if P['smode'] == 0 else P['shr']) * w + 0.0008; rings = []
            for k in range(K - 1):
                rad = (cen[k] - C) / np.linalg.norm(cen[k] - C); b = np.cross(tg[k], bn if P['smode'] == 0 else rad); b /= np.linalg.norm(b) + 1e-9
                nr_ = np.cross(b, tg[k]); nr_ /= np.linalg.norm(nr_) + 1e-9
                if nr_ @ rad < 0: nr_ = -nr_
                ring = []
                for sv in (-1, -0.6, 0, 0.6, 1.0):
                    p_ = cen[k] + b * sv * w[k] / 2 + nr_ * h[k] * max(1 - abs(sv) ** P['roof'], 0)
                    nn_ = P['nproxy'] * rad + (1 - P['nproxy']) * nr_; ring.append(addv(p_, nn_ / np.linalg.norm(nn_), (3000.0 + 2 * nl + (sv + 1) / 2, ss_[k]), tg[k]))
                ring.append(addv(cen[k] - nr_ * h[k] * 0.5, rad, (3000.0 + 2 * nl + 0.5, ss_[k]), tg[k])); rings.append(ring)
            tip = addv(cen[-1], (cen[-1] - C) / np.linalg.norm(cen[-1] - C), (3000.0 + 2 * nl + 0.5, 1.0), tg[-1]); nq = len(rings[0])
            FF.append(list(reversed(rings[0])))
            for k in range(len(rings) - 1):
                A_, B_ = rings[k], rings[k + 1]
                for q in range(nq): FF.append([A_[q], A_[(q + 1) % nq], B_[(q + 1) % nq], B_[q]])
            for q in range(nq): FF.append([rings[-1][q], rings[-1][(q + 1) % nq], tip])
            nl += 1; nspk += 1
print('SPIKES', nspk)
# ---------------------------------------------------------------- assemble
V = np.array(VV); N = np.array(NN); UV = np.array(UVs); FLw = np.array(FL)
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new('JadeHair'); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in FF]); me.update()
lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv)
u1 = me.uv_layers.new(name='UVMap'); u1.data.foreach_set('uv', UV[lv].reshape(-1).astype(np.float64))
ca = me.color_attributes.new('Flow', 'FLOAT_COLOR', 'POINT')
ca.data.foreach_set('color', np.concatenate([FLw * 0.5 + 0.5, np.ones((len(V), 1))], 1).reshape(-1).astype(np.float64))
me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
for p in me.polygons: p.use_smooth = True
me.normals_split_custom_set_from_vertices([tuple(n) for n in N])
o = bpy.data.objects.new('JadeHair', me); bpy.context.scene.collection.objects.link(o)
vg = o.vertex_groups.new(name='Head'); vg.add(list(range(len(V))), 1.0, 'REPLACE')
o.modifiers.new('Armature', 'ARMATURE')
m = bpy.data.materials.new('JadeHairAlpha'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value = (0.03, 0.028, 0.028, 1); bs.inputs['Roughness'].default_value = 0.6
vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Flow'
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0; mx.inputs[6].default_value = (0.03, 0.028, 0.028, 1)
nt.links.new(vc.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], bs.inputs['Base Color']); nt.links.new(vc.outputs['Alpha'], bs.inputs['Alpha'])
if P['cap'] and not P['newuv']:
    N2 = 256; img = bpy.data.images.new('JadeHairAlphaRamp', 4, N2, alpha=True); vv = (np.arange(N2) + 0.5) / N2
    al = np.where(vv < 0.47, 1.0, np.clip((vv - 0.5) / 0.49, 0, 1)); px = np.ones((N2, 4, 4)); px[..., 3] = al[:, None]
    img.pixels.foreach_set(px.reshape(-1).astype(np.float32)); img.update(); img.filepath_raw = HD + f'/out/{TAG}_ramp.png'; img.file_format = 'PNG'; img.save(); img.pack()
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.links.new(tx.outputs['Color'], mx.inputs[6]); nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha'])
me.materials.append(m)
me.calc_loop_triangles()
bpy.ops.wm.save_as_mainfile(filepath=f'{HD}/out/{TAG}_hair.blend')
print('GEN', TAG, 'verts', len(V), 'tris', len(me.loop_triangles), 'locks', nl, 'mass verts', nmass, 'mean len %.3f' % np.mean(lens), 'hair cells', int(HAIR.sum()))
