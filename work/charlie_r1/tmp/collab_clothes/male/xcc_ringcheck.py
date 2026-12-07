"""Where would the MPFB body's feet land if its upper-neck ring is aligned to Charlie's (scale 1)? (xcc)
usage: xcc_ringcheck.py RIG.npz [ra0=1.35 ra1=1.38]"""
import sys, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/male')
from xcc_glb import GLB
from scipy.spatial import cKDTree
R = np.load(sys.argv[1]); M = R['V']; ra0 = float(sys.argv[2]) if len(sys.argv) > 2 else 1.35; ra1 = float(sys.argv[3]) if len(sys.argv) > 3 else 1.38
g = GLB('/home/jade/Documents/vibesong/work/charlie_r1/build/p29x1.glb')
P = np.vstack([g.get(p['attributes']['POSITION']) for p in g.J['meshes'][0]['primitives']]).astype(float)
V = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
B = np.load('/home/jade/Documents/vibesong/work/charlie_r1/build/p29x1_base.npz')['Body/V'].astype(float)
d, i = cKDTree(B).query(P); inb = (i < 13380) & (d < 5e-4)
ring = inb & (V[:, 2] > ra0) & (V[:, 2] < ra1) & (np.abs(V[:, 0]) < 0.07)
bi = i[ring]; sh = (V[ring]-M[bi]).mean(0)
print('ring verts', int(ring.sum()), 'shift (x,y,z) cm', np.round(sh*100, 1), '-> MPFB feet at z %.3f (want 0.008); MPFB height %.3f' % (M[:, 2].min()+sh[2], np.ptp(M[:, 2])))
names = list(R['names']); H = R['heads']
print('MPFB joints after shift: Neck %.3f LeftArm x %.3f z %.3f (Charlie old arm z 1.274)' % (H[names.index('Neck')][2]+sh[2], H[names.index('LeftArm')][0]+sh[0], H[names.index('LeftArm')][2]+sh[2]))
