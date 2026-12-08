"""Jeans over the work boots (xcc): per leg and height, the boot's horizontal outline (angular max radius around the boot's
shaft centre at that height); jeans verts below the boot top that sit inside it (+CLR) move radially out onto it, so the hem
sits over the shaft and breaks on it. Smooth falloff upward. usage: jeansover.py IN.npz OUT.npz [boots=boots_work] [clr=0.004] [over=0.035 (hem this far below the boot top)]"""
import sys, numpy as np
from scipy.spatial import cKDTree
G = dict(np.load(sys.argv[1])); bn = sys.argv[3] if len(sys.argv) > 3 else 'boots_work'; CLR = float(sys.argv[4]) if len(sys.argv) > 4 else 0.004
J = G['suit04_jeans/V'].copy(); B = G[bn+'/V']; NB = 48; D = np.zeros_like(J); moved = []
for sd in (-1, 1):
    b = B[np.sign(B[:, 0]) == sd]; top = b[:, 1].max()
    # hem rests over the top of the shaft: everything below (top - OVER) is stacked into a 1.2 cm band (a soft break)
    OVER = float(sys.argv[5]) if len(sys.argv) > 5 else 0.035; lg = np.flatnonzero(np.sign(J[:, 0]) == sd); y0 = J[lg, 1].min(); yb = top-OVER
    lo = lg[J[lg, 1] < yb]
    if len(lo): J[lo, 1] = yb-0.012+(J[lo, 1]-y0)/max(yb-y0, 1e-6)*0.012
    jl = np.flatnonzero((np.sign(J[:, 0]) == sd) & (J[:, 1] < top-0.004))
    for i in jl:
        y = J[i, 1]; s = b[np.abs(b[:, 1]-y) < 0.01]
        if len(s) < 12: continue
        c = s[:, [0, 2]].mean(0); a = np.arctan2(s[:, 0]-c[0], s[:, 2]-c[1]); r = np.hypot(s[:, 0]-c[0], s[:, 2]-c[1])
        k = ((a+np.pi)/(2*np.pi)*NB).astype(int) % NB; R = np.zeros(NB); np.maximum.at(R, k, r)
        ok = R > 0; idx = np.arange(NB); R = np.interp(idx, idx[ok], R[ok], period=NB)
        p = J[i, [0, 2]]-c; aj = np.arctan2(p[0], p[1]); rj = np.hypot(*p); kj = int((aj+np.pi)/(2*np.pi)*NB) % NB
        need = R[kj]+CLR-rj
        if 0 < need < 0.08: D[i, [0, 2]] = p/max(rj, 1e-6)*need; moved.append(need)
src = np.flatnonzero(np.abs(D).sum(1) > 0)
if len(src):
    dd, ii = cKDTree(J[src]).query(J, k=6); w = 1/np.maximum(dd, 1e-4)**2; w /= w.sum(1, keepdims=True)
    fall = np.clip(1-dd[:, 0]/0.05, 0, 1)**2; Ds = np.einsum('nk,nkj->nj', w, D[src][ii])*fall[:, None]; Ds[src] = D[src]; J += Ds
G['suit04_jeans/V'] = J; np.savez(sys.argv[2], **G)
print('JEANSOVER moved', len(moved), 'max mm', round(float(max(moved))*1000, 1) if moved else 0)
