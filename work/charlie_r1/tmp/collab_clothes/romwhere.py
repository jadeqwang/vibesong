"""Where are the exposed proxy verts at rest? usage: romwhere.py GARMENTS SPEC (xcc)"""
import sys, json, numpy as np, trimesh, glbpose as g, rom
G = np.load(sys.argv[1]); spec = json.load(open(sys.argv[2]))
D = g.load('../../build/p29x1.glb', meshes=['Body']); Vg = rom.pushed(G, spec, D)
allp = g.posed(D, {}, names=['Body'])
BV = np.vstack([V for (_, _, V, _) in allp]); BF = []; o = 0
for (_, _, V, F) in allp: BF.append(F+o); o += len(V)
BF = np.vstack(BF); _, inv = np.unique(np.round(BV, 6), axis=0, return_inverse=True); inv = inv.ravel()
Vu = np.zeros((inv.max()+1, 3)); Vu[inv] = BV; BN = rom.vnormals(Vu, inv[BF])[inv]
mats = np.concatenate([[m]*len(V) for (_, m, V, _) in allp]); st = mats == 'Charlie_Charcoal_Proxy'
O = BV[st]; N = BN[st]; hit = np.zeros(len(O), bool)
for n in ('suit04_tee', 'suit04_jeans'):
    tm = trimesh.Trimesh(Vg[n], G[n+'/F'], process=False)
    loc, ri, _ = tm.ray.intersects_location(O-N*0.001, N, multiple_hits=False)
    hit[ri[np.linalg.norm(loc-O[ri], axis=1) < 0.06]] = True
E = O[~hit]
reg = np.where(E[:, 1] > 1.29, 'neck/shoulder-top', np.where(np.abs(E[:, 0]) > 0.17, 'arm', np.where(E[:, 1] < 1.0, 'hem/waist', 'torso')))
for r in np.unique(reg):
    m = reg == r; print(r, m.sum(), 'y %.3f-%.3f |x| %.3f-%.3f z %.3f-%.3f' % (E[m, 1].min(), E[m, 1].max(), np.abs(E[m, 0]).min(), np.abs(E[m, 0]).max(), E[m, 2].min(), E[m, 2].max()))
np.save('view/exposed_rest.npy', E)
