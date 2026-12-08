# Charlie (xcc) port of Max agent's male/xmc_rigbody.py (round 3b/3c method): Charlie's fixed head ON a clean MPFB male body with
# that body's OWN skeleton (Mixamo names, MPFB A-pose rest). Differences from Max: Charlie's Body has 12 primitives (one per
# material; the arms/hands live in Charlie_Charcoal_Proxy, legs/feet in Charlie_Denim_Proxy), each with its own vertex set,
# 4 extra UV sets and 46 face morph targets.
#  - attach (standard practice): MPFB upper-neck ring (same MH base vertex indices) aligned to Charlie's ring under the jaw in x, y, z;
#    scale 1 (height comes from MPFB sliders, not scaling); the body keeps its natural neck below the ring.
#  - seam band y z0..z1 (Godot y) blends positions + weights; harmonic smoothing of the seam displacement (welded across primitives);
#    lateral |x| > 7-11 cm below z1 = pure MPFB
#  - per primitive: triangles touching a pure-MPFB vertex go to a new skinned mesh 'CharlieBody' (one primitive per material, same
#    materials, all UV sets); triangles left in Body keep their positions inside the primitive's ORIGINAL bbox (Godot quantises per
#    surface AABB -> head bit-identical); a Body primitive left with no triangles is removed from Body
#  - skeleton: body joints moved to the MPFB joints; Neck/Head/eyes/HeadTop_End/Curl*/Spring_* keep their global rest (original bits)
# usage: xcc_rigbody.py IN.glb RIG.npz OUT.glb [z0=1.28 z1=1.33 ra0=1.33 ra1=1.36 dx=0 dy=0 dz=0 smooth=80 lat=1]
#   grow=1,6: primitive indices whose bbox may grow (proxy shirt, neck paint); the face skin (0) is always clipped
#   NOTE: dx, dy, dz are GODOT axes: dy = up, dz = FORWARD (z0/z1/ra0/ra1 are Godot y heights)
import sys, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/male')
import xcc_glb; from xcc_glb import GLB; import xcc_skel as xs; import xcc_glbappend2 as ga
xcc_glb.NC['MAT4'] = 16; xcc_glb.CT[5121] = 'u1'
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
IN, RIG, OUT = sys.argv[1:4]
P = dict(z0=1.28, z1=1.33, ra0=1.33, ra1=1.36, dx=0.0, dy=0.0, dz=0.0, smooth=80.0, lat=1.0, grow='', untangle=60.0, dock=0.0, hc=1.36, pmax=8.0, lam=0.0005, ty=0.0, uvres=0.0, uv_lo=1.27, uv_x=0.11, blend=0.03, radial=0.0, rad_lo=0.0, pitch=0.0, nsmooth=0.0, ns_lo=1.29, ns_x=0.10)
for kv in sys.argv[4:]:
    k, v = kv.split('='); P[k] = v if k == 'grow' else float(v)
GROW = {int(x) for x in str(P['grow']).split(',') if x != ''}   # primitives allowed to grow their bbox (body/neck surfaces, NOT the face skin)
NB = 13380
g = GLB(IN); assert g.J['meshes'][0]['name'] == 'Body'
prims = g.J['meshes'][0]['primitives']
# ---- gather all Body primitives (Godot frame, y up)
PP, NN, JJ, WW, FF, off = [], [], [], [], [], [0]
for p in prims:
    A = p['attributes']; PP.append(g.get(A['POSITION']).astype(float)); NN.append(g.get(A['NORMAL']).astype(float))
    JJ.append(g.get(A['JOINTS_0']).astype(int)); WW.append(g.get(A['WEIGHTS_0']).astype(float)); FF.append(g.get(p['indices']).reshape(-1, 3))
    off.append(off[-1]+len(PP[-1]))
V = np.vstack(PP); Nv = np.vstack(NN); Jg = np.vstack(JJ); Wg = np.vstack(WW)
F = np.vstack([f+off[k] for k, f in enumerate(FF)])
pid = np.concatenate([np.full(len(x), k) for k, x in enumerate(PP)])
# ---- rig (Blender frame) -> Godot frame
gl = lambda X: np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1)
R = np.load(RIG); M = gl(R['V'].astype(float)); rn = list(R['names']); RH = gl(R['heads'].astype(float)); RW = R['W'].astype(float)
sk = g.J['skins'][0]; jn = [g.J['nodes'][j]['name'] for j in sk['joints']]; NJ = len(jn)
# ---- glb -> MH base index map
Bv = np.load(IN.replace('.glb', '_base.npz'))['Body/V'].astype(float)
dmap, imap = cKDTree(Bv).query(V); inb = (imap < NB) & (dmap < 5e-4)
# ---- attach: align the MPFB upper-neck ring to Charlie's ring under the jaw (x, y, z), scale 1
y = V[:, 1]
ring = inb & (y > P['ra0']) & (y < P['ra1']) & (np.abs(V[:, 0]) < 0.07)
sh = (V[ring]-M[imap[ring]]).mean(0)+np.array([P['dx'], P['dy'], P['dz']])
Ms = M+sh; RHs = RH+sh
DOCK = None
if P['dock']:   # rigid docking (Jade 12-07): MPFB neck cross-section loop matched to Charlie's neck ring at y=hc
    sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/dock'); from necklib import neck_loop
    from scipy.spatial.transform import Rotation as Rot
    Bf = np.load(IN.replace('.glb', '_base.npz')); Fb = Bf['Body/tri']; Fh = np.load('/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/male/hm08_tris.npy')   # MPFB's own hm08 triangles
    lc = neck_loop(Bv, Fb, P['hc']); lc2 = neck_loop(Bv, Fb, P['hc']+0.01); ax_c = lc2['c']-lc['c']; ax_c /= np.linalg.norm(ax_c)
    piv = neck_loop(M, Fh, 1.32)['c']; best = None
    for a in ([P['pitch']] if P['pitch'] else np.arange(-P['pmax'], P['pmax']+1e-9, 1.0)):   # pitch= fixed body nod (deg, + = nod-down, Fable xmn20)
        Rr = Rot.from_euler('x', a, degrees=True).as_matrix(); Mr = (M-piv) @ Rr.T + piv
        for hm in ([P["hc"]-P["ty"]] if P["ty"] > 0 else np.arange(1.29, 1.3501, 0.0025)):   # ty fixes the lift (shoulder height)
            try: lm = neck_loop(Mr, Fh, hm); lm0 = neck_loop(Mr, Fh, hm-0.01)
            except Exception: continue
            if P["ty"] <= 0 and lm["per"] < 0.2 or lm["per"] > 0.45 or lm["w"] > 0.14 or lm["d"] > 0.13: continue
            ax_m = lm['c']-lm0['c']; ax_m /= np.linalg.norm(ax_m)
            e = np.sqrt(np.mean((lc['R']-lm['R'])**2)); ang = np.degrees(np.arccos(np.clip(ax_c @ ax_m, -1, 1)))
            cost = e + P['lam']*ang
            if best is None or cost < best[0]: best = (cost, a, hm, e, ang, lm['c'].copy(), lm['per'])
    cost, a, hm, e, ang, cm, perm = best
    Rr = Rot.from_euler('x', a, degrees=True).as_matrix(); t = lc['c']-cm; t[0] = 0.0   # no sideways shift (both symmetric)
    t += np.array([P['dx'], P['dy'], P['dz']])
    Ms = (M-piv) @ Rr.T + piv + t; RHs = (RH-piv) @ Rr.T + piv + t; sh = t
    DOCK = dict(hc=P['hc'], hm=float(hm), pitch_deg=float(a), ring_rms_mm=round(e*1000, 2), axis_angle_deg=round(float(ang), 1),
                per_head_cm=round(lc['per']*100, 2), per_body_cm=round(perm*100, 2), t=np.round(t, 4).tolist())
    print('DOCK', json.dumps(DOCK))
# ---- blend weight: 1 = MPFB, 0 = Charlie original
sm = lambda t: (lambda c: c*c*(3-2*c))(np.clip(t, 0, 1))
w = sm((P['z1']-y)/(P['z1']-P['z0']))
if P['lat']: w = np.maximum(w, sm((np.abs(V[:, 0])-0.07)/0.04)*(y < P['z1']+0.005))
D = np.zeros_like(V); D[inb] = Ms[imap[inb]]-V[inb]
um = ~inb
if um.any():   # verts not in the MH base (Charlie's edited/extra head geometry): IDW of mapped neighbours
    kd = cKDTree(V[inb]); dd, ii = kd.query(V[um], k=8); iw = 1/np.maximum(dd, 1e-4); iw /= iw.sum(1, keepdims=True)
    D[um] = (D[inb][ii]*iw[:, :, None]).sum(1)
w[w < 1e-4] = 0
RADIAL = None
if P['dock'] and P['radial']:   # band verts: radial (same height, same angle) projection onto the docked MPFB surface, no index shear
    import trimesh
    Fh2 = Fh
    tm = trimesh.Trimesh(Ms, Fh2, process=False)
    rlo = P['rad_lo'] if P['rad_lo'] > 0 else P['z0']-0.02
    band = (y > rlo) & (y < P['z1']+0.006) & (np.abs(V[:, 0]) < 0.09)
    ysb = np.arange(rlo-0.01, P['z1']+0.02, 0.005)
    def czs(VV, FFF):
        o_ = []
        for yy in ysb:
            try: o_.append(neck_loop(VV, FFF, yy, xmax=0.09)['c'][2])
            except Exception: o_.append(np.nan)
        o_ = np.array(o_); ok_ = ~np.isnan(o_); return np.interp(ysb, ysb[ok_], o_[ok_])
    czc = czs(V, F)   # Charlie axis (use the same axis for both: rays from Charlie's neck axis)
    Xb = V[band]; czb = np.interp(Xb[:, 1], ysb, czc); th = np.arctan2(Xb[:, 0], Xb[:, 2]-czb)
    org = np.c_[np.zeros(len(Xb)), Xb[:, 1], czb]; dr = np.c_[np.sin(th), np.zeros(len(Xb)), np.cos(th)]
    loc, ri, ti = tm.ray.intersects_location(org, dr, multiple_hits=True)
    far = np.full(len(Xb), -1.0); tgt = Xb.copy(); dd_ = np.linalg.norm(loc-org[ri], axis=1)
    for a_, c_, d_ in zip(ri, loc, dd_):
        if d_ < 0.12 and d_ > far[a_]: far[a_] = d_; tgt[a_] = c_
    hitb = far > 0; idxb = np.flatnonzero(band)
    near = hitb & (np.linalg.norm(tgt-Xb, axis=1) < 0.012)          # neck-wall verts only (jaw underside etc. stay put)
    a_ = np.clip((Xb[:, 1]-rlo)/0.02, 0, 1); a_ = (a_*a_*(3-2*a_))[:, None]   # index map below rlo -> radial over 2 cm
    Dr = np.where(near[:, None], tgt-Xb, 0.0); D[idxb[hitb]] = ((1-a_)*D[idxb]+a_*Dr)[hitb]
    RADIAL = dict(band_verts=int(band.sum()), hit=int(hitb.sum()), near=int(near.sum()), max_mm=round(float(np.abs(tgt[hitb]-Xb[hitb]).max())*1000, 1))
    print('RADIAL', json.dumps(RADIAL))
E = w[:, None]*D
if P['smooth'] > 0:   # harmonic smoothing of the seam displacement inside the band, welded across primitives
    key = np.unique(np.round(V, 6), axis=0, return_inverse=True)[1].ravel(); K = key.max()+1
    e = np.r_[np.c_[key[F[:, 0]], key[F[:, 1]]], np.c_[key[F[:, 1]], key[F[:, 2]]], np.c_[key[F[:, 2]], key[F[:, 0]]]]
    Adj = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(K, K)).tocsr(); Adj = ((Adj+Adj.T) > 0).astype(float)
    deg = np.asarray(Adj.sum(1)).ravel()+1e-9
    Ek = np.zeros((K, 3)); np.add.at(Ek, key, E); cnt = np.bincount(key, minlength=K)[:, None]; Ek /= np.maximum(cnt, 1)
    wk = np.zeros(K); np.maximum.at(wk, key, w); free = (wk > 0) & (wk < 1)
    for _ in range(int(P['smooth'])):
        En = (Adj @ Ek)/deg[:, None]; Ek[free] = En[free]
    E = Ek[key]
NV = V+E
if P['nsmooth'] > 0:   # Taubin smoothing of the docked neck wall (no lumps): welded, moved verts with y in ns_lo..z1, |x| < ns_x
    keyS = np.unique(np.round(V, 6), axis=0, return_inverse=True)[1].ravel(); KS = keyS.max()+1
    eS = np.r_[np.c_[keyS[F[:, 0]], keyS[F[:, 1]]], np.c_[keyS[F[:, 1]], keyS[F[:, 2]]], np.c_[keyS[F[:, 2]], keyS[F[:, 0]]]]
    AS = coo_matrix((np.ones(len(eS)), (eS[:, 0], eS[:, 1])), shape=(KS, KS)).tocsr(); AS = ((AS+AS.T) > 0).astype(float)
    dS = np.asarray(AS.sum(1)).ravel()+1e-9
    Xs = np.zeros((KS, 3)); np.add.at(Xs, keyS, NV); Xs /= np.maximum(np.bincount(keyS, minlength=KS)[:, None], 1)
    selk = np.zeros(KS, bool); m_ = (w > 0) & (V[:, 1] > P['ns_lo']) & (V[:, 1] < P['z1']) & (np.abs(V[:, 0]) < P['ns_x'])
    np.logical_or.at(selk, keyS, m_)
    allk = np.ones(KS, bool); np.logical_and.at(allk, keyS, (w > 0))   # every copy movable
    selk &= allk
    for it_ in range(int(P['nsmooth'])):
        for lam_ in (0.5, -0.53):
            L_ = (AS @ Xs)/dS[:, None]-Xs; Xs[selk] += lam_*L_[selk]
    NV = np.where(m_[:, None], Xs[keyS], NV)
moved = (w > 0) | (np.abs(E).sum(1) > 0)
# ---- untangle: folded triangles (per primitive: face normal opposes its vertices' summed normals) in the moved region are
# relaxed with a welded Laplacian (fold verts + 1-ring), head verts (not moved) fixed, until none are left
def fold_mask(X):
    bad = np.zeros(len(F), bool)
    for k in range(len(prims)):
        sl = slice(sum(len(f) for f in FF[:k]), sum(len(f) for f in FF[:k+1])); Fk = F[sl]
        fn = np.cross(X[Fk[:, 1]]-X[Fk[:, 0]], X[Fk[:, 2]]-X[Fk[:, 0]])
        kk = np.unique(np.round(X[np.unique(Fk)], 5), axis=0, return_inverse=True)[1].ravel()
        loc = -np.ones(len(X), int); loc[np.unique(Fk)] = kk; Fw = loc[Fk]
        vn = np.zeros((kk.max()+1, 3))
        for c in range(3): np.add.at(vn, Fw[:, c], fn)
        bad[sl] = (np.einsum('ij,ij->i', fn, vn[Fw].sum(1)) < 0) & (np.linalg.norm(fn, axis=1) > 1e-12) & moved[Fk].all(1)
    return bad
nfold0 = int(fold_mask(NV).sum()); it = 0
if P['untangle'] > 0 and nfold0:
    keyU = np.unique(np.round(V, 6), axis=0, return_inverse=True)[1].ravel(); KU = keyU.max()+1
    eU = np.r_[np.c_[keyU[F[:, 0]], keyU[F[:, 1]]], np.c_[keyU[F[:, 1]], keyU[F[:, 2]]], np.c_[keyU[F[:, 2]], keyU[F[:, 0]]]]
    AU = coo_matrix((np.ones(len(eU)), (eU[:, 0], eU[:, 1])), shape=(KU, KU)).tocsr(); AU = ((AU+AU.T) > 0).astype(float)
    dU = np.asarray(AU.sum(1)).ravel()+1e-9
    mk = np.zeros(KU, bool); np.logical_or.at(mk, keyU, moved); fixed_k = ~mk
    for it in range(int(P['untangle'])):
        bad = fold_mask(NV)
        if not bad.any(): break
        sel = np.zeros(KU, bool); sel[keyU[F[bad]].ravel()] = True
        sel = sel | (AU @ sel.astype(float) > 0); sel &= ~fixed_k
        Xk = np.zeros((KU, 3)); np.add.at(Xk, keyU, NV); Xk /= np.maximum(np.bincount(keyU, minlength=KU)[:, None], 1)
        Xn = (AU @ Xk)/dU[:, None]; Xk[sel] = 0.5*Xk[sel]+0.5*Xn[sel]
        NV = np.where(moved[:, None], Xk[keyU], NV)
nfold1 = int(fold_mask(NV).sum())
assert (moved & (y > P['z1']+0.006)).sum() == 0, 'moved above the seam'
# ---- weights: MPFB rig weights by name, blended by w
def dense(J4, W4):
    Wd = np.zeros((len(J4), NJ))
    for k in range(4): np.add.at(Wd, (np.arange(len(J4)), J4[:, k]), W4[:, k])
    return Wd
col = np.array([jn.index(n) if n in jn else -1 for n in rn]); assert (col >= 0).all(), 'rig bone missing in the glb skeleton'
Wb = np.zeros((NB, NJ)); np.add.at(Wb.T, col, RW.T)
Wm = np.zeros((len(V), NJ)); Wm[inb] = Wb[imap[inb]]
if um.any(): Wm[um] = (Wm[inb][ii]*iw[:, :, None]).sum(1)
Wn = w[:, None]*Wm+(1-w[:, None])*dense(Jg, Wg)
J4 = np.argsort(-Wn, 1)[:, :4]; W4 = np.take_along_axis(Wn, J4, 1); W4 /= W4.sum(1, keepdims=True)
J4[~moved], W4[~moved] = Jg[~moved], Wg[~moved]
# ---- normals for moved verts (area-weighted, welded by position)
key2 = np.unique(np.round(NV, 6), axis=0, return_inverse=True)[1].ravel()
fn = np.cross(NV[F[:, 1]]-NV[F[:, 0]], NV[F[:, 2]]-NV[F[:, 0]]); acc = np.zeros((key2.max()+1, 3))
for c in range(3): np.add.at(acc, key2[F[:, c]], fn)
NNn = acc[key2]; NNn /= np.maximum(np.linalg.norm(NNn, axis=1, keepdims=True), 1e-12)
Nn = Nv.copy(); Nn[moved] = NNn[moved]
# ---- split per primitive
pure = w >= 1-1e-6
body_prims = []; cb_prims = []; cb_verts = []; clipped = {}
for k, p in enumerate(prims):
    A = p['attributes']; Fk = FF[k]; o = off[k]; sel = slice(o, off[k+1])
    mv = moved[sel]
    if not mv.any(): body_prims.append(p); continue
    tb = ~pure[sel][Fk].any(1)
    Fb, Fm = Fk[tb], Fk[~tb]
    Pk = PP[k].astype('<f4'); lo, hi = Pk.min(0), Pk.max(0)
    Pn = NV[sel].astype('<f4'); Pn[~mv] = Pk[~mv]
    if len(Fb):
        Pb = Pk.copy(); ref = np.unique(Fb); Pb[ref] = Pn[ref]
        pa = A['POSITION']
        if k in GROW:
            clipped[k] = 'grown'; g.put(pa, Pb)
        else:
            clipped[k] = int(((Pb < lo) | (Pb > hi)).any(1).sum()); Pb = np.clip(Pb, lo, hi)
            mn, mx = g.J['accessors'][pa]['min'], g.J['accessors'][pa]['max']
            g.put(pa, Pb); g.J['accessors'][pa]['min'], g.J['accessors'][pa]['max'] = mn, mx
        g.put(A['NORMAL'], Nn[sel].astype('<f4'))
        Jk = J4[sel].copy(); Wk = W4[sel].copy()
        g.put(A['JOINTS_0'], Jk.astype(xcc_glb.CT[g.J['accessors'][A['JOINTS_0']]['componentType']]))
        g.put(A['WEIGHTS_0'], Wk.astype('<f4'))
        ia = p['indices']; g.J['accessors'][ia]['count'] = int(Fb.size)
        g.put(ia, Fb.reshape(-1, 1).astype(np.dtype(xcc_glb.CT[g.J['accessors'][ia]['componentType']])))
        body_prims.append(p)
    if len(Fm):
        cb_prims.append((k, Fm))
g.J['meshes'][0]['primitives'] = body_prims
# CharlieBody: one shared vertex set = union of the moved primitives' verts used by CharlieBody triangles
cbF, cbV, cbN, cbJ, cbW, cbUV, cbUVS, mats = [], [], [], [], [], [], {}, []; cbVo = []; cbPu = []
base = 0; uvnames = ['TEXCOORD_1', 'TEXCOORD_2', 'TEXCOORD_3', 'TEXCOORD_4']
for (k, Fm) in cb_prims:
    o = off[k]; A = prims[k]['attributes']; u = np.unique(Fm); remap = -np.ones(len(PP[k]), int); remap[u] = np.arange(len(u))
    cbV.append(NV[o+u]); cbN.append(Nn[o+u]); cbJ.append(J4[o+u]); cbW.append(W4[o+u]); cbVo.append(V[o+u]); cbPu.append(pure[o+u])
    cbUV.append(g.get(A['TEXCOORD_0'])[u])
    for nm in uvnames:
        cbUVS.setdefault(nm, []).append(g.get(A[nm])[u] if nm in A else np.zeros((len(u), 2)))
    cbF.append((remap[Fm]+base, prims[k]['material'])); base += len(u)
CB = dict(name='CharlieBody', V=np.vstack(cbV), N=np.vstack(cbN), J=np.vstack(cbJ), W=np.vstack(cbW), UV=np.vstack(cbUV),
          UVS={nm: np.vstack(v) for nm, v in cbUVS.items()}, prims=cbF)
UVRES = None
if P['uvres'] == 2:   # neck texture BAKE (see dock/neckbake.py)
    sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/dock'); import neckbake
    CB, BAKE_PNG, UVRES = neckbake.bake(g, prims, PP, FF, off, V, NV, F, CB, np.vstack(cbVo), P, uvnames, OUT, purev=np.concatenate(cbPu))
elif P['uvres']:   # neck texture resample (Jade 12-07 docking): CharlieBody neck verts take the ORIGINAL surface's material + all UV sets
    # at the same height and angle around the neck axis (cylindrical lookup), so the head's neck paint continues undistorted
    import trimesh
    sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/dock'); from necklib import neck_loop
    allUV = {nm: [g.get(prims[k]['attributes'][nm]) if nm in prims[k]['attributes'] else np.zeros((len(PP[k]), 2)) for k in range(len(prims))]
             for nm in ['TEXCOORD_0']+uvnames}
    pmat = [prims[k]['material'] for k in range(len(prims))]
    Vo = np.vstack(PP); Fo = np.vstack([FF[k]+off[k] for k in range(len(prims))]); fprim = np.concatenate([np.full(len(FF[k]), k) for k in range(len(prims))])
    keep_o = np.array([pmat[k] in [m for m in pmat] for k in fprim])
    to = trimesh.Trimesh(Vo, Fo, process=False)
    V0 = CB['V']; Fall = [f for f, _ in CB['prims']]; Mall = [m for _, m in CB['prims']]
    FC = np.vstack(Fall); MC = np.concatenate([np.full(len(f), m) for f, m in zip(Fall, Mall)])
    hi = P['hc']+0.012 if P['dock'] else P['z1']+0.012
    # region verts
    rv = (V0[:, 1] > P['uv_lo']) & (V0[:, 1] < hi) & (np.abs(V0[:, 0]) < P['uv_x'])
    Fcb_new = np.vstack(Fall); allF = np.vstack([FF[k]+off[k] for k in range(len(prims))])
    # neck centres (z) per height for the new surface (CB + Body moved) and the original
    def cz_of(VV, FFF, y):
        try: return neck_loop(VV, FFF, y, xmax=0.09)['c'][2]
        except Exception: return np.nan
    ys = np.arange(P['uv_lo']-0.005, hi+0.006, 0.005)
    czn = np.array([cz_of(NV, F, y) for y in ys]); czo = np.array([cz_of(V, F, y) for y in ys])
    ok = ~np.isnan(czn) & ~np.isnan(czo); czn = np.interp(ys, ys[ok], czn[ok]); czo = np.interp(ys, ys[ok], czo[ok])
    X = V0[rv]; th = np.arctan2(X[:, 0], X[:, 2]-np.interp(X[:, 1], ys, czn))
    org = np.c_[np.zeros(len(X)), X[:, 1], np.interp(X[:, 1], ys, czo)]; dirs = np.c_[np.sin(th), np.zeros(len(X)), np.cos(th)]
    loc, ri, ti = to.ray.intersects_location(org, dirs, multiple_hits=True)
    far = np.full(len(X), -1.0); hitp = np.zeros((len(X), 3)); hitf = -np.ones(len(X), int)
    dd = np.linalg.norm(loc-org[ri], axis=1)
    for a, b, c, d in zip(ri, ti, loc, dd):
        if d > far[a]: far[a] = d; hitf[a] = b; hitp[a] = c
    good = hitf >= 0
    vprim = -np.ones(len(V0), int); vhit = np.zeros((len(V0), 3)); idx = np.flatnonzero(rv)
    vprim[idx[good]] = fprim[hitf[good]]; vhit[idx[good]] = hitp[good]
    # triangle materials: majority of the source prims of its region verts
    reg_t = (vprim[FC] >= 0).all(1)
    tprim = np.array([np.bincount(vprim[t]).argmax() if r else -1 for t, r in zip(FC, reg_t)])
    # rebuild: non-region tris keep their verts; region tris use per-(vert, prim) duplicates with UVs from that prim
    subm = {}
    def uv_at(k, pts):
        if k not in subm: subm[k] = trimesh.Trimesh(PP[k], FF[k], process=False)
        cp, dist, tid = trimesh.proximity.closest_point(subm[k], pts)
        T3 = PP[k][FF[k][tid]]; bc = trimesh.triangles.points_to_barycentric(T3, cp)
        return {nm: np.einsum('nk,nkj->nj', bc, allUV[nm][k][FF[k][tid]]) for nm in allUV}, dist
    newV = [CB['V']]; newN = [CB['N']]; newJ = [CB['J']]; newW = [CB['W']]; newUV = [CB['UV']]; newUVS = {nm: [CB['UVS'][nm]] for nm in uvnames}
    nb = len(CB['V']); prim_tris = {}; maxd = 0.0
    for t in np.flatnonzero(~reg_t): prim_tris.setdefault(MC[t], []).append(FC[t])
    for k in np.unique(tprim[reg_t]):
        tt = np.flatnonzero(reg_t & (tprim == k)); vs = np.unique(FC[tt]); rm = {v: nb+i for i, v in enumerate(vs)}
        uvs, dist = uv_at(k, vhit[vs]); maxd = max(maxd, float(dist.max()))
        newV.append(CB['V'][vs]); newN.append(CB['N'][vs]); newJ.append(CB['J'][vs]); newW.append(CB['W'][vs])
        newUV.append(uvs['TEXCOORD_0'])
        for nm in uvnames: newUVS[nm].append(uvs[nm])
        for t in tt: prim_tris.setdefault(prims[k]['material'], []).append(np.array([rm[v] for v in FC[t]]))
        nb += len(vs)
    CB = dict(name='CharlieBody', V=np.vstack(newV), N=np.vstack(newN), J=np.vstack(newJ), W=np.vstack(newW), UV=np.vstack(newUV),
              UVS={nm: np.vstack(v) for nm, v in newUVS.items()}, prims=[(np.array(f), m) for m, f in prim_tris.items()])
    UVRES = dict(region_verts=int(rv.sum()), hit=int(good.sum()), region_tris=int(reg_t.sum()), max_proj_mm=round(maxd*1000, 2),
                 mats={g.J['materials'][m]['name']: int(((tprim == k) & reg_t).sum()) for k, m in ((k, prims[k]['material']) for k in np.unique(tprim[reg_t]))})
    print('UVRES', json.dumps(UVRES))
# ---- skeleton: move body joints to the rig joints; head bones keep their global rest
KEEP = {'Neck', 'Head', 'LeftEye', 'RightEye', 'HeadTop_End'}
Gm = xs.node_globals(g.J); N = g.J['nodes']; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
newG = {i: Gm[i].copy() for i in Gm}
for kk, j in enumerate(sk['joints']):
    n = jn[kk]
    if n in KEEP or n not in rn: continue
    newG[j][:3, 3] = RHs[rn.index(n)]
for j in sk['joints']:
    if np.array_equal(newG[j], Gm[j]) and (j not in par or np.array_equal(newG[par[j]], Gm[par[j]])): continue
    L = (np.linalg.inv(newG[par[j]]) @ newG[j]) if j in par else newG[j]
    N[j]['translation'] = [float(x) for x in L[:3, 3]]
    assert np.allclose(L[:3, :3], (np.linalg.inv(Gm[par[j]]) @ Gm[j])[:3, :3] if j in par else Gm[j][:3, :3], atol=1e-5)
ibm_a = sk['inverseBindMatrices']; IB = g.get(ibm_a).reshape(-1, 4, 4)
assert np.allclose(IB[jn.index('Head')].T, np.linalg.inv(Gm[sk['joints'][jn.index('Head')]]), atol=1e-4)
IBn = np.array([np.linalg.inv(newG[j]).T for j in sk['joints']])
same = [kk for kk, j in enumerate(sk['joints']) if np.array_equal(newG[j], Gm[j])]
IBn[same] = IB[same]
g.put(ibm_a, IBn.reshape(-1, 16).astype('<f4'))
g.save(OUT)
ga.append(OUT, OUT, [CB], images=([('xcc_neckbake', BAKE_PNG)] if P['uvres'] == 2 else ()))
# ---- report
JG = {jn[kk]: newG[j][:3, 3] for kk, j in enumerate(sk['joints'])}
rep = dict(radial=RADIAL, dock=DOCK, uvres=UVRES, folds_before_untangle=nfold0, folds_after=nfold1, untangle_iters=it, params=P, shift=np.round(sh, 4).tolist(), feet_y=float(Ms[:, 1].min()), mapped=int(inb.sum()), moved=int(moved.sum()),
           body_prims_kept=len(body_prims), charliebody_tris=int(sum(len(f) for f, _ in cbF)), clipped_verts=clipped,
           ymax_moved=float(y[moved].max()), joints={n: np.round(JG[n], 4).tolist() for n in ('Hips', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'LeftArm', 'RightArm', 'LeftUpLeg', 'LeftFoot')},
           arm_joint_spacing=float(JG['LeftArm'][0]-JG['RightArm'][0]))
json.dump(rep, open(OUT.replace('.glb', '_rigbody.json'), 'w'), indent=1); print('RIGBODY', json.dumps(rep)[:1200])
