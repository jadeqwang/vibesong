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
P = dict(z0=1.28, z1=1.33, ra0=1.33, ra1=1.36, dx=0.0, dy=0.0, dz=0.0, smooth=80.0, lat=1.0, grow='', untangle=60.0)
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
cbF, cbV, cbN, cbJ, cbW, cbUV, cbUVS, mats = [], [], [], [], [], [], {}, []
base = 0; uvnames = ['TEXCOORD_1', 'TEXCOORD_2', 'TEXCOORD_3', 'TEXCOORD_4']
for (k, Fm) in cb_prims:
    o = off[k]; A = prims[k]['attributes']; u = np.unique(Fm); remap = -np.ones(len(PP[k]), int); remap[u] = np.arange(len(u))
    cbV.append(NV[o+u]); cbN.append(Nn[o+u]); cbJ.append(J4[o+u]); cbW.append(W4[o+u])
    cbUV.append(g.get(A['TEXCOORD_0'])[u])
    for nm in uvnames:
        cbUVS.setdefault(nm, []).append(g.get(A[nm])[u] if nm in A else np.zeros((len(u), 2)))
    cbF.append((remap[Fm]+base, prims[k]['material'])); base += len(u)
CB = dict(name='CharlieBody', V=np.vstack(cbV), N=np.vstack(cbN), J=np.vstack(cbJ), W=np.vstack(cbW), UV=np.vstack(cbUV),
          UVS={nm: np.vstack(v) for nm, v in cbUVS.items()}, prims=cbF)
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
ga.append(OUT, OUT, [CB])
# ---- report
JG = {jn[kk]: newG[j][:3, 3] for kk, j in enumerate(sk['joints'])}
rep = dict(folds_before_untangle=nfold0, folds_after=nfold1, untangle_iters=it, params=P, shift=np.round(sh, 4).tolist(), feet_y=float(Ms[:, 1].min()), mapped=int(inb.sum()), moved=int(moved.sum()),
           body_prims_kept=len(body_prims), charliebody_tris=int(sum(len(f) for f, _ in cbF)), clipped_verts=clipped,
           ymax_moved=float(y[moved].max()), joints={n: np.round(JG[n], 4).tolist() for n in ('Hips', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'LeftArm', 'RightArm', 'LeftUpLeg', 'LeftFoot')},
           arm_joint_spacing=float(JG['LeftArm'][0]-JG['RightArm'][0]))
json.dump(rep, open(OUT.replace('.glb', '_rigbody.json'), 'w'), indent=1); print('RIGBODY', json.dumps(rep)[:1200])
