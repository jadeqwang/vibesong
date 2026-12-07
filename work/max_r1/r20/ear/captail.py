# collab_ear/captail.py SRC TAG [r0=.055] [r1=.075] [ring=1] [a1=1] [a2=0] : GLB tail on JadeHair scalp CAP (UV.x 2000-3000, glTF UV.y = 1-alpha^(1/1.6)).
# Cap boundary verts (welded) within r0 of an ear centre (fade to r1) get UV.y -> max(UV.y, a1) (transparent edge); with ring=2 the next ring
# inward gets max(UV.y, a2). z0/z1: back gate (see below). Touches ONLY JadeHair TEXCOORD_0.y of cap verts. Writes build/TAG.glb + side files (copy_side).
import sys, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/r10/c'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/r8/s')
import hlib, numpy as np; from skintail_io import write_glb, copy_side
W = '/home/jade/Documents/vibesong/work/max_r1'; src, tag = sys.argv[1:3]; A = dict(a.split('=', 1) for a in sys.argv[3:])
f = lambda k, d: float(A.get(k, d)); R0, R1, RING, A1, A2 = f('r0', .055), f('r1', .075), int(f('ring', 1)), f('a1', 1), f('a2', 0)
assert tag.startswith(('xm', 'r20'))
j, v, p, H = hlib.load(src); P, I, cls = H['P'], H['I'], H['cls']; UV = H['UV'].copy()
wid = hlib.weld(P, np.arange(len(P))); cap = cls == 2
Ic = I[cap[I[:, 0]]]; E = hlib.boundary(wid[Ic]); b0 = np.isin(wid, np.unique(E)) & cap
dE = np.minimum(np.linalg.norm(P - hlib.EAR['R'], axis=1), np.linalg.norm(P - hlib.EAR['L'], axis=1))
g = np.clip((R1 - dE) / (R1 - R0), 0, 1); g = g * g * (3 - 2 * g)
Z0, Z1 = f('z0', -9), f('z1', -8)   # optional back gate: weight 0 at z <= ear_z+z0, 1 at z >= ear_z+z1 (behind-ear verts left alone)
t = np.clip((P[:, 2] - hlib.EAR['L'][2] - Z0) / (Z1 - Z0), 0, 1); g = g * t * t * (3 - 2 * t)
new = UV[:, 1].copy()
new[b0] = np.maximum(UV[b0, 1], UV[b0, 1] + g[b0] * (A1 - UV[b0, 1]).clip(0))
if RING >= 2:
    ew = np.concatenate([wid[Ic][:, [0, 1]], wid[Ic][:, [1, 2]], wid[Ic][:, [2, 0]]]); bw = set(np.unique(E).tolist())
    r1w = np.unique(np.concatenate([ew[np.isin(ew[:, 0], list(bw)), 1], ew[np.isin(ew[:, 1], list(bw)), 0]]))
    b1 = np.isin(wid, r1w) & cap & ~b0
    new[b1] = np.maximum(UV[b1, 1], UV[b1, 1] + g[b1] * (A2 - UV[b1, 1]).clip(0))
ch = np.abs(new - UV[:, 1]) > 1e-6; UV[:, 1] = new
print(tag, 'changed cap verts', int(ch.sum()), 'max dUV.y', float(np.abs(new - H['UV'][:, 1]).max()))
hlib.put(j, v, p['attributes']['TEXCOORD_0'], UV.astype(np.float32))
write_glb(f'{W}/build/{tag}.glb', j, v); copy_side(src, tag)
json.dump(dict(src=src, args=A, changed=np.where(ch)[0].tolist()), open(f'{W}/tmp/collab_ear/{tag}_touched.json', 'w'))
