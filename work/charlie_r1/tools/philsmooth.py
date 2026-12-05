# Opus cover 3 2026-12-05: smooth the creased philtrum / columella-base geometry (blind-judge tell "hair-like streaks under the
# nose": with a flat texture the streaks remain = sharp geometry ridges, shaded by the paint shader). Laplacian on Body verts in a
# box under the nose, smooth falloff to the box edge; the same delta goes to every shape key (keys are absolute in Blender).
# blender -b build/SRC.blend -P tools/philsmooth.py -- OUT [x=.018] [z0=1.418] [z1=1.440] [depth=.012] [it=10] [f=.5]
import sys, bpy, numpy as np
from pathlib import Path
root = Path(__file__).resolve().parents[1]
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
X, Z0, Z1, DEP, IT, FAC = (float(o.get(k, d)) for k, d in (('x', .018), ('z0', 1.418), ('z1', 1.440), ('depth', .012), ('it', 10), ('f', .5)))
b = bpy.data.objects['Body']; me = b.data; kb = me.shape_keys.key_blocks
P = np.array([d.co[:] for d in kb['Basis'].data]); E = np.array([e.vertices[:] for e in me.edges])
slab = (np.abs(P[:, 0]) < X + .01) & (P[:, 2] > Z0 - .006) & (P[:, 2] < Z1 + .006)
front = P[slab, 1].min()
w = np.clip((X + .01 - np.abs(P[:, 0])) / .01, 0, 1) * np.clip(np.minimum(P[:, 2] - (Z0 - .006), (Z1 + .006) - P[:, 2]) / .006, 0, 1) \
    * np.clip((front + DEP + .006 - P[:, 1]) / .006, 0, 1)
w[~slab] = 0
print('philsmooth verts', int((w > 0).sum()), 'front y', round(front, 4), flush=True)
nb = [[] for _ in range(len(P))]
for a_, c_ in E: nb[a_].append(c_); nb[c_].append(a_)
idx = np.where(w > 0)[0]; Q = P.copy()
for _ in range(int(IT)):
    avg = np.array([Q[nb[i]].mean(0) if nb[i] else Q[i] for i in idx])
    Q[idx] += (avg - Q[idx]) * (FAC * w[idx])[:, None]
D = Q - P
print('max move mm', round(float(np.linalg.norm(D, axis=1).max() * 1000), 2), flush=True)
for k in kb:
    C = np.array([d.co[:] for d in k.data]) + D
    k.data.foreach_set('co', C.astype('f').ravel())
me.vertices.foreach_set('co', Q.astype('f').ravel()); me.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
