"""Shared camera/raster helpers (xcc), same convention as camsolve.py / viewer.gd."""
import numpy as np, cv2
TGT = np.array([0.0, 0.83, 0.0])


def cam_axes(yaw, pitch, roll):
    y, p = np.radians(yaw), np.radians(pitch)
    z = np.array([np.sin(y)*np.cos(p), np.sin(p), np.cos(y)*np.cos(p)])
    x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); yv = np.cross(z, x)
    r = np.radians(roll)
    return np.cos(r)*x + np.sin(r)*yv, -np.sin(r)*x + np.cos(r)*yv


def project(V, yaw, pitch, roll, s, cx, cy):
    xa, ya = cam_axes(yaw, pitch, roll)
    d = V - TGT
    return np.c_[cx + s*(d @ xa), cy - s*(d @ ya)]


def raster(uv, F, shape, sc=1.0):
    """Silhouette by dense point splatting + 3x3 close (cv2.fillPoly on many overlapping triangles is even-odd:
    overlaps cancel). IoU .99 against per-triangle fillConvexPoly at half res."""
    uv = uv*sc; P = uv[F]
    pts = [uv[np.unique(F)], P.mean(1)]          # only referenced verts (primitives may carry unused verts)
    L = np.max(np.linalg.norm(P-np.roll(P, 1, 1), axis=2), 1)
    n = np.clip(np.ceil(L/0.8).astype(int), 1, 64)  # barycentric grid with spacing < 1 px per triangle
    for k in np.unique(n):
        Q = P[n == k]; t = np.arange(k+1)/k
        a, b = np.meshgrid(t, t); m_ = (a+b) <= 1+1e-9; a, b = a[m_], b[m_]
        pts.append((a[None, :, None]*Q[:, None, 0]+b[None, :, None]*Q[:, None, 1]+(1-a-b)[None, :, None]*Q[:, None, 2]).reshape(-1, 2))
    p = np.round(np.vstack(pts)).astype(int)
    ok = (p[:, 0] >= 0) & (p[:, 0] < shape[1]) & (p[:, 1] >= 0) & (p[:, 1] < shape[0])
    m = np.zeros(shape, np.uint8); m[p[ok, 1], p[ok, 0]] = 1
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool)


