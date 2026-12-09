"""Write phys/in.json (head trimesh, hair trimesh, pencil vertex sets at their placed pose) and run phys/pencil_check.mjs (Rapier)."""
import sys, json, subprocess, numpy as np
sys.path.insert(0, '.'); from lib3d import *
hp = sys.argv[1]; h = np.load(hp); P = np.load('out/pencils.npz')
g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); keep = BV[BF][:, :, 1].min(1) > 1.25; F = BF[keep]; u = np.unique(F); r = -np.ones(len(BV), int); r[u] = np.arange(len(u))
pen = {c: np.vstack([P[k] for k in P.files if k.startswith(c + '/') and k.endswith('/V')]).round(5).tolist() for c in ('pink', 'blue')}
json.dump(dict(head=dict(V=BV[u].round(5).tolist(), F=r[F].tolist()), hair=dict(V=h['V'].round(5).tolist(), F=h['F'].tolist()), pencils=pen), open('phys/in.json', 'w'))
o = subprocess.run(['node', 'phys/pencil_check.mjs', 'phys/in.json', 'phys/out.json'], check=True, capture_output=True, text=True); print(o.stdout[-2000:], o.stderr[-2000:])
