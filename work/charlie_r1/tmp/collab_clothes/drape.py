"""Drape a garment over the body: alternate uniform-Laplacian contraction (cloth tension) with a push back out of the Body to
CLEAR along the Body normal (xcc). Spans concavities (between/under the pecs, spine groove) instead of clinging to every contour.
Open-boundary verts (neckline, hems, sleeve ends) stay fixed.
usage: drape.py IN.npz OUT.npz name[:iters[:lam[:clear_m[:lowpass_iters]]]] ..."""
import sys, numpy as np
from scipy.spatial import cKDTree
import glbpose as g, rom

G = dict(np.load(sys.argv[1])); OUT = sys.argv[2]
D = g.load('../../build/p29x1.glb', meshes=['Body'])
BV = np.vstack([p['V'] for p in D['meshes']['Body']]); BF = []; o = 0
for p in D['meshes']['Body']: BF.append(p['F']+o); o += len(p['V'])
BF = np.vstack(BF); _, inv = np.unique(np.round(BV, 6), axis=0, return_inverse=True); inv = inv.ravel()
Vu = np.zeros((inv.max()+1, 3)); Vu[inv] = BV; BN = rom.vnormals(Vu, inv[BF])[inv]; BT = cKDTree(BV)
for spec in sys.argv[3:]:
    p = spec.split(':'); name = p[0]; it = int(p[1]) if len(p) > 1 else 20; lam = float(p[2]) if len(p) > 2 else 0.3
    clear = float(p[3]) if len(p) > 3 else 0.004
    V = G[name+'/V'].copy(); F = G[name+'/F']; V0 = V.copy()
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    ue, cnt = np.unique(e, axis=0, return_counts=True); isb = np.zeros(len(V), bool); isb[ue[cnt == 1].ravel()] = True
    C = np.zeros(len(V)); np.add.at(C, ue[:, 0], 1); np.add.at(C, ue[:, 1], 1)
    for k in range(it):
        S = np.zeros_like(V); np.add.at(S, ue[:, 0], V[ue[:, 1]]); np.add.at(S, ue[:, 1], V[ue[:, 0]])
        L = S/C[:, None]-V; L[isb] = 0; V = V+lam*L
        for _ in range(2):
            d, i = BT.query(V); s = np.einsum('ij,ij->i', V-BV[i], BN[i]); need = clear-s
            m = (need > 0) & (d < 0.04); V[m] += need[m, None]*BN[i[m]]
    # restore the low-frequency part of the change (the contraction of tubes: torso width, sleeve radius) so only the
    # mid-frequency body-following detail is removed: V += lowpass(V0 - V), then a final push
    Dlt = V0-V; Dlt[isb] = 0
    for k in range(int(p[4]) if len(p) > 4 else 400):
        S = np.zeros_like(Dlt); np.add.at(S, ue[:, 0], Dlt[ue[:, 1]]); np.add.at(S, ue[:, 1], Dlt[ue[:, 0]])
        L = S/C[:, None]-Dlt; L[isb] = 0; Dlt = Dlt+0.5*L
    V = V+Dlt
    for _ in range(3):
        d, i = BT.query(V); s = np.einsum('ij,ij->i', V-BV[i], BN[i]); need = clear-s
        m = (need > 0) & (d < 0.04); V[m] += need[m, None]*BN[i[m]]
    mv = np.linalg.norm(V-V0, axis=1)
    print(name, 'moved mm median %.1f p95 %.1f max %.1f' % (np.median(mv)*1000, np.percentile(mv, 95)*1000, mv.max()*1000))
    G[name+'/V'] = V
np.savez(OUT, **G)
