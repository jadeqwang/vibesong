# Round 3b: Max's fixed head on a clean MPFB male body WITH THAT BODY'S OWN SKELETON (Mixamo names; MPFB A-pose rest).
#  - body (below a seam in the lower neck) = MPFB male (male/xmc_male_rig.py npz), uniform scale s = Max Neck z / MPFB Neck z
#    (about the floor), translated in x/y so the MPFB neck tube (same vertex indices) is centred on Max's neck tube at the seam
#  - head + upper neck = r24x1 verbatim (positions, normals, weights); seam band z0..z1 (Max z) blends positions + weights;
#    shoulder/trapezius verts lateral of the neck (|x| > 7-11 cm, z < z1) are pure MPFB (the old pleat ring is not kept)
#  - skeleton: every body joint moved to the MPFB rig's joint (same transform); Neck/Head/eyes/HeadTop_End/Spring_* untouched,
#    so the head's global rest (and every head mesh) is unchanged. Node rotations unchanged (rest is still identity-oriented);
#    the rest pose is now MPFB's A-pose -> shot pose dicts written for the old T-pose rest must go through male/xmc_posefix.py
#  - bbox of the Body POSITION accessor never grows (Godot quantisation)
# usage: xmc_rigbody.py IN.glb RIG.npz OUT.glb [z0=1.30 z1=1.36 dy=0 dx=0 base=PATH]
import sys
from scipy.spatial.transform import Rotation as Rot
import json, numpy as np, trimesh
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); import xmc_glb; from xmc_glb import GLB
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/male'); import xmc_skel as xs
xmc_glb.NC['MAT4'] = 16
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.spatial import cKDTree
IN, RIG, OUT = sys.argv[1:4]; P = dict(z0=1.30, z1=1.36, dy=0.0, dx=0.0, base='', grow=0.0, split=1.0, attach=0.0, ra0=1.37, ra1=1.40, s=0.0, dz=0.0, smooth=0.0, uvres=0.0, uvw=0.05, uvd=0.015, tzb=0.0, loft=0.0, smv=0.0, tex='', dock=0.0, dockrep=0.0, docklam=0.02)
for kv in sys.argv[4:]:
    k, v = kv.split('=', 1); P[k] = v if k in ('base', 'tex') else float(v)
g = GLB(IN); pr = g.J['meshes'][0]['primitives'][0]; assert g.J['meshes'][0]['name'] == 'Body'
A = pr['attributes']; Pg = g.get(A['POSITION']).astype(float); Ng = g.get(A['NORMAL']).astype(float); F = g.get(pr['indices']).reshape(-1, 3)
Jg = g.get(A['JOINTS_0']).astype(int); Wg = g.get(A['WEIGHTS_0']).astype(float)
bl = lambda X: np.stack([X[:, 0], -X[:, 2], X[:, 1]], 1); gl = lambda X: np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1)
V = bl(Pg); NB = 13380
R = np.load(RIG); M = R['V'].astype(float); rn = list(R['names']); RH = R['heads'].astype(float); RW = R['W'].astype(float)
sk = g.J['skins'][0]; jn = [g.J['nodes'][j]['name'] for j in sk['joints']]; NJ = len(jn)
JB = xs.joints_blender(g.J)
# --- glb -> MPFB base index map (exact positions in the pin's base npz)
BASE = P['base'] or IN.replace('.glb', '_base.npz')
Bv = np.load(BASE)['Body/V'].astype(float); dmap, imap = cKDTree(Bv).query(Pg); inb = (imap < NB) & (dmap < 5e-4)
# --- similarity: scale about the floor, x/y shift from the neck tube at the seam (same base indices in both)
floor = V[:, 2].min()
s = P['s'] or (JB['Neck'][2] - floor) / RH[rn.index('Neck')][2]
Ms = M * s; RHs = RH * s; Ms[:, 2] += floor; RHs[:, 2] += floor
if P['attach']:
    # round 3c (standard practice): put the head ON the body's own neck: align the MPFB upper-neck ring (same vertex indices)
    # with Max's upper-neck ring under the jaw in x, y AND z; the body keeps its natural neck length below it
    ring = inb & (V[:, 2] > P['ra0']) & (V[:, 2] < P['ra1']) & (np.abs(V[:, 0]) < 0.07)
    bi = imap[ring]; sh = (V[ring] - Ms[bi]).mean(0) + np.array([P['dx'], P['dy'], P['dz']])
else:
    ring = inb & (V[:, 2] > P['z0'] + 0.01) & (V[:, 2] < P['z1']) & (np.abs(V[:, 0]) < 0.06)
    bi = imap[ring]
    sh = np.r_[(V[ring, :2] - Ms[bi, :2]).mean(0) + np.array([P['dx'], P['dy']]), 0.0]
Ms = Ms + sh; RHs = RHs + sh
TILT = None
if P.get('pitch'):
    # round 2 (Fable, 12-07 stack fix): the fixed head's rest is nodded ~5 deg chin-down relative to the drawings' level head (every solved head camera
    # compensates). Pitch the placed body + its joints by the same angle about the head's neck-ring centre, so the body's up-axis is the head's
    # up-axis; the head bytes stay. + = nod-down (feet go back). The glb rest then leans by `pitch` in world: un-tilt on Hips (xmn_tiltshots.py).
    piv = V[ring].mean(0).copy(); piv[0] = 0.0
    if P.get('pvz'): piv[2] = P['pvz']
    if P.get('pvy') is not None and 'pvy' in P: piv[1] = P['pvy']
    a_ = np.radians(P['pitch']); Rx = np.array([[1, 0, 0], [0, np.cos(a_), -np.sin(a_)], [0, np.sin(a_), np.cos(a_)]])
    Ms = (Ms - piv) @ Rx.T + piv; RHs = (RHs - piv) @ Rx.T + piv
    TILT = dict(pitch_deg=float(P['pitch']), pivot_blender=[float(x) for x in piv]); print('NECK TILT', json.dumps(TILT))
DOCK = {}
if P['dock'] or P.get('dockrep', 0):
    # round 3c "docking": rigid-align the body's neck tube to the head's fixed seam ring (z1..z1+8 mm), point-to-plane ICP with
    # 4 DOF (tilt rx, ry + horizontal tx, ty about the ring centre); a tube can't fix vertical slide/spin, so the shoulder-fit
    # height is kept. Reports the ring residual before/after.
    import trimesh
    BF = np.load('/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/base/xmc_fb_clamp.npz')['F']
    Qm = (V[:, 2] >= P['z1']) & (V[:, 2] < P['z1'] + 0.008)
    c0 = V[Qm & (np.abs(V[:, 0]) < 0.08)].mean(0); Qm &= np.linalg.norm(V[:, :2] - c0[:2], axis=1) < 0.075
    Q = V[Qm]; cz = c0.copy()
    nz = (np.abs(Ms[BF].mean(1)[:, 2] - P['z1']) < 0.04) & (np.abs(Ms[BF].mean(1)[:, 0]) < 0.10)
    def resid(Mx):
        tm = trimesh.Trimesh(Mx, BF[nz], process=False); cp, d, t = trimesh.proximity.closest_point(tm, Q)
        sgn = np.sign(((Q - cp) * tm.face_normals[t]).sum(1)); return cp, d * sgn, tm.face_normals[t]
    cp, d0, _ = resid(Ms); Rtot = np.eye(3); ttot = np.zeros(3)
    if P['dock']:
        for it in range(30):
            cp, d, n = resid(Ms)
            # minimise sum (n . (R p + t - q))^2 linearised: R ~ I + [w]x, w = (rx, ry, 0), t = (tx, ty, 0); p about cz
            pc = cp - cz; Jr = np.cross(pc, n)      # d/dw of n.(w x p) = (p x n)
            Aj = np.c_[Jr[:, 0], Jr[:, 1], n[:, 0], n[:, 1]]; b = ((Q - cp) * n).sum(1)
            lam = P.get('docklam', 0.02)    # tilt is weakly constrained by a tube: damp it (Tikhonov), cap the total at 6 deg
            x = np.linalg.solve(Aj.T @ Aj + np.diag([lam, lam, 1e-6, 1e-6]) * len(Aj), Aj.T @ b)
            tot = Rot.from_matrix(Rot.from_rotvec([x[0], x[1], 0]).as_matrix() @ Rtot).as_rotvec()
            if np.linalg.norm(tot) > np.radians(6): x[:2] = 0
            Rm = Rot.from_rotvec([x[0], x[1], 0]).as_matrix(); tt = np.array([x[2], x[3], 0])
            Ms = (Ms - cz) @ Rm.T + cz + tt; RHs = (RHs - cz) @ Rm.T + cz + tt
            Rtot = Rm @ Rtot; ttot = Rm @ ttot + tt
            if np.abs(x).max() < 1e-6: break
    cp, d1, _ = resid(Ms)
    DOCK = dict(ring_verts=int(Qm.sum()), before_mm=dict(rms=round(float(np.sqrt((d0 ** 2).mean()) * 1000), 2), mean=round(float(d0.mean() * 1000), 2), max=round(float(np.abs(d0).max() * 1000), 2)),
                after_mm=dict(rms=round(float(np.sqrt((d1 ** 2).mean()) * 1000), 2), mean=round(float(d1.mean() * 1000), 2), max=round(float(np.abs(d1).max() * 1000), 2)),
                rot_deg=round(float(np.degrees(np.linalg.norm(Rot.from_matrix(Rtot).as_rotvec()))), 2), shift_mm=(np.round(ttot * 1000, 1)).tolist())
    print('DOCK', DOCK)
if P.get('dump'):
    BF_ = np.load('/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/base/xmc_fb_clamp.npz')['F']
    np.savez(OUT.replace('.glb', '_dump.npz'), V=V, Ms=Ms, imap=imap, inb=inb, F=F, BF=BF_, UV=g.get(A['TEXCOORD_0']), N=bl(Ng), RHs=RHs, rn=np.array(rn), Wg=Wg, Jg=Jg, RW=RW); print('DUMPED'); sys.exit(0)
# --- blend weight per glb vertex: 1 = MPFB, 0 = Max original
sm = lambda t: (lambda c: c * c * (3 - 2 * c))(np.clip(t, 0, 1))
z = V[:, 2]
w = sm((P['z1'] - z) / (P['z1'] - P['z0']))
lat = sm((np.abs(V[:, 0]) - 0.07) / 0.04) * (z < P['z1'] + 0.005)
w = np.maximum(w, lat)
tgt = V.copy(); tgt[inb] = Ms[imap[inb]]
# unmapped glb verts (head/neck edited after the base, z >= 1.33): displacement from the nearest mapped verts (IDW)
um = ~inb
D = np.zeros_like(V); D[inb] = tgt[inb] - V[inb]
if um.any():
    kd = cKDTree(V[inb]); dd, ii = kd.query(V[um], k=8); iw = 1 / np.maximum(dd, 1e-4); iw /= iw.sum(1, keepdims=True)
    D[um] = (D[inb][ii] * iw[:, :, None]).sum(1)
if P['tzb']:
    # round 3c: adaptive band: a vertex below the fixed head ring is pure body only once its MPFB target lies below tzb; the rest
    # of the neck between is free (harmonic), so the squeeze is monotonic at every angle (fixed z0 folded the neck sides)
    tz = z + D[:, 2]; below = z < P['z1']
    pin = below & inb & (tz < P['tzb'])             # only REAL MPFB targets can be pinned (unmapped head-edited verts: IDW guess)
    w = np.where(pin, 1.0, np.where(below, 0.5, 0.0)); w = np.maximum(w, np.where(below & inb, lat, 0))
w[w < 1e-4] = 0
E = w[:, None] * D
if P['loft'] == 2:
    # round 3c "anatomical docking": the neck between the body's neck-base loop (z0, MPFB targets) and the head's fixed seam ring
    # (z1) is a per-angle cubic Hermite tube: end tangents = Max's neck axis at the ring and the MPFB neck direction at the base
    # (the neck pivots at its base instead of shearing), cross-section tapers smoothly; Max's own surface detail fades out
    # below the ring and the MPFB targets' detail fades in above the base, so both ends join exactly.
    z0, z1 = P['z0'], P['z1']; tg = V + D
    c0 = V[(np.abs(z - z1) < 0.004) & (np.abs(V[:, 0]) < 0.08)].mean(0)
    th = np.arctan2(V[:, 1] - c0[1], V[:, 0] - c0[0])
    nk = np.linalg.norm(V[:, :2] - c0[:2], axis=1) < 0.085
    def loop(sel, X, ang):
        a = th[sel]; Xs = X[sel]; dd = np.abs(((ang[:, None] - a[None, :]) + np.pi) % (2 * np.pi) - np.pi)
        ww = np.exp(-(dd / 0.12) ** 2) + 1e-12; return (ww @ Xs) / ww.sum(1, keepdims=True)
    band = (z >= z0) & (z < z1) & nk
    ab = th[band]
    Lt = loop(nk & (np.abs(z - z1) < 0.004), V, ab); Lu = loop(nk & (np.abs(z - (z1 + 0.012)) < 0.004), V, ab)
    sb = nk & inb & (np.abs(z - z0) < 0.005); sb2 = nk & inb & (np.abs(z - (z0 - 0.012)) < 0.005)
    Lb = loop(sb, tg, ab); Lb2 = loop(sb2, tg, ab)
    ch = np.linalg.norm(Lb - Lt, axis=1, keepdims=True)
    # tube AXIS directions (same for every angle): Max neck axis at the ring, MPFB neck axis at the base (loop centroids)
    su = nk & inb & (np.abs(z - (z0 + 0.015)) < 0.005)
    cX = [V[nk & (np.abs(z - hh) < 0.004) & (np.linalg.norm(V[:, :2] - c0[:2], axis=1) < 0.06)].mean(0) for hh in (z1 - 0.005, z1 - 0.035)]
    at = cX[1] - cX[0]; at /= np.linalg.norm(at)            # Max's own neck axis just below the ring, pointing down
    hb = tg[sb][:, 2].mean(); cM = []
    for hh in (hb, hb + 0.025):     # MPFB neck axis from slices of the placed MPFB mesh itself (radius < 7 cm of the ring centre)
        mm = (np.abs(Ms[:, 2] - hh) < 0.004) & (np.linalg.norm(Ms[:, :2] - c0[:2], axis=1) < 0.05); cM.append(Ms[mm].mean(0))
    ab_ = cM[0] - cM[1]; ab_ /= np.linalg.norm(ab_)        # pointing down the MPFB neck
    if P.get('axistan', 0):
        dt = np.tile(at, (len(Lt), 1)); db = np.tile(ab_, (len(Lt), 1))
    else:   # per-angle surface tangents (C1 with Max's neck just below the ring and with the MPFB surface below the base)
        Ld = loop(nk & (np.abs(z - (z1 - 0.012)) < 0.004), V, ab)
        dt = Ld - Lt; dt /= np.linalg.norm(dt, axis=1, keepdims=True); db = Lb2 - Lb; db /= np.linalg.norm(db, axis=1, keepdims=True)
    mt, mb = dt * ch * P.get('tan', 1.0), db * ch * P.get('tan', 1.0)
    sP = ((z1 - z[band]) / (z1 - z0))[:, None]
    h00 = 2 * sP ** 3 - 3 * sP ** 2 + 1; h10 = sP ** 3 - 2 * sP ** 2 + sP; h01 = -2 * sP ** 3 + 3 * sP ** 2; h11 = sP ** 3 - sP ** 2
    Pc = h00 * Lt + h10 * mt + h01 * Lb + h11 * mb
    # detail terms: Max's own deviation from its smooth loop (top), target's deviation from the base loop (bottom)
    Vb = V[band]; zb = z[band]; cand = np.flatnonzero(nk & (z >= z0 - 0.01) & (z < z1 + 0.01))
    dth = np.abs(((ab[:, None] - th[cand][None, :]) + np.pi) % (2 * np.pi) - np.pi); dzz = zb[:, None] - z[cand][None, :]
    ww = np.exp(-(dth / 0.12) ** 2 - (dzz / 0.004) ** 2) + 1e-12; Qs = (ww @ V[cand]) / ww.sum(1, keepdims=True)
    ftop = 1 - sm(sP[:, 0] / 0.35); fbot = 1 - sm((1 - sP[:, 0]) / 0.35)
    tb = tg[band]; Lbv = loop(sb, tg, ab)
    newp = Pc + ftop[:, None] * (Vb - Qs) + fbot[:, None] * np.where(inb[band][:, None], tb - Lbv, 0)
    E = w[:, None] * D; E[band] = newp - Vb
    w[band] = np.maximum(sm(sP[:, 0]), 1e-4); w[(z < z0)] = 1.0
    w[(z >= z0) & (z < z1) & ~nk] = np.maximum(w[(z >= z0) & (z < z1) & ~nk], lat[(z >= z0) & (z < z1) & ~nk])
    E[(z >= z0) & (z < z1) & ~nk] = w[(z >= z0) & (z < z1) & ~nk, None] * D[(z >= z0) & (z < z1) & ~nk]
    print('LOFT2 band', int(band.sum()), 'chord mm mean %.1f' % (ch.mean() * 1000), 'axis angle top/base deg %.1f' % np.degrees(np.arccos(np.clip((dt * db).sum(1).mean(), -1, 1))), 'at', at.round(2), 'ab', ab_.round(2))
elif P['loft']:
    # round 3c: monotonic neck loft between Max's fixed ring (z1) and the real MPFB displacement at the lower ring (z0),
    # interpolated by angle around the neck axis; profile s(t) slope <= 1.2 so the squeeze never inverts the height order.
    z0, z1 = P['z0'], P['z1']
    rg = inb & (np.abs(z - z0) < 0.006) & (np.abs(V[:, 0]) < 0.09)
    c0 = V[rg, :2].mean(0); ang = lambda X: np.arctan2(X[:, 1] - c0[1], X[:, 0] - c0[0])
    ar = ang(V[rg]); Dr = D[rg]
    band = (z >= z0) & (z < z1)
    da = np.abs(((ang(V[band])[:, None] - ar[None, :]) + np.pi) % (2 * np.pi) - np.pi)
    iwl = np.exp(-(da / 0.25) ** 2) + 1e-9; iwl /= iwl.sum(1, keepdims=True); Er = iwl @ Dr
    t = (z1 - z[band]) / (z1 - z0); st = 0.6 * t + 0.4 * sm(t)
    latb = np.where(inb[band], lat[band], 0.0)[:, None]
    E[band] = latb * D[band] + (1 - latb) * st[:, None] * Er
    w[band] = np.maximum(st, latb[:, 0]); w[band & (w < 1e-4)] = 1e-4
    w[(z < z0)] = np.maximum(w[z < z0], 1.0)
if P.get('smooth', 40) > 0:
    # round 3c: harmonic smoothing of the seam displacement inside the band (pure head w=0 and pure body w=1 fixed): per-index
    # blending of two different necks (+ IDW for the head-edited verts) folded a few neck-side triangles
    key = np.unique(np.round(V, 6), axis=0, return_inverse=True)[1].ravel(); K = key.max() + 1
    from scipy.sparse import coo_matrix
    e = np.r_[np.c_[key[F[:, 0]], key[F[:, 1]]], np.c_[key[F[:, 1]], key[F[:, 2]]], np.c_[key[F[:, 2]], key[F[:, 0]]]]
    Adj = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(K, K)).tocsr(); Adj = ((Adj + Adj.T) > 0).astype(float)
    deg = np.asarray(Adj.sum(1)).ravel() + 1e-9
    Ek = np.zeros((K, 3)); np.add.at(Ek, key, E); cnt = np.bincount(key, minlength=K)[:, None]; Ek /= np.maximum(cnt, 1)
    wk = np.zeros(K); np.maximum.at(wk, key, w); free = (wk > 0) & (wk < 1)
    for _ in range(int(P.get('smooth', 40))):
        En = (Adj @ Ek) / deg[:, None]; Ek[free] = En[free]
    E = Ek[key]
NV = V + E
moved = (w > 0) | (np.abs(E).sum(1) > 0)
assert NV[~moved].tolist() == V[~moved].tolist()
assert (V[moved & (z > P['z1'] + 0.006), :]).size == 0, 'moved above the seam'
# --- weights: MPFB rig weights (by name) blended with the original by w
def dense(J4, W4):
    Wd = np.zeros((len(J4), NJ))
    for k in range(4): np.add.at(Wd, (np.arange(len(J4)), J4[:, k]), W4[:, k])
    return Wd
Wold = dense(Jg, Wg)
col = np.array([jn.index(n) if n in jn else -1 for n in rn]); assert (col >= 0).all(), 'rig bone missing in the glb skeleton'
Wm = np.zeros((len(V), NJ)); Wb = np.zeros((NB, NJ)); np.add.at(Wb.T, col, RW.T)
Wm[inb] = Wb[imap[inb]]
if um.any(): Wm[um] = (Wm[inb][ii] * iw[:, :, None]).sum(1)
Wn = w[:, None] * Wm + (1 - w[:, None]) * Wold
J4 = np.argsort(-Wn, 1)[:, :4]; W4 = np.take_along_axis(Wn, J4, 1); W4 /= W4.sum(1, keepdims=True)
J4[~moved], W4[~moved] = Jg[~moved], Wg[~moved]
# --- normals: area-weighted, welded by position, only for moved verts
key = np.unique(np.round(NV, 6), axis=0, return_inverse=True)[1].ravel()
fn = np.cross(NV[F[:, 1]] - NV[F[:, 0]], NV[F[:, 2]] - NV[F[:, 0]])
acc = np.zeros((key.max() + 1, 3))
for c in range(3): np.add.at(acc, key[F[:, c]], fn)
NN = acc[key]; NN /= np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-12)
Nn = Ng.copy(); Nn[moved] = gl(NN[moved])
# --- write mesh. split=1 (default): the Body primitive keeps ONLY the triangles that touch the head/neck band (all verts w < 1),
# positions inside its ORIGINAL bbox (Godot quantises positions in the surface AABB: same box -> head bit-identical);
# every triangle with a pure-MPFB vertex goes to a new skinned mesh 'MaxBody' (same skin + same material), seam verts duplicated.
Pn = gl(NV).astype('<f4'); Pn[~moved] = Pg[~moved].astype('<f4')
lo, hi = Pg.min(0).astype('<f4'), Pg.max(0).astype('<f4')
pa = A['POSITION']; mn, mx = g.J['accessors'][pa]['min'], g.J['accessors'][pa]['max']
if P['split']:
    pure = w >= 1 - 1e-6
    tb = ~pure[F].any(1)
    if P['smv']: tb = ~moved[F].any(1)      # round 3c: every moved triangle -> MaxBody (own skin material); Body = untouched skin only
    Fb, Fm = F[tb], F[~tb]
    ref = np.unique(Fb); Pb = Pg.astype('<f4').copy(); Pb[ref] = Pn[ref]
    grew = (Pb.min(0) < lo) | (Pb.max(0) > hi); Pb = np.clip(Pb, lo, hi)
    g.put(pa, Pb); g.J['accessors'][pa]['min'], g.J['accessors'][pa]['max'] = mn, mx
    ia = pr['indices']; g.J['accessors'][ia]['count'] = int(Fb.size); g.put(ia, Fb.reshape(-1, 1).astype(np.dtype(xmc_glb.CT[g.J['accessors'][ia]['componentType']])))
    um_ = np.unique(Fm); remap = -np.ones(len(V), int); remap[um_] = np.arange(len(um_))
    UVa = g.get(A['TEXCOORD_0']).astype(float)
    if P['uvres']:
        # round 3c: the seated head's neck is shorter than Max's own neck, so index-matched verts squeeze Max's lower-neck/
        # clavicle shading up under the jaw. Both necks now occupy the same space -> re-sample the texture SPATIALLY: each moved
        # neck vertex takes the UV of the ORIGINAL Max surface point nearest to its new position (head verts w=0 untouched).
        import trimesh
        NVb = NV; zc = V[F].mean(1)
        tsel = (zc[:, 2] > 1.20) & (zc[:, 2] < 1.43) & (np.abs(zc[:, 0]) < 0.13)
        # only within the vertex's own UV island (glb verts are split at UV seams -> index connectivity = island), else seams jump
        from scipy.sparse import coo_matrix as _coo
        from scipy.sparse.csgraph import connected_components
        ee = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]
        _, isl = connected_components(_coo((np.ones(len(ee)), (ee[:, 0], ee[:, 1])), shape=(len(V), len(V))), directed=False)
        sel = moved & (w > P.get('uvw', 0.05)) & (NVb[:, 2] > 1.22) & (NVb[:, 2] < 1.42) & (np.abs(NVb[:, 0]) < 0.11)
        UVa = UVa.copy(); nd = []; tisl = isl[F[:, 0]]
        for I in np.unique(isl[sel]):
            ts = tsel & (tisl == I); vs = np.flatnonzero(sel & (isl == I))
            if not ts.any(): continue
            tm = trimesh.Trimesh(V, F[ts], process=False); cp, dist, tid = trimesh.proximity.closest_point(tm, NVb[vs])
            ok = dist < P.get('uvd', 0.015); Ft = F[ts][tid[ok]]; bc = trimesh.triangles.points_to_barycentric(V[Ft], cp[ok])
            UVa[vs[ok]] = (bc[:, :, None] * UVa[Ft]).sum(1); nd.append(int(ok.sum()))
        g.put(A['TEXCOORD_0'], UVa.astype('<f4')); print('UVRES verts', int(sel.sum()), 'resampled', sum(nd), 'islands', len(nd))
    EXTRA = []
    if P.get('bridge'):
        # xmn (Fable): MaxBody = the placed MPFB mesh itself docked to the head ring + a new strip; MaxNeckTop = Max's own neck
        # triangles clipped at the cut plane (head material) -> see xmn_neck.py
        import xmn_neck, cv2
        BF_ = np.load('/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/base/xmc_fb_clamp.npz')['F']
        bvI = g.J['bufferViews'][g.J['images'][0]['bufferView']]; o_ = bvI.get('byteOffset', 0)
        atlas = cv2.imdecode(np.frombuffer(bytes(g.bin[o_:o_ + bvI['byteLength']]), np.uint8), cv2.IMREAD_UNCHANGED)
        mb, nt, img, info = xmn_neck.build(V, F, bl(Ng), UVa, Wold, tb, Ms, BF_, Wb, atlas, P)
        print('NECK', json.dumps(info))
        TEXPNG = OUT.replace('.glb', '_skin.png'); cv2.imwrite(TEXPNG, img)
        MAXBODY = dict(name='MaxBody', V=gl(mb['V']), N=gl(mb['N']), F=mb['F'], UV=mb['UV'], J=mb['J'], W=mb['W'],
                       material=dict(tex=0, name='JadeSkinPaintMaxBody', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=0.6)))
        EXTRA = [dict(name='MaxNeckTop', V=gl(nt['V']), N=gl(nt['N']), F=nt['F'], UV=nt['UV'], J=nt['J'], W=nt['W'],
                      material=dict(name='JadeSkinPaintNeckTop', doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=g.J['materials'][pr['material']]['pbrMetallicRoughness']['baseColorTexture']['index']), metallicFactor=0.0, roughnessFactor=0.6)))]
        P['tex'] = TEXPNG
        np.savez(OUT.replace('.glb', '_maxbody.npz'), V=mb['V'], F=mb['F'], UV=mb['UV'], base_idx=mb['base_idx'], J=mb['J'], W=mb['W'], NT_V=nt['V'], NT_F=nt['F'], info=json.dumps(info))
    else:
      MAXBODY = dict(name='MaxBody', V=Pn[um_].astype(float), N=Nn[um_], F=remap[Fm], UV=UVa[um_], J=J4[um_], W=W4[um_], material_index=pr['material'])
      np.savez(OUT.replace('.glb', '_maxbody.npz'), V=bl(MAXBODY['V']), V0=V[um_], UV=MAXBODY['UV'], F=MAXBODY['F'], moved=moved[um_], w=w[um_], z1=P['z1'], idx=um_, moved_all=moved, V0_all=V)
      if P['tex']:
        R2 = np.load(P['tex'].replace('.png', '_uv.npz')); dup = R2['dup']
        for k_ in ('V', 'N', 'J', 'W'): MAXBODY[k_] = np.r_[MAXBODY[k_], MAXBODY[k_][dup]] if len(dup) else MAXBODY[k_]
        MAXBODY['UV'] = R2['UV']; MAXBODY['F'] = R2['F']
        MAXBODY.pop('material_index'); MAXBODY['material'] = dict(tex=0, name='JadeSkinPaintMaxBody', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=0.6))
else:
    EXTRA = []
    grew = (Pn.min(0) < lo) | (Pn.max(0) > hi)
    if P['grow']:   # bigger box: head quantisation changes (round 3b test: 1-3 levels in the face, metric rows move) -> not used
        g.put(pa, Pn)
    else:
        Pn = np.clip(Pn, lo, hi); g.put(pa, Pn); g.J['accessors'][pa]['min'], g.J['accessors'][pa]['max'] = mn, mx
    MAXBODY = None
g.put(A['NORMAL'], Nn.astype('<f4')); g.put(A['JOINTS_0'], J4.astype('u1')); g.put(A['WEIGHTS_0'], W4.astype('<f4'))
# --- skeleton: move body joints to the rig (global translation only), recompute local TRS + inverse bind matrices
KEEP = {'Neck', 'Head', 'LeftEye', 'RightEye', 'HeadTop_End'}
Gm = xs.node_globals(g.J); N = g.J['nodes']; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
newG = {i: Gm[i].copy() for i in Gm}
for k, j in enumerate(sk['joints']):
    n = jn[k]
    if n in KEEP or n not in rn: continue
    p = RHs[rn.index(n)]; newG[j][:3, 3] = gl(p[None])[0]
# Spring_* (unweighted strap helpers) and the head bones keep their global rest; recompute every joint's local from globals
order = list(sk['joints'])
for j in order:
    if j in par:
        L = np.linalg.inv(newG[par[j]]) @ newG[j]
    else:
        L = newG[j]
    if np.array_equal(newG[j], Gm[j]) and (j not in par or np.array_equal(newG[par[j]], Gm[par[j]])): continue   # untouched: keep original bits
    N[j]['translation'] = [float(x) for x in L[:3, 3]]
    Rm = L[:3, :3]; assert np.allclose(Rm, Gm[j][:3, :3] if j not in par else (np.linalg.inv(Gm[par[j]]) @ Gm[j])[:3, :3], atol=1e-5)
ibm_a = sk['inverseBindMatrices']; IB = g.get(ibm_a).reshape(-1, 4, 4)
# check the old IBMs are inv(global) (column-major)
assert np.allclose(IB[jn.index('Head')].T, np.linalg.inv(Gm[sk['joints'][jn.index('Head')]]), atol=1e-4)
IBn = np.array([np.linalg.inv(newG[j]).T for j in sk['joints']])
same = [k for k, j in enumerate(sk['joints']) if np.array_equal(newG[j], Gm[j])]
IBn[same] = IB[same]                      # unchanged joints keep their ORIGINAL float32 IBM bits (head skinning bit-identical)
g.put(ibm_a, IBn.reshape(-1, 16).astype('<f4'))
g.save(OUT)
if MAXBODY is not None:
    import xmc_glbappend2 as ga; ga.append(OUT, OUT, [MAXBODY] + EXTRA, images=([('max_body_skin', open(P['tex'], 'rb').read())] if P['tex'] else ()))
# --- report
fn0 = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
JBn = {jn[k]: bl(newG[j][None, :3, 3])[0] for k, j in enumerate(sk['joints'])}
rep = dict(feet_above_floor_cm=round(float((Ms[:, 2].min() - floor) * 100), 2), maxbody_tris=(0 if MAXBODY is None else int(len(MAXBODY['F']))), body_tris_kept=(int(len(F)) if MAXBODY is None else int(len(Fb))), params=P, scale=float(s), shift_xy=sh[:2].round(4).tolist(), mapped=int(inb.sum()), moved=int(moved.sum()),
           zmax_moved=float(z[moved].max()), max_disp=float(np.linalg.norm(NV - V, axis=1).max()), bbox_clipped=grew.tolist(),
           joints={n: np.round(JBn[n], 4).tolist() for n in ('Hips', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'LeftArm', 'RightArm', 'LeftForeArm', 'LeftUpLeg', 'LeftFoot')},
           shoulder_joint_spacing=float(JBn['LeftArm'][0] - JBn['RightArm'][0]), kept_bones=sorted(KEEP))
rep['tilt'] = TILT; json.dump(rep, open(OUT.replace('.glb', '_rigbody.json'), 'w'), indent=1); print('RIGBODY', json.dumps(rep)[:900])
