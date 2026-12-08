"""Sleeve skin weights from the arm (xcc_mb*): tee sleeve verts take IDW weights of the nearest CharlieBody verts (rest), so the
sleeve follows Max's arm when the arms come down (the mhclo-bound weights left the inner sleeve on the spine and the arm poked
through the hem = ragged sleeve ends). Blend ramps in from |x|=X0 to X0+RAMP. usage: sleevew.py IN.npz BODY.glb OUT.npz [X0=0.15] [RAMP=0.04] [K=8 (0 = closest-point barycentric)] [ARMW=0] [YTOP=off]"""
import sys, numpy as np
sys.path.insert(0, '.')
import glbpose as g
from scipy.spatial import cKDTree
src, glb, dst = sys.argv[1:4]
X0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.15; RAMP = float(sys.argv[5]) if len(sys.argv) > 5 else 0.04
K = int(sys.argv[6]) if len(sys.argv) > 6 else 8
D = g.load(glb, meshes=['CharlieBody']); p = D['meshes']['CharlieBody'][0]; NJ = len(D['jnames'])
BV = p['V']; dense = np.zeros((len(BV), NJ)); np.add.at(dense, (np.repeat(np.arange(len(BV)), 4), p['J'].ravel()), p['W'].ravel())
used = np.unique(np.vstack([q['F'] for q in D['meshes']['CharlieBody']]))
ARMW = float(sys.argv[7]) if len(sys.argv) > 7 else 0.0   # >0: only body verts with >= ARMW weight on the arm chain (no torso side)
if ARMW > 0:
    arm = [k for k, n in enumerate(D['jnames']) if any(s in n for s in ('Arm', 'Hand'))]
    used = used[dense[used][:, arm].sum(1) >= ARMW]
t = cKDTree(BV[used])
Z = dict(np.load(src)); V = Z['suit04_tee/V']; W = Z['suit04_tee/Wdense'].astype(np.float64)
a = np.clip((np.abs(V[:, 0]) - X0)/RAMP, 0, 1) * (V[:, 1] > 1.0)
YTOP = float(sys.argv[8]) if len(sys.argv) > 8 else 9.0   # xcc22+: shoulder tops too (mhclo Arm weights sank the tee into the trapezius)
a = np.maximum(a, np.clip((V[:, 1] - YTOP)/RAMP, 0, 1))
if K > 0:
    d, i = t.query(V, k=K); i = used[i]; w = 1/np.maximum(d, 1e-4)**2; w /= w.sum(1, keepdims=True)
    Wi = np.einsum('nk,nkj->nj', w, dense[i])
else:   # K=0: barycentric weights of the closest point on the body surface (follows the skin exactly)
    import trimesh
    BF = np.vstack([q['F'] for q in D['meshes']['CharlieBody']]); BF = np.unique(np.sort(BF, 1), axis=0)
    M = trimesh.Trimesh(BV, BF, process=False); need = np.nonzero(np.clip((np.abs(V[:, 0]) - X0)/RAMP, 0, 1)*(V[:, 1] > 1.0) + (V[:, 1] > (float(sys.argv[8]) if len(sys.argv) > 8 else 9.0)) > 0)[0]
    Wi = np.zeros((len(V), NJ)); cp, _, tri = trimesh.proximity.closest_point(M, V[need])
    bc = trimesh.triangles.points_to_barycentric(BV[BF[tri]], cp); bc = np.clip(bc, 0, None); bc /= bc.sum(1, keepdims=True)
    Wi[need] = np.einsum('nk,nkj->nj', bc, dense[BF[tri]])
Wn = (1-a[:, None])*W + a[:, None]*Wi; Wn /= Wn.sum(1, keepdims=True)
Z['suit04_tee/Wdense'] = Wn.astype(Z['suit04_tee/Wdense'].dtype); np.savez(dst, **Z)
print('SLEEVEW verts blended', int((a > 0).sum()), 'full', int((a >= 1).sum()), '->', dst)
