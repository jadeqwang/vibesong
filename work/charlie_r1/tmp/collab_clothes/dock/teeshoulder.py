"""Extra tee clearance over the shoulder tops (xcc22+). When the arms come down from the bind A-pose the trapezius skin beside the
neck rises ~1 cm relative to the tee (skin weights on the Arm bones), so the Charlie_Charcoal_XccNeck proxy poked through the tee
as dark patches beside the collar. Tee verts over the shoulder tops (|x| X0..X1, y > Y0) are pushed out along the body normal to
clearance CL (rest), feathered at the region edges. usage: teeshoulder.py IN.npz BODY.glb OUT.npz [CL=0.012] [X0=0.06] [X1=0.16] [Y0=1.27]"""
import sys, numpy as np
sys.path.insert(0, '.')
import glbpose as g
from scipy.spatial import cKDTree
src, glb, dst = sys.argv[1:4]; a_ = [float(x) for x in sys.argv[4:]] + [None]*4
CL = a_[0] or 0.012; X0 = a_[1] or 0.06; X1 = a_[2] or 0.16; Y0 = a_[3] or 1.27
D = g.load(glb, meshes=['CharlieBody']); P = D['meshes']['CharlieBody']; BV = P[0]['V']
BF = np.vstack([q['F'] for q in P]); n = np.cross(BV[BF[:, 1]]-BV[BF[:, 0]], BV[BF[:, 2]]-BV[BF[:, 0]]); BN = np.zeros_like(BV)
for k in range(3): np.add.at(BN, BF[:, k], n)
BN /= np.linalg.norm(BN, axis=1, keepdims=True)+1e-12; used = np.unique(BF); t = cKDTree(BV[used])
Z = dict(np.load(src)); V = Z['suit04_tee/V'].copy()
ax = np.abs(V[:, 0]); w = np.clip((ax-X0)/0.02, 0, 1)*np.clip((X1-ax)/0.03, 0, 1)*np.clip((V[:, 1]-Y0)/0.03, 0, 1)
moved = 0; mx = 0
for it in range(4):
    d, i = t.query(V); i = used[i]; s = np.einsum('ij,ij->i', V-BV[i], BN[i]); need = (CL*w - s)
    m = (w > 0) & (need > 0) & (d < 0.04); V[m] += need[m, None]*BN[i[m]]
    if it == 0: moved = int(m.sum()); mx = float(need[m].max()) if m.any() else 0
Z['suit04_tee/V'] = V.astype(Z['suit04_tee/V'].dtype); np.savez(dst, **Z)
print('TEESHOULDER verts pushed', moved, 'max %.1f mm' % (mx*1000), 'CL', CL, '->', dst)
