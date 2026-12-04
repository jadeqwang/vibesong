"""geom.py: small mesh helpers for the face fit (numpy/scipy only, no GPU)."""
import numpy as np
from scipy.spatial import cKDTree
import scipy.sparse as sp

def tris(F):
    T = []
    for f in F:
        for k in range(1, len(f) - 1): T.append((f[0], f[k], f[k + 1]))
    return np.array(T, np.int64)

def load_obj(path):
    V, F = [], []
    for l in open(path):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('f '): F.append([int(t.split('/')[0]) - 1 for t in l.split()[1:]])
    return np.array(V), F

def front_hit(V, T, Q, eps=1e-12):
    """For 2D query points Q (x,z) return the frontmost (min y) surface point along +Y; NaN rows where nothing is hit."""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    out = np.full((len(Q), 3), np.nan)
    mnx = np.minimum(np.minimum(A[:, 0], B[:, 0]), C[:, 0]); mxx = np.maximum(np.maximum(A[:, 0], B[:, 0]), C[:, 0])
    mnz = np.minimum(np.minimum(A[:, 2], B[:, 2]), C[:, 2]); mxz = np.maximum(np.maximum(A[:, 2], B[:, 2]), C[:, 2])
    for i, (x, z) in enumerate(Q):
        k = np.nonzero((mnx <= x) & (mxx >= x) & (mnz <= z) & (mxz >= z))[0]
        if not len(k): continue
        a, b, c = A[k][:, [0, 2]], B[k][:, [0, 2]], C[k][:, [0, 2]]
        v0, v1, p = b - a, c - a, np.array([x, z]) - a
        den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
        ok = np.abs(den) > eps
        u = np.where(ok, (p[:, 0] * v1[:, 1] - v1[:, 0] * p[:, 1]) / np.where(ok, den, 1), -1)
        w = np.where(ok, (v0[:, 0] * p[:, 1] - p[:, 0] * v0[:, 1]) / np.where(ok, den, 1), -1)
        inside = (u >= -1e-9) & (w >= -1e-9) & (u + w <= 1 + 1e-9)
        if not inside.any(): continue
        y = A[k][:, 1] + u * (B[k][:, 1] - A[k][:, 1]) + w * (C[k][:, 1] - A[k][:, 1])
        y = np.where(inside, y, np.inf); j = np.argmin(y)
        out[i] = (x, y[j], z)
    return out

class Surface:
    """Approximate closest-point queries: dense samples + projection onto the sampled triangle's plane (clamped)."""
    def __init__(self, V, T, n=600000, seed=0):
        rng = np.random.default_rng(seed)
        A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        N = np.cross(B - A, C - A); ar = np.linalg.norm(N, axis=1) * 0.5
        self.N = N / np.maximum(ar[:, None] * 2, 1e-20)
        fi = rng.choice(len(T), n, p=ar / ar.sum())
        r1, r2 = rng.random(n), rng.random(n); s = np.sqrt(r1)
        P = (1 - s)[:, None] * A[fi] + (s * (1 - r2))[:, None] * B[fi] + (s * r2)[:, None] * C[fi]
        self.P, self.fi, self.V, self.T = np.vstack([P, V]), np.concatenate([fi, -np.ones(len(V), int)]), V, T
        self.kd = cKDTree(self.P)
    def closest(self, Q):
        d, j = self.kd.query(Q)
        P = self.P[j].copy(); f = self.fi[j]; m = f >= 0
        n = self.N[f[m]]; P[m] = Q[m] - ((Q[m] - P[m]) * n).sum(1)[:, None] * n   # slide to the plane through the sample
        bad = np.linalg.norm(P - self.P[j], axis=1) > 0.004
        P[bad] = self.P[j][bad]
        self.last_n = np.where(m[:, None], self.N[np.maximum(f, 0)], np.array([0.0, -1.0, 0.0]))
        return P, d

def edges(F):
    E = set()
    for f in F:
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]; E.add((min(a, b), max(a, b)))
    return np.array(sorted(E))

def boundary_loops(F):
    cnt = {}
    for f in F:
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]; cnt[(a, b)] = cnt.get((a, b), 0) + 1
    nxt = {a: b for (a, b) in cnt if (b, a) not in cnt}
    loops, seen = [], set()
    for s in nxt:
        if s in seen: continue
        L = [s]; seen.add(s); c = nxt[s]
        while c != s and c not in seen: L.append(c); seen.add(c); c = nxt.get(c, s)
        loops.append(L)
    return loops

def laplacian(nv, E, w=None):
    w = np.ones(len(E)) if w is None else w
    W = sp.coo_matrix((np.r_[w, w], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(nv, nv)).tocsr()
    return sp.diags(np.asarray(W.sum(1)).ravel()) - W

def vnormals(V, F):
    N = np.zeros_like(V)
    for t in tris(F):
        n = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]); N[t] += n
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)

def rings(F, seeds, k):
    adj = {}
    for f in F:
        for a in f:
            adj.setdefault(a, set()).update(f)
    S = set(seeds); fr = set(seeds)
    for _ in range(k):
        fr = set(n for a in fr for n in adj.get(a, ())) - S; S |= fr
    return S

def eye_margin_loops(V, F, EV, EF, margin=0.0012):
    """Lid-margin loops of a closed MakeHuman head (the hm08 eye socket is closed behind the ball, no hole): faces hidden
    behind the eyeball's front surface (seen along +Y) form the socket; the boundary of that face set round each eye is
    walked in order, and only vertices within `margin` (x,z) of the front-visible part of the eyeball are kept (drops the
    socket's inner fold). Returns {'L': [...], 'R': [...]} ordered vertex lists (subject's left = +x)."""
    from scipy.spatial import cKDTree
    T = tris(EF); C = np.array([V[f].mean(0) for f in F])
    hit = front_hit(EV, T, C[:, [0, 2]])
    sock = np.isfinite(hit[:, 1]) & (C[:, 1] > hit[:, 1] + 1e-4)
    allV = np.vstack([V, EV]); allT = np.vstack([tris(F), T + len(V)])
    eh = front_hit(allV, allT, EV[:, [0, 2]])
    vis = np.abs(eh[:, 1] - EV[:, 1]) < 2e-4
    out = {}
    for side, sg in (('L', 1), ('R', -1)):
        Es = EV[EV[:, 0] * sg > 0]; ec = (Es.max(0) + Es.min(0)) / 2; er = (Es.max(0) - Es.min(0)).max() / 2
        sock_s = sock & (C[:, 0] * sg > 0) & (np.linalg.norm(C - ec, axis=1) < 1.25 * er)   # near this eyeball only
        Fs = [F[i] for i in np.nonzero(sock_s)[0]]
        loops = boundary_loops(Fs)
        if not loops: continue
        L = max(loops, key=len)
        ev = EV[vis & (EV[:, 0] * sg > 0)][:, [0, 2]]
        d, _ = cKDTree(ev).query(V[L][:, [0, 2]])
        out[side] = [v for v, dd in zip(L, d) if dd < margin]
        out['sock_' + side] = sorted(set(v for i in np.nonzero(sock_s)[0] for v in F[i]) - set(L))
    return out
