# Merge prep (xmm): Astra ah10c MaxShirt -> collar-script input npz (contract: STATUS.md PORTABLE COLLAR) + combined bare body npz.
# usage: xmm_extract.py AH10C.glb AH10N.glb OUT_shirt.npz OUT_body.npz
import sys, numpy as np, trimesh
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); from xmc_glb import GLB
C, N, OS, OB = sys.argv[1:5]
zup = lambda P: np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
g = GLB(C); m = [m for m in g.J['meshes'] if m['name'] == 'MaxShirt'][0]; pr = m['primitives'][0]; a = pr['attributes']
P = g.get(a['POSITION']).astype(float); F = g.get(pr['indices']).reshape(-1, 3).astype(int); UV = g.get(a['TEXCOORD_0']).astype(float)
cc = trimesh.graph.connected_components(trimesh.Trimesh(P, F, process=False).face_adjacency, nodes=np.arange(len(F)))
# components are found on the unwelded mesh first (UV seams split them); merge by welded position to get garment pieces
k = np.round(P, 5); _, winv = np.unique(k, axis=0, return_inverse=True); winv = winv.ravel()
tmw = trimesh.Trimesh(np.zeros((winv.max() + 1, 3)), winv[F], process=False)
cc = trimesh.graph.connected_components(tmw.face_adjacency, nodes=np.arange(len(F)))
cc = sorted([np.array(c) for c in cc], key=len, reverse=True)
main = cc[0]; collar = [c for c in cc if len(c) == 1008][0]
assert P[np.unique(F[collar]), 1].min() > 1.2, 'collar component check'
# weld PER COMPONENT (facings / cuffs touch the shirt edge: a global weld would fuse them into the neckline boundary)
X = []; vid = np.full((len(F), 3), -1); rep = []
for c in [main]:   # input = the main body+sleeves piece only (the collar script picks the shirt as the highest-mean-z label; other pieces stay as Astra built them)
    vv = np.unique(F[c]); kk = np.round(P[vv], 5); u, inv = np.unique(kk, axis=0, return_inverse=True); base = len(X)
    for i in range(len(u)): X.append(u[i]); rep.append(vv[np.flatnonzero(inv.ravel() == i)[0]])
    mp = dict(zip(vv, base + inv.ravel())); vid[c] = np.vectorize(mp.get)(F[c])
X = zup(np.array(X)); rep = np.array(rep)
lab = np.zeros(len(X), int)
SF = np.array([list(map(int, f)) for f in vid[main]] + [None], dtype=object)[:-1]
SUV = np.array([np.c_[UV[f, 0], 1 - UV[f, 1]] for f in F[main]] + [None], dtype=object)[:-1]
np.savez(OS, X=X, lab=lab, SF=SF, SUV=SUV, collarF=np.zeros(0, int), rep=rep, main=main, astra_collar=collar)
print('SHIRT', len(X), 'verts', len(F), 'faces; main', len(main), 'collar', len(collar), 'comps', [len(c) for c in cc])
# bare body for clearance: visible Body tris + MaxBody + MaxNeckTop (A-rest, same space as the shirt)
h = GLB(N); V = []; T = []
for nm in ('Body', 'MaxBody', 'MaxNeckTop'):
    q = [m for m in h.J['meshes'] if m['name'] == nm][0]['primitives'][0]
    PP = zup(h.get(q['attributes']['POSITION']).astype(float)); FF = h.get(q['indices']).reshape(-1, 3).astype(int)
    T.append(FF + sum(len(v) for v in V)); V.append(PP)
np.savez(OB, G=np.vstack(V), GF=np.vstack(T)); print('BODY', sum(len(v) for v in V), sum(len(t) for t in T))
# UV check: what else lives in the collar patch (px x 1688-2040, y 12-380) of the 2048 shirt atlas after the collar is removed
keep = np.setdiff1d(np.arange(len(F)), collar); uvp = UV[F[keep]].reshape(-1, 2) * 2048
inpatch = (uvp[:, 0] > 1680) & (uvp[:, 1] < 390) & ~((uvp[:, 0] > 2028) & (uvp[:, 1] > 2028))
print('other-shirt UV corners inside the collar patch', int(inpatch.sum()))
