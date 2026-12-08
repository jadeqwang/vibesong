import numpy as np
def raster_field(tris_uvpx, tris_vals, shape, pad=1.5):
    """xmc106: rasterise per-corner values (n,3,k) over triangles given in texel px (n,3,2) by barycentric interpolation.
    Pass 1 writes a pad-texel linear extrapolation margin (mip/bilinear padding), pass 2 the exact interiors on top, so no
    texel takes a neighbour's value and shared edges interpolate identically from both sides (clean continuous stripes)."""
    H, W = shape; k = tris_vals.shape[2]; out = np.full((H, W, k), np.nan, np.float64); hit = np.zeros((H, W), bool)
    for strict in (False, True):
        for q, v in zip(tris_uvpx, tris_vals):
            x0, y0 = np.floor(q.min(0) - pad).astype(int); x1, y1 = np.ceil(q.max(0) + pad).astype(int)
            x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
            if x1 < x0 or y1 < y0: continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            T = np.array([[q[0, 0] - q[2, 0], q[1, 0] - q[2, 0]], [q[0, 1] - q[2, 1], q[1, 1] - q[2, 1]]]); dt = np.linalg.det(T)
            if abs(dt) < 1e-9: continue
            Ti = np.linalg.inv(T); dx = xs - q[2, 0]; dy = ys - q[2, 1]
            l0 = Ti[0, 0] * dx + Ti[0, 1] * dy; l1 = Ti[1, 0] * dx + Ti[1, 1] * dy; l2 = 1 - l0 - l1
            if strict: m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
            else:
                # inside or within pad px of the triangle (edge distance in px ~ barycentric * altitude)
                alt = np.array([abs(dt) / max(np.linalg.norm(q[(i + 1) % 3] - q[(i + 2) % 3]), 1e-9) for i in range(3)])
                m = (l0 * alt[0] >= -pad) & (l1 * alt[1] >= -pad) & (l2 * alt[2] >= -pad) & ~hit[y0:y1 + 1, x0:x1 + 1]
            if not m.any(): continue
            val = l0[..., None] * v[0] + l1[..., None] * v[1] + l2[..., None] * v[2]
            sub = out[y0:y1 + 1, x0:x1 + 1]; sub[m] = val[m]
            if strict: hit[y0:y1 + 1, x0:x1 + 1] |= m
    return out, hit
