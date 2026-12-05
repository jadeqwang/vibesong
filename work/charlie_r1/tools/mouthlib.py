# mouthlib.py : copied 2026-12-05 by Opus interim 2 from work/jade_r15/tools/mouthlib.py (r20 mouth helpers, numpy only), unchanged
import numpy as np
def lip_gap(Vb, tri, mask, xs=None, y0=1.398, y1=1.420):
    """front-view (orthographic along z) scan of the closed lips: for each column x the y-interval between y0 and y1 NOT covered by any front-facing triangle of mask
    (= the open slit between the lips through which teeth / mouth interior show). returns xs, lo, hi (nan where the lips are sealed)"""
    xs = np.arange(-0.022, 0.0221, 0.00025) if xs is None else xs; P = Vb[tri]; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); c = P.mean(1)
    sel = mask & (fn[:, 2] > 0) & (np.abs(c[:, 0]) < 0.03) & (c[:, 1] > y0 - 0.01) & (c[:, 1] < y1 + 0.01) & (c[:, 2] > 0.08); Q = P[sel][:, :, :2]; lo = np.full(len(xs), np.nan); hi = lo.copy()
    for k, x in enumerate(xs):
        iv = []
        for q in Q[(Q[:, :, 0].min(1) <= x) & (Q[:, :, 0].max(1) >= x)]:
            ys = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                xa, xb = q[a, 0], q[b, 0]
                if (xa - x) * (xb - x) <= 0 and xa != xb: t = (x - xa) / (xb - xa); ys.append(q[a, 1] + t * (q[b, 1] - q[a, 1]))
            if len(ys) >= 2: iv.append((min(ys), max(ys)))
        iv.sort(); cur = y0; best = (0.0, np.nan, np.nan)
        for a, b in iv:
            if a > cur and min(a, y1) - cur > best[0] and cur > y0: best = (min(a, y1) - cur, cur, min(a, y1))
            cur = max(cur, b)
            if cur >= y1: break
        if best[0] > 2e-5: lo[k], hi[k] = best[1], best[2]
    return xs, lo, hi
