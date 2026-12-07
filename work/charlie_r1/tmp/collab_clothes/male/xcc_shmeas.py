"""Shoulder/neck measures of an MPFB rig npz after the ring alignment (rest = MPFB A-pose; Blender frame, Charlie units). (xcc)
bideltoid width in head heights (hh = 0.238 m, Charlie chin 1.367 -> skull top 1.605), neck width / cranium width (Charlie skull
at y 1.52 = CRW), trapezius slope (deg) from the neck side (x 0.06) to above the shoulder joint, folded tris not checked here.
usage: xcc_shmeas.py RIG.npz [ra0 ra1]"""
import sys, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/male')
from xcc_glb import GLB
from scipy.spatial import cKDTree
HH = 0.238
R = np.load(sys.argv[1]); M = R['V'].astype(float); ra0 = float(sys.argv[2]) if len(sys.argv) > 2 else 1.33; ra1 = float(sys.argv[3]) if len(sys.argv) > 3 else 1.36
g = GLB('/home/jade/Documents/vibesong/work/charlie_r1/build/p29x1.glb')
P = np.vstack([g.get(p['attributes']['POSITION']) for p in g.J['meshes'][0]['primitives']]).astype(float)
V = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
B = np.load('/home/jade/Documents/vibesong/work/charlie_r1/build/p29x1_base.npz')['Body/V'].astype(float)
d, i = cKDTree(B).query(P); inb = (i < 13380) & (d < 5e-4)
ring = inb & (V[:, 2] > ra0) & (V[:, 2] < ra1) & (np.abs(V[:, 0]) < 0.07)
sh = (V[ring]-M[i[ring]]).mean(0); X = M+sh
names = list(R['names']); H = R['heads']+sh
CRW = np.ptp(V[(np.abs(V[:, 2]-1.52) < 0.004), 0])
za = H[names.index('LeftArm')][2]; xa = H[names.index('LeftArm')][0]
m = (X[:, 2] > za-0.09) & (X[:, 2] < za+0.03); bid = np.ptp(X[m, 0])
nw = min(np.ptp(X[(np.abs(X[:, 2]-z) < 0.004) & (np.abs(X[:, 0]) < 0.09) & (np.abs(X[:, 1]+0.0) < 0.12), 0]) for z in np.arange(1.30, 1.355, 0.01))
top = lambda x: X[(np.abs(X[:, 0]-x) < 0.006) & (X[:, 2] > 1.0) & (X[:, 2] < 1.36), 2].max()
tr = np.degrees(np.arctan2(top(0.065)-top(xa), xa-0.065))
print(sys.argv[1], 'feet z %.3f | bideltoid %.3f m = %.2f hh | neck %.3f = %.2f cranium (CRW %.3f) | trapezius %.0f deg | arm joints %.3f apart, z %.3f' % (
    X[:, 2].min(), bid, bid/HH, nw, nw/CRW, CRW, tr, 2*xa, za))
