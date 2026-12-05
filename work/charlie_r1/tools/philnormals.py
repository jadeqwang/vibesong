# Opus cover 3 2026-12-05: the 'hair-like streaks under the nose' (blind-judge tell) stay with a flat texture and with smoothed
# geometry: they are creases in Body's CUSTOM normals (sphere-blended normals). Replace the custom normals in a box under the nose
# (philtrum + columella base) by a Laplacian-smoothed geometric normal field, faded to the box edge. Vertices do not move.
# blender -b build/SRC.blend -P tools/philnormals.py -- OUT [x=.02] [z0=1.414] [z1=1.446] [depth=.03] [it=8] [mix=1]
import sys, bpy, numpy as np
from pathlib import Path
root = Path(__file__).resolve().parents[1]
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
X, Z0, Z1, DEP, IT, MIX = (float(o.get(k, d)) for k, d in (('x', .02), ('z0', 1.414), ('z1', 1.446), ('depth', .03), ('it', 8), ('mix', 1)))
b = bpy.data.objects['Body']; me = b.data
P = np.array([v.co[:] for v in me.vertices]); nv = len(P)
# existing custom normals, averaged per vertex
cn = np.array([c.vector[:] for c in me.corner_normals]); lv = np.array([l.vertex_index for l in me.loops])
old = np.zeros((nv, 3)); np.add.at(old, lv, cn); old /= np.maximum(np.linalg.norm(old, axis=1, keepdims=True), 1e-9)
geo = np.array([v.normal[:] for v in me.vertices])
E = np.array([e.vertices[:] for e in me.edges]); nb = [[] for _ in range(nv)]
for a_, c_ in E: nb[a_].append(c_); nb[c_].append(a_)
slab = (np.abs(P[:, 0]) < X + .008) & (P[:, 2] > Z0 - .006) & (P[:, 2] < Z1 + .006)
front = P[slab, 1].min()
w = np.clip((X + .008 - np.abs(P[:, 0])) / .008, 0, 1) * np.clip(np.minimum(P[:, 2] - (Z0 - .006), (Z1 + .006) - P[:, 2]) / .006, 0, 1) \
    * np.clip((front + DEP + .006 - P[:, 1]) / .006, 0, 1) * slab
idx = np.where(w > 0)[0]; S = geo.copy()
for _ in range(int(IT)):
    S[idx] = np.array([S[[i] + nb[i]].mean(0) for i in idx]); S[idx] /= np.linalg.norm(S[idx], axis=1, keepdims=True)
new = old.copy(); new[idx] = old[idx] * (1 - MIX * w[idx, None]) + S[idx] * (MIX * w[idx, None])
new /= np.maximum(np.linalg.norm(new, axis=1, keepdims=True), 1e-9)
# keep per-corner normals outside the box exactly (split normals at seams), set inside per vertex
lw = w[lv]; corner = cn * (1 - (lw > 0))[:, None] + new[lv] * (lw > 0)[:, None]
me.normals_split_custom_set([tuple(c) for c in corner])
print('philnormals verts', len(idx), 'front y', round(front, 4), 'mean angle change deg', round(float(np.degrees(np.arccos(np.clip((old[idx] * new[idx]).sum(1), -1, 1))).mean()), 2), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
