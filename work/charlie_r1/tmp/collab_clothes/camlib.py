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
    pts = [uv, P.mean(1), (P[:, 0]+P[:, 1])/2, (P[:, 1]+P[:, 2])/2, (P[:, 2]+P[:, 0])/2]
    big = np.max(np.linalg.norm(P-np.roll(P, 1, 1), axis=2), 1) > 1.5
    Q = P[big]
    for a, b in [(.6, .2), (.2, .6), (.2, .2)]:
        pts.append(a*Q[:, 0]+b*Q[:, 1]+(1-a-b)*Q[:, 2])
    p = np.round(np.vstack(pts)).astype(int)
    ok = (p[:, 0] >= 0) & (p[:, 0] < shape[1]) & (p[:, 1] >= 0) & (p[:, 1] < shape[0])
    m = np.zeros(shape, np.uint8); m[p[ok, 1], p[ok, 0]] = 1
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool)


