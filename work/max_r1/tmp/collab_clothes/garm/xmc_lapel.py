# Open lapels (round 3c collar plan: "lapels open to the drawn V to the sternum"). T-space suit npz, BEFORE xmc_crisp (so
# the new collar is built on the opened neckline). For each front panel (UV island, front side), the top corner on the
# opening side of the fold line (from the V bottom at the centre, z_v, up to the neckline at |x| = w_n) is reflected across
# that line in the x-z plane and laid back on the panel's own chest surface (+off outward): the panel turns back on
# itself like a real open shirt front.
# usage: xmc_lapel.py IN.npz OUT.npz [z_v=1.19 w_n=0.055 off=0.003]
import sys, json, numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/garm'); from xmc_islands import islands
IN, OUT = sys.argv[1:3]; KW = dict(a.split('=', 1) for a in sys.argv[3:])
ZV, WN, OFF = float(KW.get('z_v', 1.19)), float(KW.get('w_n', 0.055)), float(KW.get('off', 0.003))
S = dict(np.load(IN, allow_pickle=True)); X = S['X'].copy(); lab = S['lab']; SF = [list(map(int, f)) for f in S['SF']]; SUV = [np.array(u, float) for u in S['SUV']]
shirt = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)]))
isl = islands(SF, SUV, lab)
cen = {i: np.mean([X[SF[f]].mean(0) for f in np.flatnonzero(isl == i)], 0) for i in np.unique(isl) if i < 100}
collar = {i for i in cen if cen[i][2] > 1.29 and abs(cen[i][0]) < 0.05}
fronts = [i for i in cen if i not in collar and abs(cen[i][0]) < 0.2 and cen[i][1] < -0.02 and (isl == i).sum() > 50]
info = {}; LM = np.zeros(len(X), bool)
for I in fronts:
    vs = np.unique([v for fi in np.flatnonzero(isl == I) for v in SF[fi]]); sg = 1 if cen[I][0] > 0 else -1
    zN = X[vs[np.abs(X[vs, 0]) < 0.06], 2].max()
    p0 = np.array([sg * 0.004, ZV]); p1 = np.array([sg * WN, zN + 0.01]); d = (p1 - p0) / np.linalg.norm(p1 - p0); nrm = np.array([-d[1], d[0]])
    if nrm @ np.array([-sg, 0]) < 0: nrm = -nrm                 # nrm points to the opening (centre) side
    q = X[vs][:, [0, 2]] - p0; side = q @ nrm
    reg = vs[(side > 0) & (X[vs, 2] > ZV - 0.01)]
    rest = np.setdiff1d(vs, reg); rest = rest[X[rest, 2] > ZV - 0.08]
    q = X[reg][:, [0, 2]] - p0; s_ = q @ nrm
    newxz = X[reg][:, [0, 2]] - 2 * s_[:, None] * nrm[None]
    kd = cKDTree(X[rest][:, [0, 2]]); dd, ii = kd.query(newxz, k=4); w = 1 / np.maximum(dd, 1e-4); w /= w.sum(1, keepdims=True)
    ynew = (X[rest][ii, 1] * w).sum(1) - OFF                     # front is -y: outward = more negative
    X[reg, 0] = newxz[:, 0]; X[reg, 2] = newxz[:, 1]; X[reg, 1] = ynew; LM[reg] = True
    info[int(I)] = dict(side=sg, folded=int(len(reg)), zN=round(float(zN), 3))
S['X'] = X; S['lapel_mask'] = LM; S['lapel_params'] = json.dumps(dict(z_v=ZV, w_n=WN, off=OFF))
np.savez(OUT, **S); print('LAPEL', info)
