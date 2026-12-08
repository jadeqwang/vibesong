# silhouette scaling of garment regions to the drawing (front widths -> x, profile depths -> y), per height slab.
# Blender frame (x right = image right in front view, y back = image right in profile view, z up).
import numpy as np
from scipy.ndimage import median_filter, gaussian_filter1d
import cam
def px2world_h(px, view):
    a = cam.A[view]; s = a['scale_render_to_drawing']; rx = (px - a['t'][0]) / s
    return (rx - cam.RES[0] / 2) * cam.ORTHO / cam.RES[1]     # screen-right metres
def world_h(Pb, view):
    """screen-right coordinate of Blender points"""
    return Pb[:, 0] if view == 'front' else Pb[:, 1]
def row_edges(mask, view, rows, cols):
    """per drawing row: leftmost / rightmost mask column inside cols (abs drawing px) -> world (lo, hi), nan if empty"""
    lo = np.full(len(rows), np.nan); hi = np.full(len(rows), np.nan)
    for i, r in enumerate(rows):
        c = np.flatnonzero(mask[r, cols[0]:cols[1]])
        if len(c) > 3: lo[i] = c[0] + cols[0]; hi[i] = c[-1] + cols[0]
    return px2world_h(lo, view), px2world_h(hi, view)
def clean(x, k=11, sig=3.0):
    ok = ~np.isnan(x); idx = np.arange(len(x))
    if ok.sum() < 2: return x
    x = np.interp(idx, idx[ok], x[ok]); x = median_filter(x, k, mode='nearest'); return gaussian_filter1d(x, sig, mode='nearest')
def scale_region(V, sel, z_t, lo_t, hi_t, axis, weight=None):
    """per z: map the model's [min, max] of V[sel, axis] (in a z slab) onto [lo_t(z), hi_t(z)]. z_t ascending."""
    V = V.copy(); idx = np.flatnonzero(sel); z = V[idx, 2]
    zb = np.linspace(z.min(), z.max(), 60); mlo = np.full(len(zb), np.nan); mhi = np.full(len(zb), np.nan)
    for i, zz in enumerate(zb):
        m = np.abs(z - zz) < max((zb[1] - zb[0]), 0.006)
        if m.sum() > 2: mlo[i] = V[idx[m], axis].min(); mhi[i] = V[idx[m], axis].max()
    mlo = clean(mlo, 5, 1.5); mhi = clean(mhi, 5, 1.5)
    ml = np.interp(z, zb, mlo); mh = np.interp(z, zb, mhi)
    tl = np.interp(z, z_t, lo_t); th = np.interp(z, z_t, hi_t)
    u = (V[idx, axis] - ml) / np.maximum(mh - ml, 1e-4)
    new = tl + u * (th - tl)
    w = 1.0 if weight is None else weight[idx]
    V[idx, axis] = V[idx, axis] + w * (new - V[idx, axis])
    return V
