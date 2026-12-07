"""Snap the tee's neck opening onto the lower edge of the painted collar zone (C8: the painted zone IS the neckband) (xcc).
usage: neckfit.py IN.npz OUT.npz [TEE_NAME]. Zone edge = Body verts shared by JadeSkinPaint_Neck and Charlie_Charcoal_Proxy (p29x1).
Neck-opening verts go to the nearest point of that loop (densified), pushed 1.5 mm out along the body normal; verts within 6 cm
follow with a smooth falloff (so the tee covers all the Charcoal_Proxy band below the zone)."""
import sys, numpy as np
from scipy.spatial import cKDTree
import glbpose as g
G = dict(np.load(sys.argv[1])); name = sys.argv[3] if len(sys.argv) > 3 else 'suit04_tee'
D = g.load('../../build/p29x1.glb', meshes=['Body'])
P = {p['mat']: p for p in D['meshes']['Body']}
Vn = np.vstack([p['V'][np.unique(p['F'])] for p in D['meshes']['Body'] if p['mat'] == 'JadeSkinPaint_Neck'])
Vc = np.vstack([p['V'][np.unique(p['F'])] for p in D['meshes']['Body'] if p['mat'] == 'Charlie_Charcoal_Proxy'])   # B1: all prims
d, _ = cKDTree(Vc).query(Vn); L = np.unique(np.round(Vn[d < 2e-5], 6), axis=0)
# order the loop by angle around the neck axis and densify
c = L.mean(0); ang = np.arctan2(L[:, 0]-c[0], L[:, 2]-c[2]); L = L[np.argsort(ang)]
Ld = np.vstack([np.linspace(L[k], L[(k+1) % len(L)], 8, endpoint=False) for k in range(len(L))])
# body normals at the loop (outward from neck axis, horizontal-ish)
nrm = Ld - np.c_[np.full(len(Ld), c[0]), Ld[:, 1], np.full(len(Ld), c[2])]; nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
V = G[name+'/V'].copy(); F = G[name+'/F']
E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1)
u, cnt = np.unique(E, axis=0, return_counts=True); bv = np.unique(u[cnt == 1])
neck = bv[(np.abs(V[bv, 0]) < 0.11) & (V[bv, 1] > 1.22)]
print('neck-opening verts', len(neck))
tree = cKDTree(Ld)
_, j = tree.query(V[neck]); tgt = Ld[j] + 0.0015*nrm[j]
disp = tgt - V[neck]
print('mean move mm', round(float(np.linalg.norm(disp, axis=1).mean()*1000), 1), 'max', round(float(np.linalg.norm(disp, axis=1).max()*1000), 1))
# falloff: IDW of the neck displacements for verts within 6 cm of the opening
dn, jn = cKDTree(V[neck]).query(V, k=4)
w = 1/np.maximum(dn, 1e-4)**2; w /= w.sum(1, keepdims=True)
fall = np.clip(1 - dn[:, 0]/0.06, 0, 1)**2
V += (np.einsum('nk,nkj->nj', w, disp[jn]))*fall[:, None]
V[neck] = tgt
G[name+'/V'] = V
np.savez(sys.argv[2], **G)
