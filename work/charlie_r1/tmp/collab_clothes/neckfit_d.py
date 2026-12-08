"""Tee neck opening onto the DRAWN crew neckline loop (dock/neckline.py OUT.npz) instead of the painted collar zone (xcc, dnb).
Each opening vert goes to the loop point at its own angle around the neck axis (no bunching), pushed OUT mm along the loop's
horizontal normal; verts within FALL m follow with a smooth falloff.  usage: neckfit_d.py IN.npz OUT.npz LOOP.npz [out_mm=2.5] [fall=0.06]"""
import sys, numpy as np
from scipy.spatial import cKDTree
G = dict(np.load(sys.argv[1])); Z = np.load(sys.argv[3]); name = 'suit04_tee'
OUTMM = float(sys.argv[4]) if len(sys.argv) > 4 else 2.5; FALL = float(sys.argv[5]) if len(sys.argv) > 5 else 0.06
L = Z['L']; TH = Z['TH']; c = np.array([0.0, 0.0, np.median(L[:, 2])]); c[2] = (L[:, 2].max()+L[:, 2].min())/2
V = G[name+'/V'].copy(); F = G[name+'/F']
E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1)
u, cnt = np.unique(E, axis=0, return_counts=True); bv = np.unique(u[cnt == 1])
neck = bv[(np.abs(V[bv, 0]) < 0.11) & (V[bv, 1] > 1.22)]
th = np.arctan2(V[neck, 0]-c[0], V[neck, 2]-c[2])
Lc = np.r_[L[-1:], L, L[:1]]; Tc = np.r_[TH[-1:]-2*np.pi, TH, TH[:1]+2*np.pi]
P = np.stack([np.interp(th, Tc, Lc[:, k]) for k in range(3)], 1)
nr = P-np.c_[np.full(len(P), c[0]), P[:, 1], np.full(len(P), c[2])]; nr[:, 1] = 0; nr /= np.linalg.norm(nr, axis=1, keepdims=True)
tgt = P+OUTMM/1000*nr; disp = tgt-V[neck]
print('neck-opening verts', len(neck), 'mean move mm', round(float(np.linalg.norm(disp, axis=1).mean()*1000), 1), 'max', round(float(np.linalg.norm(disp, axis=1).max()*1000), 1))
dn, jn = cKDTree(V[neck]).query(V, k=4)
w = 1/np.maximum(dn, 1e-4)**2; w /= w.sum(1, keepdims=True)
fall = np.clip(1-dn[:, 0]/FALL, 0, 1)**2
V += np.einsum('nk,nkj->nj', w, disp[jn])*fall[:, None]; V[neck] = tgt
G[name+'/V'] = V; np.savez(sys.argv[2], **G)
