# r5 (hair round 5, 12-05): gen4 + 'bk' switch (back/top-back balance volume, front/back silhouettes clamped). r4 (hair round 4, 12-05): copy of hair2/gen.py + switches (all default OFF = hair2): napev (nape veto), crown (profile crown lift), sb (sideburn). blender -b build/M4.blend -P r4/gen4.py (hair2: newuv=1 -> flagged UVs for the hair2 shader) -- TAG [k=v ...] : build Max's hair -> out/TAG_hair.blend (object JadeHair, material JadeHairAlpha)
# Method: star-shaped fields over a direction grid around a head centre C:
#   rs = scalp radius (ray cast of Body), rh = visual hull of the drawings' silhouettes (all views), hcov = "the drawing shows hair here"
#   (hair matte at the hull point, views weighted by facing). Locks = tapered diamond blades rooted on the scalp, walking away from a crown
#   whorl, rising to the hull, trimmed where the drawing stops showing hair (fringe points, side points above the ears, nape points).
#   Under them an opaque inner mass. One mesh, one material, Flow colours, custom normals from the smooth radial proxy, Head-bone skinned.
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]
P = dict(cx=0.0, cy=-0.015, cz=1.50, nt=120, nf=240, thr=0.5, tmin=0.005, nlock=420, spacing=0.0075, lmin=0.035, lmax=0.075, w0=0.016, wj=0.35,
         wy=0.45, wz=1.0, grav=0.5, twist=18.0, lift=0.0, etip=0.30, hrat=0.30, massf=0.55, erode=3, seed=3, browz=1.522, hullviews='head_front,head_q34_l,head_q34_r,head_profile_l,head_profile_r,head_q34_low,head_q34_high,head_back', sig=0.3, wprof=1.5, soft=2, topoff=0.0, tau=0.008, hcw=0.1, sig3=0.2, cap3=0.025,
         nproxy=0.55, nring=16, a0=0.12, ra=0.24, wl=0.022, lenf=1.8, wover=1.25, wmax=0.03, smin=0.014, eroot=0.25, mdepth=0.0, mstep=2, edgew=1.0, cap=1, cap_lo=0.2, cap_hi=0.8, caperode=4, capoff=0.0008, browx=0.068, earclr=0.012, hblur=1, corr='none', mdtop=0.0, tuft=0, thrtrim=0.3, overshoot=0.004, epow=1.0, erise=0.85, tpow=0.8, tb=0.0, rgrow=0.0, frontlen=1.0, inset=0.0015, pinch=0.75, roof=2.0, newuv=1, rb0=-0.002, hcback=0.7, capdil=0, capblur=2, guided=0, gdy=0.0, gwf=1.1, gwmax=0.03, glen=0.045, gtrim=0.25, gx=0.075, gz=1.60, glift=0.002, grise=0.35, earcap=0.004, gtemple=0, gtdy=6.0, gtlen=0.04, gtw=0.014,
         napev=0, napedil=6, napez=1.50, napevw=0.25, napeviews='head_profile_l,head_profile_r,head_back', napeos=1, napeearz=0.0,
         tv=0, tvdil=3, tvz0=1.46, tvz1=1.60, tvy=-0.022, tvx=0.035, tvw=0.25, tvguided=0,
         sb=0, sbn=3, sbdy=0.012, sbz0=1.535, sbz1=1.465, sbw=0.016, sbskin=0.004, sbrise=0.35, sbfw=0.25, sbsp=0.007, sbx=0.075,
         bk=0.0, bkmax=0.03, bky0=0.0, bky1=0.35, bkz0=-0.3, bkz1=0.1, bkedge=0.35, bkblur=3, bktol=0.0, bkback=1.0, bksurf=0, bkpow=1.0, bkmode=0, bktab='', bkguard='', bkgdil=2, bkguardf='', bkc=140.0, bkw=30.0, bkmm=0.010, bkdir=0.0, crown=0.0, crownkey=0.0, crz0=0.25, crz1=0.6, crmax=0.035, crblur=3, crfmax=1.3, crsig=0.45, credge=0.3)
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
kde = KDTree(len(EARV)); print('EARV', len(EARV), 'zmin %.3f zmax %.3f' % (EARV[:, 2].min(), EARV[:, 2].max()))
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
num = np.zeros((NT, NF)); den = np.zeros((NT, NF)) + 1e-6
for v in VALL:
    cd = camdir_b(CAMS[v]); w = np.clip((D @ cd) + P['hcw'], 0, None) ** 2
    if v == 'head_back': w *= P['hcback']
    num += w * mlook(v, 'hair', ph_); den += w
hcov = num / den
P3 = C + D * rs[..., None]
hcov[(P3[..., 2] < P['browz']) & (P3[..., 1] < -0.04) & (np.abs(P3[..., 0]) < P['browx'])] = 0           # never below the brows on the face
hcov[P3[..., 2] < 1.30] = 0
hcov = blur(hcov, 1)
HAIR = hcov > P['thr']
# r4 NAPE VETO: below z napez, a cell is not hair where a profile/back view faces it (facing > napevw), the drawing shows the head there (sil) but no hair (hair matte dilated napedil px)
VETO = np.zeros((NT, NF), bool)
if P['napev']:
    HDIL = np.load(HD + '/out/r4_hdil.npz')
    for v in P['napeviews'].split(','):
        hm = HDIL[f"{v}_hairD{P['napedil']}"]; sm = MK[f'{v}_sil']
        for R_ in (Rout, rs + 0.002):
            p3 = C + D * R_[..., None]; pp = proj(CAMS[v], p3); x = np.clip(np.round(pp[..., 0]).astype(int), 0, 1023); y = np.clip(np.round(pp[..., 1]).astype(int), 0, 1023)
            zc = P['napeearz'] if (P['napeearz'] > 0 and 'profile' in v) else P['napez']   # napeearz: profile views veto only below this z (the drawn ear sits ~2.4 cm behind the mesh ear: its skin would veto the hair behind the mesh ear)
            VETO |= (D @ camdir_b(CAMS[v]) > P['napevw']) & sm[y, x] & ~hm[y, x] & (p3[..., 2] < zc)
    HAIR &= ~VETO; print('NAPEVETO cells', int(VETO.sum()))
# r4 TEMPLE VETO: in the temple zone (front of the mesh ear: y < tvy, tvz0 < z < tvz1, |x| > tvx) a cell is not hair where a profile view faces it and its drawing shows skin there
TVETO = np.zeros((NT, NF), bool)
if P['tv']:
    HDIL = np.load(HD + '/out/r4_hdil.npz')
    for v in ('head_profile_l', 'head_profile_r'):
        hm = HDIL[f"{v}_hairD{P['tvdil']}"]; sm = MK[f'{v}_sil']
        for R_ in (Rout, rs + 0.002):
            p3 = C + D * R_[..., None]; pp = proj(CAMS[v], p3); x = np.clip(np.round(pp[..., 0]).astype(int), 0, 1023); y = np.clip(np.round(pp[..., 1]).astype(int), 0, 1023)
            TVETO |= (D @ camdir_b(CAMS[v]) > P['tvw']) & sm[y, x] & ~hm[y, x] & (p3[..., 2] > P['tvz0']) & (p3[..., 2] < P['tvz1']) & (p3[..., 1] < P['tvy']) & (np.abs(p3[..., 0]) > P['tvx'])
    HAIR &= ~TVETO; print('TEMPLEVETO cells', int(TVETO.sum()))
    VETO |= TVETO
VETOF = VETO.astype(float)
np.savez_compressed(HD + f'/out/{TAG}_fields.npz', rs=rs, rh=rh, hcov=hcov, D=D, Rout=Rout, rhard=rhard)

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
def mdep(dz): return P['mdepth'] + P['mdtop'] * sstep(0.3, 0.9, dz)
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
        psi = (q + 0.5 * (k % 2) + rng.uniform(-0.15, 0.15)) / n * 2 * np.pi; aa = ak + rng.uniform(-0.2, 0.2) * P['ra']
        d0 = np.cos(aa) * W_ + np.sin(aa) * (np.cos(psi) * e1 + np.sin(psi) * e2)
        if look(hcov, d0)[0] < 0.6: continue
        if (P['napev'] or P['tv']) and look(VETOF, d0)[0] > 0.3: continue
        L = P['lenf'] * P['ra'] * Rm * rng.uniform(0.85, 1.2); wq = 2 * np.pi * Rm * np.sin(ak) / n * P['wover']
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
            d = path[-1]; r = look(Rout, d)[0]; dn = d - flow(d, tw) * ds / r; path.append(dn / np.linalg.norm(dn))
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
SBL = []
if P['sb']:   # r4 SIDEBURN TONGUES: pointed locks lying on the skin in front of the MESH ear (the drawn tongue tip falls on the mesh ear: the face build's ear sits ~2.4 cm forward of the drawn one)
    for sx in (-1, 1):
        ear = EARV[np.sign(EARV[:, 0]) == sx]; ear = ear[(ear[:, 2] > P['sbz1'] - 0.01) & (ear[:, 2] < P['sbz0'])]; yf = ear[:, 1].min() if len(ear) else -0.01
        for k_ in range(P['sbn']):
            off = (k_ - (P['sbn'] - 1) / 2) * P['sbsp']; main = abs(off) < 1e-6
            for slide in range(30):
                yt = yf - P['sbdy'] - 0.002 * slide + off * 0.3; yr = yf - P['sbdy'] - 0.002 * slide + off
                z1 = P['sbz1'] + (0 if main else 0.012 + abs(off))
                pr = np.array([sx * P['sbx'], yr, P['sbz0']]); pt = np.array([sx * P['sbx'], yt, z1])
                dr_ = (pr - C) / np.linalg.norm(pr - C); dt_ = (pt - C) / np.linalg.norm(pt - C)
                nst = 16; path = [(dr_ * (1 - a_) + dt_ * a_) / np.linalg.norm(dr_ * (1 - a_) + dt_ * a_) for a_ in np.linspace(0, 1, nst)]
                if not any(near_ear(C + d_ * (look(rs, d_)[0] + P['sbskin']), P['earclr']) for d_ in path): break
            L_ = float(np.linalg.norm(pt - pr)); SBL.append((dt_, L_, P['sbw'] * (1.0 if main else 0.75), np.array(path), 'sb'))
            print('SB', sx, k_, 'slide', slide, 'yf %.3f' % yf, 'len %.3f' % L_)
    roots = SBL + roots
nl = 0; lens = []
for li, R_ in enumerate(roots):
    d0, L, wq = R_[:3]; gp = R_[3] if len(R_) > 3 else None
    tw = np.radians(rng.normal(0, P['twist']))
    path = [d0]; ds = 0.0025; edge = False; s = 0.0; earstop = False
    if gp is not None: path = list(gp); edge = True; s = L
    P3d = C + d0 * look(rs, d0)[0]; xtra = P['gtrim'] if (P['guided'] and P3d[1] < -0.03 and abs(P3d[0]) < P['gx'] and P3d[2] < P['gz']) else 0.0
    while s < L:
        d = path[-1]; r = look(Rout, d)[0]; g = flow(d, tw); dn = d + g * ds / r; dn /= np.linalg.norm(dn)
        Pz = C + dn * look(rs, dn)[0]; xtra = P['gtrim'] if (P['guided'] and Pz[1] < -0.03 and abs(Pz[0]) < P['gx'] and Pz[2] < P['gz']) else 0.0
        if look(hcov, dn)[0] < P['thrtrim'] + xtra + rng.uniform(-0.03, 0.03): edge = True; break
        if near_ear(C + dn * look(Rout, dn)[0], P['earclr']): edge = True; earstop = True; break
        if (P['napev'] or P['tv']) and look(VETOF, dn)[0] > 0.5: edge = True; break
        path.append(dn); s += ds
    _nz = (C + path[-1] * look(Rout, path[-1])[0])[2] < P['napez'] and P['napev'] and (C + path[-1] * 0.1)[1] > -0.02
    if edge and not earstop and gp is None and not (_nz and not P['napeos']):   # thin tips cover little of a pixel: let the point run a little past the drawn edge
        for _ in range(int(P['overshoot'] / ds)):
            d = path[-1]; r = look(Rout, d)[0]; dn = d + flow(d, tw) * ds / r; path.append(dn / np.linalg.norm(dn)); s += ds
    if s < P['smin']: continue
    path = np.array(path); n = len(path); nr = min(P['nring'], n); ii = np.linspace(0, n - 1, nr).round().astype(int); pd = path[ii]
    t = np.linspace(0, 1, nr); rsp = look(rs, pd); rop = look(Rout, pd)
    e = P['eroot'] + (1 - P['eroot']) * np.clip(t / P['erise'], 0, 1) ** P['epow'] + P['lift'] / max(P['mdepth'], 1e-3) * sstep(0.7, 1.0, t)
    md = mdep(pd[:, 2])
    if edge: e = e * (1 - (1 - P['etip']) * sstep(0.5, 1.0, t))
    w0 = wq * rng.uniform(1 - P['wj'], 1 + P['wj']) * (P['edgew'] if (edge and not earstop) else 1.0)
    w = w0 * (P['pinch'] + (1 - P['pinch']) * sstep(0, 0.15, t)) * (np.minimum(1, (1 - t) / (1 - P['tb'])) ** P['tpow'] if P['tb'] > 0 else (1 - t) ** P['tpow'])
    h = P['hrat'] * w + 0.0008
    if P['mdepth'] > 0: rb = np.maximum(rop - md + P['rb0'], rsp + 0.001); Rr = rb + (rop - rb) * e - P['inset']
    else: Rr = rsp + (rop - rsp) * e - P['inset']
    Rr = np.maximum(Rr, rsp + 0.0015)
    if len(R_) > 4 and R_[4] == 'sb':   # sideburn: root sunk under the side mass, then lies on the skin (top sbskin above it)
        Rr = rsp + P['sbskin'] + h + (np.maximum(rb, rsp + P['sbskin'] + h) - rsp - P['sbskin'] - h) * (1 - sstep(0.0, P['sbrise'], t))
    elif gp is not None: Rr = np.maximum(rb + (rop + P['glift'] - rb) * sstep(0.0, P['grise'], t) - P['glift'] * sstep(0.6, 1.0, t), rsp + 0.0015)   # guided fringe spikes: root sunk under the mass, top layer after grise   # guided fringe spikes: top layer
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

# ---------------------------------------------------------------- assemble
V = np.array(VV)
# r4 CROWN: the profile drawings' crown is ~2-3 cm taller (through the solved cameras) than front/3-4/back allow. DCR = how far the profile hull is above the built hull
# (upper directions only); every vertex moves out along its direction by amount * DCR * frac, frac = (r - scalp)/(Rout - scalp) (scalp cap stays, lock tops/tips move most).
num_ = np.zeros((NT, NF)); den_ = np.zeros((NT, NF)) + 1e-9
for v in ('head_profile_l', 'head_profile_r'):
    w_ = np.exp(-(DC[v] / P['crsig']) ** 2); num_ += w_ * RV[v]; den_ += w_
RP = num_ / den_; EO = np.max([np.exp(-(DC[v] / P['credge']) ** 2) for v in ('head_profile_l', 'head_profile_r')], axis=0)   # edge-on to a profile camera = on its silhouette
DCR = np.clip(blur(np.clip(RP - Rout, 0, None) * EO, P['crblur']), 0, P['crmax']) * sstep(P['crz0'], P['crz1'], D[..., 2])
def crown_lift(Vx, amt):
    d_ = Vx - C; r_ = np.linalg.norm(d_, axis=1); dd = d_ / r_[:, None]
    fr = np.clip((r_ - look(rs, dd)) / np.maximum(look(Rout, dd) - look(rs, dd), 1e-3), 0, P['crfmax'])
    return Vx + dd * (amt * look(DCR, dd) * fr)[:, None]
if P['crown'] > 0 or P['crownkey'] > 0: print('CROWN DCR max %.3f mean(top) %.3f' % (DCR.max(), DCR[D[..., 2] > 0.8].mean()))
if P['crown'] > 0: V = crown_lift(V, P['crown'])
if P['bk'] > 0:   # r5 BACK BALANCE: profile hull minus built hull, on the back half (D.y > 0) near the profile silhouette plane, lifted like crown_lift; then any vertex that
    # would rise above the current front/back view hair top (per image column) has its displacement turned toward +y (straight back: invisible to front/back) and shrunk until it doesn't
    EOb = np.max([np.exp(-(DC[v] / P['bkedge']) ** 2) for v in ('head_profile_l', 'head_profile_r')], axis=0)
    RB = Rout
    if P['bksurf']:   # r5: deficit against the BUILT outer surface (lock tops sit below Rout: shingle scallops, whorl pit), not the hull
        d0_ = V - C; r0_ = np.linalg.norm(d0_, axis=1); t0_, f0_ = dir2grid(d0_ / r0_[:, None]); ti = np.clip(np.round(t0_).astype(int), 0, NT - 1); fi = np.round(f0_).astype(int) % NF
        RB = np.zeros((NT, NF)); np.maximum.at(RB, (ti, fi), r0_)
        for _ in range(3): RB = np.maximum(RB, np.maximum(np.roll(RB, 1, 1), np.roll(RB, -1, 1))); RB[1:] = np.maximum(RB[1:], RB[:-1]); RB[:-1] = np.maximum(RB[:-1], RB[1:])   # 3-cell max filter (closes gaps between locks)
        RB = np.where(RB > 0, RB, Rout); RB = blur(RB, 2)
    DB = np.clip(blur(np.clip(RP - RB, 0, None) * EOb, P['bkblur']), 0, P['bkmax']) * sstep(P['bky0'], P['bky1'], D[..., 1]) * sstep(P['bkz0'], P['bkz1'], D[..., 2])
    if P['bkmode'] == 1:   # r5 BUMP: an explicit occiput bulge in the sagittal angle th (0 face, 90 up, 180 back) centred bkc, Gaussian width bkw, bkmm metres, near the profile plane
        thd = np.degrees(np.arctan2(D[..., 2], -D[..., 1])) % 360
        DB = P['bkmm'] * np.exp(-((thd - P['bkc']) / P['bkw']) ** 2) * EOb
    if P['bkmode'] == 2:   # r5 TABLE: per sagittal angle th (deg, 0 face / 90 up / 180 back; = the profile arc probe's angle) a radial change in mm: + = TRIM (thickness compressed), - = grow
        thd = np.degrees(np.arctan2(D[..., 2], -D[..., 1])) % 360
        tt = np.array([[float(x) for x in kv.split(':')] for kv in P['bktab'].split(',')])
        DB = -np.interp(thd, tt[:, 0], tt[:, 1], left=0, right=0) / 1000.0 * EOb   # negative DB = inward
    print('BK DB max %.3f mean(DB>0) %.4f cells %d' % (DB.max(), DB[DB > 1e-4].mean(), int((DB > 1e-4).sum())))
    d_ = V - C; r_ = np.linalg.norm(d_, axis=1); dd = d_ / r_[:, None]
    fr = np.clip((r_ - look(rs, dd)) / np.maximum(look(RB, dd) - look(rs, dd), 1e-3), 0, P['crfmax']) ** P['bkpow']
    amt = P['bk'] * look(DB, dd) * fr; dv_ = dd * (1 - P['bkdir']) + np.array([0, 1.0, 0]) * P['bkdir']; dv_ /= np.linalg.norm(dv_, axis=1, keepdims=True); disp = dv_ * amt[:, None]
    yb = np.array([0, 1.0, 0]); mv = amt > 1e-5
    # back push mix: bkback=1 -> violators get their whole displacement as +y
    cams_ = [CAMS['head_front'], CAMS['head_back']]
    tops = []
    for c_ in cams_:
        p0 = proj(c_, V); col = np.clip(np.round(p0[:, 0] / 2).astype(int), 0, 511); tp = np.full(512, 1e9); np.minimum.at(tp, col, p0[:, 1]); tops.append(tp)
    def viol(Vx):
        bad = np.zeros(len(Vx), bool)
        for c_, tp in zip(cams_, tops):
            p1 = proj(c_, Vx); col = np.clip(np.round(p1[:, 0] / 2).astype(int), 0, 511); bad |= p1[:, 1] < tp[col] - P['bktol']
        return bad & mv
    if P['bkguard']:   # r5: guard = the current silhouette (hair + body vertices splatted, closed) of each listed view: a moved vertex must stay inside it
        GM = []
        allv = np.concatenate([V, BV])
        for gv in P['bkguard'].split(','):
            c_ = CAMS[gv]; pp = proj(c_, allv); m = np.zeros((1024, 1024), bool)
            xi = np.clip(np.round(pp[:, 0]).astype(int), 0, 1023); yi = np.clip(np.round(pp[:, 1]).astype(int), 0, 1023); m[yi, xi] = True
            def dil(m, k):
                for _ in range(k): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
                return m
            def ero(m, k):
                for _ in range(k): m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
                return m
            m = ero(dil(m, 6), 6 - P['bkgdil']) if not P['bkguardf'] else dil(np.load(P['bkguardf'])[gv], P['bkgdil'])   # splat: close vertex gaps; bkguardf: the rasterised baseline silhouette (r5/guard5.py)
            GM.append((c_, m))
        def viol(Vx):
            bad = np.zeros(len(Vx), bool)
            for c_, m in GM:
                pp = proj(c_, Vx); xi = np.clip(np.round(pp[:, 0]).astype(int), 0, 1023); yi = np.clip(np.round(pp[:, 1]).astype(int), 0, 1023); bad |= ~m[yi, xi]
            return bad & mv
    if P['bkmode'] == 2:
        mv = amt > 1e-5   # only growth is guarded
        rnew = np.linalg.norm(V + disp - C, axis=1); floor_ = look(rs, dd) + 0.0015; low = (amt < 0) & (rnew < floor_) & (r_ > floor_)
        disp[low] = dd[low] * (floor_[low] - r_[low])[:, None]
        print('BK trim verts %d mean %.4f max %.4f' % (int((amt < -1e-5).sum()), -amt[amt < -1e-5].mean() if (amt < -1e-5).any() else 0, -amt.min()))
    b0 = viol(V + disp); nb0 = int(b0.sum())
    disp[b0] = (yb[None] * amt[b0, None]) * P['bkback'] + disp[b0] * (1 - P['bkback'])
    for _ in range(12):
        b = viol(V + disp)
        if not b.any(): break
        disp[b] *= 0.75
    print('BK moved %d verts, mean %.4f max %.4f, turned back %d, still clamped %d' % (int(mv.sum()), np.linalg.norm(disp[mv], axis=1).mean(), np.linalg.norm(disp, axis=1).max(), nb0, int(viol(V + disp).sum())))
    V = V + disp
VK = crown_lift(V, P['crownkey']) if P['crownkey'] > 0 else None; N = np.array(NN); UV = np.array(UVs); FLw = np.array(FL)
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new('JadeHair'); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in FF]); me.update()
lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv)
u1 = me.uv_layers.new(name='UVMap'); u1.data.foreach_set('uv', UV[lv].reshape(-1).astype(np.float64))
ca = me.color_attributes.new('Flow', 'FLOAT_COLOR', 'POINT')
ca.data.foreach_set('color', np.concatenate([FLw * 0.5 + 0.5, np.ones((len(V), 1))], 1).reshape(-1).astype(np.float64))
me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
for p in me.polygons: p.use_smooth = True
if VK is not None:   # r4: view-dependent crown option = shape key 'crown_up' (weight 1 = profile-drawing crown height; driven by the camera side angle at runtime)
    o_tmp = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o_tmp); o_tmp.shape_key_add(name='Basis'); kb = o_tmp.shape_key_add(name='crown_up')
    kb.data.foreach_set('co', VK.reshape(-1).astype(np.float64)); bpy.data.objects.remove(o_tmp)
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
_lt = np.array([t.vertices[:] for t in me.loop_triangles]); _uvx = UV[_lt][..., 0].mean(1); _uvy = UV[_lt][..., 1].mean(1)
_al = np.where((_uvx >= 2000) & (_uvx < 3000), _uvy, 1.0)
np.savez_compressed(f'{HD}/out/{TAG}_hair.npz', V=V.astype(np.float32), T=_lt.astype(np.int32), A=_al.astype(np.float32), UV=UV.astype(np.float32))   # r4: CPU probe dump (Blender coords)
bpy.ops.wm.save_as_mainfile(filepath=f'{HD}/out/{TAG}_hair.blend')
print('GEN', TAG, 'verts', len(V), 'tris', len(me.loop_triangles), 'locks', nl, 'mass verts', nmass, 'mean len %.3f' % np.mean(lens), 'hair cells', int(HAIR.sum()))
