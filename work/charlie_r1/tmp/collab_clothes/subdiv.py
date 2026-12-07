"""Midpoint-subdivide + Taubin-smooth garments in a garments npz (xcc).
usage: subdiv.py IN.npz OUT.npz name[:levels[:taubin_iters]] ...
Why: low-poly garments (30-55 mm edges) sag under the convex body between vertices, so the painted proxy pokes
through even with per-vertex clearance. 4x shorter edges cut chord sag ~16x. Taubin keeps volume; open-boundary
verts (neckline, hems, sleeve ends) are smoothed only along their boundary loop, which rounds a polygonal neckline.
V, Wdense interpolate per vertex; VT per UV corner (FT topology), so UV seams stay split."""
import sys, numpy as np


def mid_subdiv(F, arrays):
    """F (m,3); arrays: list of per-vertex arrays sharing F's indexing. returns F2, arrays2"""
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    ue, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel()
    n = arrays[0].shape[0]; mid = n + inv.reshape(3, -1).T          # mids of edges 01,12,20
    out = [np.concatenate([a, 0.5*(a[ue[:, 0]]+a[ue[:, 1]])]) for a in arrays]
    a, b, c = F.T; ab, bc, ca = mid.T
    F2 = np.concatenate([np.c_[a, ab, ca], np.c_[ab, b, bc], np.c_[ca, bc, c], np.c_[ab, bc, ca]])
    return F2, out


def taubin(V, F, iters, lam=0.5, mu=-0.53):
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    ue, cnt = np.unique(e, axis=0, return_counts=True)
    bnd = ue[cnt == 1]; isb = np.zeros(len(V), bool); isb[bnd.ravel()] = True
    # interior verts use all edges; boundary verts only boundary edges
    keep = ~(isb[ue[:, 0]] | isb[ue[:, 1]])
    E_int = ue[keep]; E_mix = ue[~keep & ~((isb[ue[:, 0]]) & (isb[ue[:, 1]]))]
    for _ in range(iters):
        for f in (lam, mu):
            S = np.zeros_like(V); C = np.zeros(len(V))
            for EE in (E_int, bnd):
                np.add.at(S, EE[:, 0], V[EE[:, 1]]); np.add.at(S, EE[:, 1], V[EE[:, 0]])
                np.add.at(C, EE[:, 0], 1); np.add.at(C, EE[:, 1], 1)
            # mixed edges (interior vert - boundary vert) count for the interior vert only
            a, b = E_mix[:, 0], E_mix[:, 1]
            ia = ~isb[a]; ib = ~isb[b]
            np.add.at(S, a[ia], V[b[ia]]); np.add.at(C, a[ia], 1)
            np.add.at(S, b[ib], V[a[ib]]); np.add.at(C, b[ib], 1)
            m = C > 0
            V = V.copy(); V[m] += f*(S[m]/C[m, None]-V[m])
    return V


if __name__ == '__main__':
    G = dict(np.load(sys.argv[1])); out = sys.argv[2]
    for spec in sys.argv[3:]:
        p = spec.split(':'); name = p[0]; lv = int(p[1]) if len(p) > 1 else 2; it = int(p[2]) if len(p) > 2 else 10
        V, F, W = G[name+'/V'], G[name+'/F'], G[name+'/Wdense'].astype(np.float64)
        FT, VT = G.get(name+'/FT'), G.get(name+'/VT')
        n0 = len(F)
        for _ in range(lv):
            F, (V, W) = mid_subdiv(F, [V, W])
            if FT is not None:
                FT, (VT,) = mid_subdiv(FT, [VT])
        V = taubin(V, F, it)
        W = np.maximum(W, 0); W /= np.maximum(W.sum(1, keepdims=True), 1e-12)
        G[name+'/V'], G[name+'/F'], G[name+'/Wdense'] = V, F, W.astype(np.float32)
        if FT is not None: G[name+'/FT'], G[name+'/VT'] = FT, VT
        e = np.linalg.norm(V[F[:, [1, 2, 0]]]-V[F], axis=2)
        print(name, n0, '->', len(F), 'faces; edge median %.1f mm' % (np.median(e)*1000))
    np.savez(out, **G)
