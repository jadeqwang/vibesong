# Shoes are rigid: map the MPFB-fitted punkduck tennis shoes (CC BY 3.0) from MH space onto Max with one similarity
# transform per foot (MH body foot verts -> fit_body Max foot verts, same topology), drop the sock pieces, then push
# >= CLEAR out of the candidate glb Body.  usage: xmc_shoes.py BODY.glb OUT.npz [drop_z=0.12]
import sys, numpy as np, trimesh
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); from xmc_glb import GLB
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
BODY, OUT = sys.argv[1], sys.argv[2]; KW = dict(a.split('=', 1) for a in sys.argv[3:]); CLEAR = 0.002
Z = np.load(f'{D}/garm/xmc_shoes_mh.npz', allow_pickle=True)
BV, BT, SV = Z['BV'], Z['BT'], Z['SV']; SF = [list(map(int, f)) for f in Z['SF']]; SUV = [np.array(u, float) for u in Z['SUV']]
import os; FB = np.load(os.environ.get('XMC_FB', f'{D}/torso/base/xmc_fb_clamp.npz'))['V']   # round 3c: XMC_FB = fit body of the build (xmc_tbody.py)
def sim(A, B):   # Umeyama similarity A->B
    ma, mb = A.mean(0), B.mean(0); a, b = A - ma, B - mb
    U, S, Vt = np.linalg.svd(b.T @ a); d = np.sign(np.linalg.det(U @ Vt)); E = np.diag([1, 1, d])
    R = U @ E @ Vt; s = (S * np.diag(E)).sum() / (a ** 2).sum(); return s, R, mb - s * R @ ma
X = SV.copy(); info = {}
for sg, nm in ((1, 'L'), (-1, 'R')):
    fm = (BV[:, 2] < float(KW.get('fz', 0.08))) & (np.sign(BV[:, 0]) == sg)
    s, R, t = sim(BV[fm], FB[fm]); sm = np.sign(SV[:, 0]) == sg
    ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); info[nm + '_axis'] = (ax / (np.linalg.norm(ax) + 1e-12)).round(2).tolist()
    X[sm] = s * SV[sm] @ R.T + t
    info[nm] = dict(scale=round(float(s), 4), rot_deg=round(float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))), 2), foot_verts=int(fm.sum()),
                    fit_rms_mm=round(float(np.sqrt((((s * BV[fm] @ R.T + t) - FB[fm]) ** 2).sum(1).mean()) * 1000), 1))
# round 2: drawing check (side view: shoe 147 px at 545 px/m = 0.27 m vs 0.235 m; sole ~4.5 cm incl. foxing):
# lengthen about the heel, widen a little, thicken the sole downward (the shoe raises the figure; root offset = sole)
LS, WS, SOLE = float(KW.get('len_s', 1.0)), float(KW.get('wid_s', 1.0)), float(KW.get('sole', 0.0))
for sg in (1, -1):
    sm = np.sign(X[:, 0]) == sg
    heel = X[sm, 1].max(); cxm = X[sm, 0].mean(); zmin = X[sm, 2].min()
    X[sm, 1] = heel + (X[sm, 1] - heel) * LS; X[sm, 0] = cxm + (X[sm, 0] - cxm) * WS
    hz = X[sm, 2] - zmin; X[np.flatnonzero(sm), 2] -= SOLE * np.clip(1 - hz / 0.014, 0, 1)
info.update(len_s=LS, wid_s=WS, sole_mm=SOLE * 1000)
# components; drop the sock (the tall pieces)
e = np.array([(a, b) for f in SF for a, b in zip(f, f[1:] + f[:1])]); n = len(SV)
nc, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)
drop = [c for c in range(nc) if SV[lab == c, 2].max() > float(KW.get('drop_z', 0.12))]
keepf = [i for i, f in enumerate(SF) if lab[f[0]] not in drop]
# clearance against the glb body
g = GLB(BODY); pr = g.J['meshes'][0]['primitives'][0]
Pg = g.get(pr['attributes']['POSITION']).astype(float); G = np.stack([Pg[:, 0], -Pg[:, 2], Pg[:, 1]], 1)
gb = trimesh.Trimesh(G, g.get(pr['indices']).reshape(-1, 3), process=False)
cp, d, t = trimesh.proximity.closest_point(gb, X); sd = np.sign(((X - cp) * gb.face_normals[t]).sum(1)) * d
kept = np.zeros(n, bool); kept[np.unique([v for i in keepf for v in SF[i]])] = True
low = (X[:, 2] < 0.2) & kept; pen = low & (sd < CLEAR)
info.update(dropped=[(int(c), int((lab == c).sum())) for c in drop], faces=len(keepf), body_inside_shoe_before_push=int(pen.sum()))
# local push: shoe verts inside / too close to the body move out along the body normal; the displacement is then
# spread to neighbours (max-diffusion with falloff) so the shoe surface stays smooth
from scipy.sparse import csr_matrix
A = csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)); A = ((A + A.T) > 0).astype(float)
for it in range(4):
    cp, d, t = trimesh.proximity.closest_point(gb, X); sd = np.sign(((X - cp) * gb.face_normals[t]).sum(1)) * d
    need = np.where(low, np.clip(CLEAR - sd, 0, None), 0)
    if need.max() <= 1e-4: break
    nv = gb.face_normals[t]; Dv = need[:, None] * nv
    W = need.copy()
    for k in range(int(KW.get('spread', 3))):
        nb = A @ W / np.maximum(A.sum(1).A1, 1); W = np.maximum(W, 0.6 * nb)
        nbD = A @ Dv / np.maximum(A.sum(1).A1, 1)[:, None]
        sel = need == 0; Dv[sel] = np.where((np.linalg.norm(nbD[sel], axis=1) * 0.6 > np.linalg.norm(Dv[sel], axis=1))[:, None], 0.6 * nbD[sel], Dv[sel])
    X = X + Dv * low[:, None]
    info['push_it%d_mm' % it] = round(float(need.max() * 1000), 1)
cp, d, t = trimesh.proximity.closest_point(gb, X); sd2 = np.sign(((X - cp) * gb.face_normals[t]).sum(1)) * d
info['inside_after'] = int(((sd2 < 0) & low).sum()); info['sole_z_min'] = round(float(X[:, 2].min()), 4)
print('SHOES', info)
np.savez(OUT, X=X, lab=lab, SF=np.array([SF[i] for i in keepf], dtype=object), SUV=np.array([SUV[i] for i in keepf], dtype=object), keep=np.array(keepf))
