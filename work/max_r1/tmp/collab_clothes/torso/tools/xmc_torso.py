# Male torso candidate: displace the pinned Body's torso (below the neck only) by the MakeHuman-male "unclamp" field
# (fit_body without Jade's garment clamp minus with it), interpolated spatially onto the glb Body. Normals rotated with the
# local surface change. Positions bbox must stay inside the original (Godot quantises in the base bbox).
# usage: xmc_torso.py IN.glb OUT.glb [zmax=1.24] [gain=1.0] [extra=json]
import sys, json, numpy as np, trimesh
from scipy.spatial import cKDTree
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from xmc_glb import GLB
D0 = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/base'
a = sys.argv[1:]; IN, OUT = a[0], a[1]; P = dict(zmax=1.24, zfade=0.03, gain=1.0, sig=0.012, chest=0.0, chest_z=1.17, chest_sig=0.05)
TGT = 'noclamp'
for kv in a[2:]:
    k, v = kv.split('=')
    if k == 'target': TGT = v
    else: P[k] = float(v)
g = GLB(IN); prim = g.J['meshes'][0]['primitives'][0]; assert g.J['meshes'][0]['name'] == 'Body'
pa, na = prim['attributes']['POSITION'], prim['attributes']['NORMAL']
Pg = g.get(pa).astype(float); Ng = g.get(na).astype(float)
G = np.stack([Pg[:, 0], -Pg[:, 2], Pg[:, 1]], 1)                    # Blender frame: Z up, -Y forward
C = np.load(f'{D0}/xmc_fb_clamp.npz'); Nc = np.load(f'{D0}/xmc_fb_{TGT}.npz')
CV, CF = C['V'], C['F']; Dc = Nc['V'] - CV
Dc[CV[:, 2] > 1.26] = 0                                              # never take the neck-zone clamp (above the collar)
cn = trimesh.Trimesh(CV, CF, process=False).vertex_normals
gN = np.stack([Ng[:, 0], -Ng[:, 2], Ng[:, 1]], 1)
cand = np.flatnonzero(G[:, 2] < P['zmax'] + P['zfade'])
d, i = cKDTree(CV).query(G[cand], k=12, distance_upper_bound=0.05)
disp = np.zeros_like(G)
for r, gi in enumerate(cand):
    ok = np.isfinite(d[r]); ii = i[r][ok]
    w = np.exp(-(d[r][ok] / P['sig']) ** 2) * np.clip(cn[ii] @ gN[gi], 0, 1)
    if w.sum() > 1e-6: disp[gi] = (w[:, None] * Dc[ii]).sum(0) / w.sum()
fade = np.clip((P['zmax'] + P['zfade'] - G[:, 2]) / P['zfade'], 0, 1); fade = fade * fade * (3 - 2 * fade)
disp *= (P['gain'] * fade)[:, None]
NG = G + disp
# rotate normals by the change of the local face normals (area-weighted vertex normals of the glb mesh, old vs new)
idx = g.get(prim['indices']).reshape(-1, 3)
def vn(X): return trimesh.Trimesh(X, idx, process=False).vertex_normals
n0, n1 = vn(G), vn(NG)
moved = np.linalg.norm(disp, axis=1) > 1e-7
def rotate(v, a, b):
    ax = np.cross(a, b); s = np.linalg.norm(ax, axis=1, keepdims=True); c = (a * b).sum(1, keepdims=True)
    k = np.where(s > 1e-9, ax / np.maximum(s, 1e-12), 0)
    return v * c + np.cross(k, v) * s + k * (k * v).sum(1, keepdims=True) * (1 - c)
newN = gN.copy(); newN[moved] = rotate(gN[moved], n0[moved], n1[moved])
newN /= np.linalg.norm(newN, axis=1, keepdims=True)
Pn = np.stack([NG[:, 0], NG[:, 2], -NG[:, 1]], 1); Nn = np.stack([newN[:, 0], newN[:, 2], -newN[:, 1]], 1)
lo, hi = Pg.min(0), Pg.max(0)
ncl = int(((Pn < lo) | (Pn > hi)).any(1).sum()); Pn = np.clip(Pn, lo, hi)   # stay inside the base bbox (Godot quantisation)
print('bbox clipped verts', ncl)
print('bbox lo', lo, Pn.min(0), 'hi', hi, Pn.max(0)); assert (Pn.min(0) >= lo - 1e-7).all() and (Pn.max(0) <= hi + 1e-7).all(), 'bbox would grow'
Pn32 = Pn.astype('<f4'); Pn32[~moved] = Pg[~moved].astype('<f4'); Nn32 = Nn.astype('<f4'); Nn32[~moved] = Ng[~moved].astype('<f4')
mn, mx = g.J['accessors'][pa]['min'], g.J['accessors'][pa]['max']
g.put(pa, Pn32); g.J['accessors'][pa]['min'], g.J['accessors'][pa]['max'] = mn, mx   # keep the original bounds exactly
g.put(na, Nn32); g.save(OUT)
print('TORSO', OUT, 'moved verts', int(moved.sum()), 'max disp %.4f' % np.linalg.norm(disp, axis=1).max(), 'z of moved %.3f..%.3f' % (G[moved, 2].min(), G[moved, 2].max()) if moved.any() else '')
np.save(OUT.replace('.glb', '_disp.npy'), disp)
