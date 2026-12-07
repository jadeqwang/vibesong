# Transfer the MPFB-fitted suit from MakeHuman space onto Max: bind each suit vertex to the nearest MH-body triangle
# (barycentric + offset along the interpolated normal), evaluate on the fit_body Max Body (same vertex order), then
# keep >= CLEAR mm outside the candidate glb Body (torso candidate). Splits shirt / jeans by connected component.
# usage: xmc_transfer.py BODY.glb OUT.npz [src=MH.npz] [cap=none]
import sys, numpy as np, trimesh
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); from xmc_glb import GLB
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
BODY, OUT = sys.argv[1], sys.argv[2]; CLEAR = 0.004
KW = dict(a.split('=', 1) for a in sys.argv[3:])
Z = np.load(KW.get('src', f'{D}/garm/xmc_suit_mh.npz'), allow_pickle=True)
BV, BT, SV = Z['BV'], Z['BT'], Z['SV']; SF = list(Z['SF']); SUV = list(Z['SUV'])
import os; FB = np.load(os.environ.get('XMC_FB', f'{D}/torso/base/xmc_fb_clamp.npz'))['V']   # round 3c: XMC_FB = fit body of the build (xmc_tbody.py)
mh = trimesh.Trimesh(BV, BT, process=False); mx = trimesh.Trimesh(FB, BT, process=False)
# suit vertex normals (polygon fan)
stri = np.array([(f[0], f[k], f[k + 1]) for f in SF for k in range(1, len(f) - 1)])
sm = trimesh.Trimesh(SV, stri, process=False); sn = sm.vertex_normals
# nearest MH-body triangle whose normal agrees with the garment normal (else sleeve insides bind to the torso in MH's A-pose)
from scipy.spatial import cKDTree
cent = mh.triangles_center; fn = mh.face_normals; kd = cKDTree(cent)
dd, ii = kd.query(SV, k=48)
tri = np.empty(len(SV), int)
for r in range(len(SV)):
    ok = (fn[ii[r]] @ sn[r]) > 0.2
    tri[r] = ii[r][np.argmax(ok)] if ok.any() else ii[r][0]
cp = trimesh.triangles.closest_point(mh.triangles[tri], SV)
bc = trimesh.triangles.points_to_barycentric(mh.triangles[tri], cp)
nrm_mh = (mh.vertex_normals[BT[tri]] * bc[:, :, None]).sum(1); nrm_mh /= np.linalg.norm(nrm_mh, axis=1, keepdims=True)
off = ((SV - cp) * nrm_mh).sum(1)                    # signed offset along the normal
tang = (SV - cp) - off[:, None] * nrm_mh             # (small) tangential residual
P = (FB[BT[tri]] * bc[:, :, None]).sum(1)
nrm_mx = (mx.vertex_normals[BT[tri]] * bc[:, :, None]).sum(1); nrm_mx /= np.linalg.norm(nrm_mx, axis=1, keepdims=True)
X = P + off[:, None] * nrm_mx + tang
# components
e = []
for f in SF:
    for a, b in zip(f, list(f[1:]) + [f[0]]): e.append((a, b))
e = np.array(e); n = len(SV)
nc, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)
X_fb = X.copy()
comps = [(c, (lab == c).sum(), X[lab == c, 2].mean()) for c in range(nc)]
# clearance vs the glb body (Blender frame)
g = GLB(BODY); pr = g.J['meshes'][0]['primitives'][0]
Pg = g.get(pr['attributes']['POSITION']).astype(float); G = np.stack([Pg[:, 0], -Pg[:, 2], Pg[:, 1]], 1)
gb = trimesh.Trimesh(G, g.get(pr['indices']).reshape(-1, 3), process=False)
# re-anchor on the candidate glb body: same signed offset from the glb surface at the point nearest the fit_body anchor
# (normal-agreeing), so garments follow the reshaped torso instead of the old fit_body chest
kd2 = cKDTree(gb.triangles_center); fn2 = gb.face_normals
dd2, ii2 = kd2.query(P, k=32); t_an = np.empty(len(P), int)
for r in range(len(P)):
    ok = (fn2[ii2[r]] @ nrm_mx[r]) > 0.5
    t_an[r] = ii2[r][np.argmax(ok)] if ok.any() else ii2[r][0]
cpa = trimesh.triangles.closest_point(gb.triangles[t_an], P)
bca = trimesh.triangles.points_to_barycentric(gb.triangles[t_an], cpa)
na = (gb.vertex_normals[gb.faces[t_an]] * bca[:, :, None]).sum(1); na /= np.linalg.norm(na, axis=1, keepdims=True)
# ease cap (Max is drawn slimmer in depth than MH + MPFB ease): offsets above CAP shrink to 30 %
CAP = np.where(lab == np.argmax([X_fb[lab == c, 2].mean() for c in range(lab.max() + 1)]), 0.020, 0.012)
if KW.get('cap') == 'none': CAP = np.full(len(off), 1e9)
offc = np.where(off > CAP, CAP + 0.3 * (off - CAP), off)
X = cpa + offc[:, None] * na + tang
cp2, d2, t2 = trimesh.proximity.closest_point(gb, X)
inside = gb.ray.contains_points(X) if False else None
sgn = np.sign(((X - cp2) * gb.face_normals[t2]).sum(1))
sd = sgn * d2
push = np.clip(CLEAR - sd, 0, None)
X2 = X + push[:, None] * gb.face_normals[t2]
print('TRANSFER comps', [(int(c), int(k), round(float(z), 3)) for c, k, z in comps])
print('clearance before: <0 %d, <CLEAR %d of %d; max push %.4f' % ((sd < 0).sum(), (sd < CLEAR).sum(), n, push.max()))
np.savez(OUT, X=X2, X0=X, Xfb=X_fb, t_an=t_an, bca=bca, gfaces=gb.faces, lab=lab, SF=np.array(SF, dtype=object), SUV=np.array(SUV, dtype=object), sd=sd)
