# Adapter: Fable's xmn* maxbody npz (MaxBody = MPFB base topology: V, F, base_idx (MH base index, -1 = new strip verts), J, W)
# -> the fields male/xmc_tbody.py reads (idx = glb Body vertex indices, V = their rest positions (Blender frame), J/W = their skin).
# Every glb Body vertex whose MH base index appears in MaxBody takes that MaxBody vertex (UV-seam duplicates all get it).
# usage: xmn_adapt.py BUILD.glb XMN_maxbody.npz OUT_adapt.npz
import sys, numpy as np
from scipy.spatial import cKDTree
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
sys.path.insert(0, f'{D}/torso/tools'); from xmc_glb import GLB
BUILD, MB, OUT = sys.argv[1:4]; R24 = '/home/jade/Documents/vibesong/work/max_r1/build/r24x1.glb'
Z = np.load(MB, allow_pickle=True); b = Z['base_idx']
Bv = np.load(R24.replace('.glb', '_base.npz'))['Body/V'].astype(float)
g = GLB(R24); P24 = g.get(g.J['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(float)
dm, im = cKDTree(Bv).query(P24); okv = (im < 13380) & (dm < 5e-4)            # glb vertex -> MH base index
first = {}
for k, bi in enumerate(b):
    if bi >= 0 and bi not in first: first[int(bi)] = k
idx = np.array([v for v in range(len(P24)) if okv[v] and int(im[v]) in first]); src = np.array([first[int(im[v])] for v in idx])
np.savez(OUT, idx=idx, V=Z['V'][src], J=Z['J'][src], W=Z['W'][src], glb2base=np.where(okv, im, -1), base_idx=b, F=Z['F'])
print('XMN_ADAPT glb verts mapped', len(idx), 'of', len(P24), '; MaxBody verts used', len(np.unique(src)), 'of', len(b), '(new strip', int((b < 0).sum()), ')')
