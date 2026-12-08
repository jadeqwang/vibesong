"""Boot shaft skin weights from the shin (xcc28+): fitboot weights come from the toigo proxy (mostly Foot), so any Foot rotation in
a shot (stance fix) slid the shaft through the jeans hem (blue patches / shaft poking out at the heel). Boot verts higher than
Y0 above the sole take IDW weights of the nearest CharlieBody verts (rest; shin -> Leg), ramped over RAMP.
usage: bootw.py IN.npz BODY.glb OUT.npz [Y0=0.05] [RAMP=0.04] [K=16]"""
import sys, numpy as np
sys.path.insert(0, '.')
import glbpose as g
from scipy.spatial import cKDTree
src, glb, dst = sys.argv[1:4]; Y0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.05; RAMP = float(sys.argv[5]) if len(sys.argv) > 5 else 0.04
K = int(sys.argv[6]) if len(sys.argv) > 6 else 16
D = g.load(glb, meshes=['CharlieBody']); p = D['meshes']['CharlieBody'][0]; NJ = len(D['jnames']); BV = p['V']
dense = np.zeros((len(BV), NJ)); np.add.at(dense, (np.repeat(np.arange(len(BV)), 4), p['J'].ravel()), p['W'].ravel())
used = np.unique(np.vstack([q['F'] for q in D['meshes']['CharlieBody']])); t = cKDTree(BV[used])
Z = dict(np.load(src)); V = Z['boots_work/V']; W = Z['boots_work/Wdense'].astype(np.float64)
a = np.zeros(len(V))
for sd in (-1, 1):
    m = np.sign(V[:, 0]) == sd; a[m] = np.clip((V[m, 1] - V[m, 1].min() - Y0)/RAMP, 0, 1)
d, i = t.query(V, k=K); i = used[i]; w = 1/np.maximum(d, 1e-4)**2; w /= w.sum(1, keepdims=True)
Wi = np.einsum('nk,nkj->nj', w, dense[i]); Wn = (1-a[:, None])*W + a[:, None]*Wi; Wn /= Wn.sum(1, keepdims=True)
Z['boots_work/Wdense'] = Wn.astype(Z['boots_work/Wdense'].dtype); np.savez(dst, **Z)
print('BOOTW verts blended', int((a > 0).sum()), 'of', len(V), '->', dst)
