# garment helpers (Blender frame): placement, subdivision, smoothing, clearance push, crop
import numpy as np, json, trimesh
from scipy.sparse import coo_matrix
def placed(R, i, rb):
    return R[f'c{i}_V'] * rb['scale'] + np.array(rb['shift']), R[f'c{i}_F'].astype(int), R[f'c{i}_UV'], R[f'c{i}_W']
def adjacency(F, n):
    e = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]
    A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr(); return ((A + A.T) > 0).astype(float)
def weld_key(V, tol=1e-6):
    return np.unique(np.round(V / tol).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
def laplace(V, F, it=10, lam=0.5, fixed=None, mu=None):
    """Taubin (mu<0) or plain Laplacian smoothing on welded positions"""
    key = weld_key(V, 1e-5); K = key.max() + 1; Fk = key[F]
    P = np.zeros((K, 3)); np.add.at(P, key, V); P /= np.bincount(key, minlength=K)[:, None]
    A = adjacency(Fk, K); deg = np.asarray(A.sum(1)).ravel() + 1e-9
    fk = np.zeros(K, bool)
    if fixed is not None: fk[key[fixed]] = True
    for _ in range(it):
        for l in ([lam, mu] if mu else [lam]):
            L = (A @ P) / deg[:, None] - P; L[fk] = 0; P = P + l * L
    return P[key]
def vnormals(V, F):
    key = weld_key(V, 1e-5); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    acc = np.zeros((key.max() + 1, 3))
    for c in range(3): np.add.at(acc, key[F[:, c]], fn)
    n = acc[key]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def push_out(V, BV, BF, clear=0.004, reach=0.05, sel=None):
    """move garment verts that are inside the body (or closer than clear) out along the body normal"""
    tm = trimesh.Trimesh(BV, BF, process=False); idx = np.arange(len(V)) if sel is None else np.flatnonzero(sel)
    cp, d, tid = trimesh.proximity.closest_point(tm, V[idx]); n = tm.face_normals[tid]
    sd = ((V[idx] - cp) * n).sum(1)
    m = (sd < clear) & (d < reach)
    V = V.copy(); V[idx[m]] = cp[m] + n[m] * clear
    return V, int(m.sum())
def subdivide(V, F, UV, W):
    """1:4 midpoint subdivision (UV per corner array UV[F] shape (m,3,2); W per vertex)"""
    e = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1)
    ue, inv = np.unique(e, axis=0, return_inverse=True); n = len(V); mid = n + inv.reshape(3, -1).T   # (m,3): edges 01,12,20
    V2 = np.r_[V, 0.5 * (V[ue[:, 0]] + V[ue[:, 1]])]; W2 = np.r_[W, 0.5 * (W[ue[:, 0]] + W[ue[:, 1]])]
    a, b, c = F[:, 0], F[:, 1], F[:, 2]; ab, bc, ca = mid[:, 0], mid[:, 1], mid[:, 2]
    F2 = np.r_[np.c_[a, ab, ca], np.c_[ab, b, bc], np.c_[ca, bc, c], np.c_[ab, bc, ca]]
    u0, u1, u2 = UV[:, 0], UV[:, 1], UV[:, 2]; m01 = (u0 + u1) / 2; m12 = (u1 + u2) / 2; m20 = (u2 + u0) / 2
    UV2 = np.r_[np.stack([u0, m01, m20], 1), np.stack([m01, u1, m12], 1), np.stack([m20, m12, u2], 1), np.stack([m01, m12, m20], 1)]
    return V2, F2, UV2, W2
def crop(V, F, UV, keepf):
    F = F[keepf]; UV = UV[keepf]; u = np.unique(F); r = -np.ones(len(V), int); r[u] = np.arange(len(u))
    return V[u], r[F], UV, u
def boundary_edges(F):
    e = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u, c = np.unique(e, axis=0, return_counts=True); return u[c == 1]
