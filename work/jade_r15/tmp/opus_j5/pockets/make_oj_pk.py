"""oj_pk: cargo-pocket tag. Replaces JadePants2 + JadeCargoWebbing vertex positions/normals and their two textures
in any GLB that carries aj12's pants and webbing (same topology, positions checked). Everything else stays byte-identical
except the appended BIN data.

usage (from WB): ../../.venv/bin/python pockets/make_oj_pk.py IN.glb OUT.glb [STEM]
  STEM defaults to pockets/oj_pk  ->  STEM_pants.npz/.png, STEM_webbing.npz/.png (made by pockets/pants_pk.py + webbing_pk.py)
"""
import sys, os, numpy as np
WB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, WB); sys.path.insert(0, WB + '/../astra_body/tools')
from splice import Splice
from scipy.spatial import cKDTree
import garm
IN, OUT = sys.argv[1:3]; STEM = sys.argv[3] if len(sys.argv) > 3 else WB + '/pockets/oj_pk'
gl = lambda X: np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1)
s = Splice(IN)
for mesh, ref, key in (('JadePants2', WB + '/garm/pants.npz', 'pants'), ('JadeCargoWebbing', WB + '/garm/webbing.npz', 'webbing')):
    R = np.load(ref); New = np.load(f'{STEM}_{key}.npz')
    assert R['V'].shape == New['V'].shape and (R['F'] == New['F']).all(), 'topology differs from aj12 ' + key
    P = s.attr(mesh, 'POSITION').astype(float)
    d, vid = cKDTree(gl(R['V'])).query(P)
    assert d.max() < 1e-5, f'{mesh} in {IN} is not aj12\'s ({d.max():.2e})'
    V = New['V'].astype(float); N = garm.vnormals(V, New['F'].astype(int))
    s.put_attr(mesh, 'POSITION', gl(V[vid]).astype('<f4'))
    s.put_attr(mesh, 'NORMAL', gl(N[vid]).astype('<f4'))
    s.replace_image(mesh + '_tex', open(f'{STEM}_{key}.png', 'rb').read())
    print(mesh, len(P), 'moved max %.4f m' % np.linalg.norm(V[vid] - R['V'][vid], axis=1).max())
s.save(OUT); print('wrote', OUT)
