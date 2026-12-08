# tiny CPU z-buffer viewer for checks (not a metric): view(parts, R(3x3 world->cam: x right, y down, z depth away), px per m, W, H, c0)
import numpy as np, cv2
def view(parts, R, S, W, H, c0=None, light=(0.3, -0.6, -0.75), ss=1):
    allv = np.concatenate([p['V'] for p in parts]); c0 = allv.mean(0) if c0 is None else np.asarray(c0)
    W2, H2 = W * ss, H * ss; S2 = S * ss
    zb = np.full((H2, W2), np.inf); img = np.full((H2, W2, 3), 235.0)
    L = np.array(light, float); L /= np.linalg.norm(L)
    for p in parts:
        X = (p['V'] - c0) @ R.T; xy = X[:, :2] * S2 + [W2 / 2, H2 / 2]; z = X[:, 2]
        F = p['F']; t = X[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nl = np.linalg.norm(n, axis=1) + 1e-15; n = n / nl[:, None]
        sh = 0.30 + 0.70 * np.abs(n @ L); col = np.array(p.get('rgb', (180, 180, 180)), float)
        P2 = xy[F]; lo = np.floor(P2.min(1)).astype(int); hi = np.ceil(P2.max(1)).astype(int)
        ok = (hi[:, 0] >= 0) & (lo[:, 0] < W2) & (hi[:, 1] >= 0) & (lo[:, 1] < H2) & (z[F].max(1) > -5)
        for k in np.flatnonzero(ok):
            x0, y0 = max(lo[k, 0], 0), max(lo[k, 1], 0); x1, y1 = min(hi[k, 0], W2 - 1), min(hi[k, 1], H2 - 1)
            if x1 < x0 or y1 < y0: continue
            a, b, c = P2[k]; gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-12: continue
            l0 = ((b[1] - c[1]) * (gx - c[0]) + (c[0] - b[0]) * (gy - c[1])) / d; l1 = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / d; l2 = 1 - l0 - l1
            m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
            if not m.any(): continue
            zz = l0 * z[F[k, 0]] + l1 * z[F[k, 1]] + l2 * z[F[k, 2]]
            sub = zb[y0:y1 + 1, x0:x1 + 1]; w = m & (zz < sub)
            sub[w] = zz[w]; img[y0:y1 + 1, x0:x1 + 1][w] = col * sh[k]
    img = np.clip(img, 0, 255).astype(np.uint8)[:, :, ::-1]
    return cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA) if ss > 1 else img
