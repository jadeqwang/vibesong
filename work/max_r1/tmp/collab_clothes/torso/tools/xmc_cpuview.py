# Quick CPU shaded preview of the glb Body (painter's algorithm, Lambert), for torso shape checks only (not a metric).
# usage: xmc_cpuview.py OUT.jpg A.glb [B.glb ...]  -> rows = glbs, cols = front / q34 / side / back, crop z 0.85-1.45
import sys, numpy as np, cv2
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from xmc_glb import GLB
def load(p):
    g = GLB(p); pr = g.J['meshes'][0]['primitives'][0]
    P = g.get(pr['attributes']['POSITION']).astype(float); F = g.get(pr['indices']).reshape(-1, 3)
    return np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1), F
def view(V, F, yaw, S=700, z0=0.85, z1=1.45):
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); X = V @ R.T
    W = int(0.62 * S); H = int((z1 - z0) * S); img = np.full((H, W, 3), 235, np.uint8)
    t = X[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    vis = n[:, 1] < 0                                           # facing camera (camera at -Y)
    L = np.array([-0.4, -0.8, 0.45]); L /= np.linalg.norm(L)
    sh = np.clip(n @ -(-L), 0, 1); sh = np.clip(-(n @ L) * -1, 0, 1)
    sh = np.clip(n @ np.array([0.35, -0.8, 0.5]) / 1.0, 0, 1)
    sh = np.clip(-(n @ np.array([-0.35, 0.8, -0.5])), 0, 1)
    order = np.argsort(-t[:, :, 1].mean(1))                     # far first
    for k in order:
        if not vis[k]: continue
        p = np.stack([t[k, :, 0] * S + W / 2, (z1 - t[k, :, 2]) * S], 1)
        col = int(60 + 180 * sh[k]); cv2.fillPoly(img, [np.round(p * 4).astype(np.int32)], (col, col, col + 10), shift=2)
    return img
out = sys.argv[1]; rows = []
for p in sys.argv[2:]:
    V, F = load(p); rows.append(np.hstack([view(V, F, y) for y in (0, -30, -90, 180)]))
cv2.imwrite(out, np.vstack(rows)); print('VIEW', out)
