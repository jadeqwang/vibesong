# Opus cover 3 2026-12-05: Laplacian-smooth Body's existing CUSTOM normal field inside a height band (seams in the custom normals
# show as thin lines with any texture, e.g. down the neck sides / along the jaw). Verts do not move. Corner normals outside the band
# are kept exactly.  blender -b build/SRC.blend -P tools/normsmooth.py -- OUT [z0=1.30] [z1=1.41] [fade=.01] [it=12] [ymin=-1]
import sys, bpy, numpy as np
from pathlib import Path
root = Path(__file__).resolve().parents[1]
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
Z0, Z1, FD, IT, YMIN = (float(o.get(k, d)) for k, d in (('z0', 1.30), ('z1', 1.41), ('fade', .01), ('it', 12), ('ymin', -1)))
b = bpy.data.objects['Body']; me = b.data
P = np.array([v.co[:] for v in me.vertices]); nv = len(P)
cn = np.array([c.vector[:] for c in me.corner_normals]); lv = np.array([l.vertex_index for l in me.loops])
old = np.zeros((nv, 3)); np.add.at(old, lv, cn); old /= np.maximum(np.linalg.norm(old, axis=1, keepdims=True), 1e-9)
E = np.array([e.vertices[:] for e in me.edges]); nb = [[] for _ in range(nv)]
for a_, c_ in E: nb[a_].append(c_); nb[c_].append(a_)
w = np.clip(np.minimum(P[:, 2] - Z0, Z1 - P[:, 2]) / FD, 0, 1) * (P[:, 1] > YMIN)
idx = np.where(w > 0)[0]; S = old.copy()
for _ in range(int(IT)):
    S[idx] = np.array([S[[i] + nb[i]].mean(0) for i in idx]); S[idx] /= np.linalg.norm(S[idx], axis=1, keepdims=True)
new = old * (1 - w[:, None]) + S * w[:, None]; new /= np.maximum(np.linalg.norm(new, axis=1, keepdims=True), 1e-9)
lw = w[lv]; corner = cn * (lw <= 0)[:, None] + new[lv] * (lw > 0)[:, None]
me.normals_split_custom_set([tuple(c) for c in corner])
print('normsmooth verts', len(idx), 'mean change deg', round(float(np.degrees(np.arccos(np.clip((old[idx] * new[idx]).sum(1), -1, 1))).mean()), 2), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
