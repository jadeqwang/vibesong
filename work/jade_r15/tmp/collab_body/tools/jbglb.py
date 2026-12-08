# shared loaders (Blender frame x right, y back, z up)
import sys, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); import xmc_glb; from xmc_glb import GLB
xmc_glb.NC['MAT4'] = 16
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/male'); import xmc_skel as xs
PIN = '/home/jade/Documents/vibesong/work/jade_r15/build/jade_r15.glb'
bl = lambda X: np.stack([X[:, 0], -X[:, 2], X[:, 1]], 1); gl = lambda X: np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1)
def mesh(g, name, prim=0):
    mi = next(i for i, m in enumerate(g.J['meshes']) if m['name'] == name); pr = g.J['meshes'][mi]['primitives'][prim]; A = pr['attributes']
    d = dict(P=g.get(A['POSITION']).astype(float), F=g.get(pr['indices']).reshape(-1, 3).astype(int))
    for k, a in (('N', 'NORMAL'), ('UV', 'TEXCOORD_0'), ('J', 'JOINTS_0'), ('W', 'WEIGHTS_0')):
        if a in A: d[k] = g.get(A[a])
    d['V'] = bl(d['P']); return d
