"""r4_lib.py: numpy helpers for face paint r4 (no GPU): triangle rasteriser (view space and UV space), ortho yaw cameras
matching quickview.py (camera on -y looking +y, yaw rotates the camera round +z; yaw 90 = camera on +x = the character's
LEFT side), per-texel position/normal maps and multi-view projection weights."""
import numpy as np, json

def tri_loops(ploop, pn):
    """fan-triangulate polygons; returns (T_loops) loop indices per triangle"""
    out = []
    for s, n in zip(ploop, pn):
        for k in range(1, n - 1): out.append((s, s + k, s + k + 1))
    return np.array(out, np.int64)

def vnormals(V, T):
    N = np.zeros_like(V); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    for k in range(3): np.add.at(N, T[:, k], fn)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-20)

def raster(X, Y, Z, T, S, zbuf=None, tid=None, bary=None, tri_offset=0):
    """X,Y pixel coords, Z depth (smaller = nearer). Fills zbuf (S,S), tid (S,S) int, bary (S,S,3)."""
    if zbuf is None:
        zbuf = np.full((S, S), np.inf); tid = np.full((S, S), -1, np.int64); bary = np.zeros((S, S, 3))
    for i, t in enumerate(T):
        xs, ys = X[t], Y[t]
        x0, x1 = int(max(0, np.floor(xs.min()))), int(min(S - 1, np.ceil(xs.max())))
        y0, y1 = int(max(0, np.floor(ys.min()))), int(min(S - 1, np.ceil(ys.max())))
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(d) < 1e-14: continue
        l0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
        l1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d; l2 = 1 - l0 - l1
        e = -1e-6
        ins = (l0 >= e) & (l1 >= e) & (l2 >= e)
        if not ins.any(): continue
        if Z is None: z = np.zeros_like(l0)
        else: z = l0 * Z[t[0]] + l1 * Z[t[1]] + l2 * Z[t[2]]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]; m = ins & (z < sub)
        if not m.any(): continue
        sub[m] = z[m]; tid[y0:y1 + 1, x0:x1 + 1][m] = i + tri_offset
        bary[y0:y1 + 1, x0:x1 + 1][m] = np.stack([l0, l1, l2], -1)[m]
    return zbuf, tid, bary

class Cam:
    def __init__(self, yaw_deg, cx=0.0067, cz=1.43, half=0.12, S=1024, pitch_deg=0.0):
        a = np.radians(yaw_deg); p = np.radians(pitch_deg)
        Rz = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
        Rx = np.array([[1, 0, 0], [0, np.cos(p), np.sin(p)], [0, -np.sin(p), np.cos(p)]])
        self.R = Rx @ Rz; self.cx, self.cz, self.half, self.S, self.yaw = cx, cz, half, S, yaw_deg
    def proj(self, V):
        P = (V - [self.cx, 0, self.cz]) @ self.R.T
        X = P[:, 0] / self.half * self.S / 2 + self.S / 2; Y = -P[:, 2] / self.half * self.S / 2 + self.S / 2
        return X, Y, P[:, 1]
    def viewdir(self):  # direction from the surface towards the camera, world
        return self.R.T @ np.array([0, -1.0, 0])
    def to_json(self): return dict(yaw=self.yaw, cx=self.cx, cz=self.cz, half=self.half, S=self.S, R=self.R.tolist())

def load_dump(path):
    d = dict(np.load(path)); d['T'] = tri_loops(d['ploop'], d['pn']); d['Tv'] = d['loopv'][d['T']]; return d
