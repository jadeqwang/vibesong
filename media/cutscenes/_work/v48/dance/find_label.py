# find the small round sleeve label per frame: a dark ring enclosing a white disc with dark text, near the previous position
import cv2, numpy as np, sys, json
src, seed, out = sys.argv[1], tuple(map(float, sys.argv[2].split(','))), sys.argv[3]
cap = cv2.VideoCapture(src); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
res = []; prev = seed
order = list(range(len(F)))[::-1] if len(sys.argv) > 4 and sys.argv[4] == 'rev' else list(range(len(F)))
for k in order:
    f = F[k]
    x0, y0 = int(prev[0]) - 160, int(prev[1]) - 160
    x0 = max(0, x0); y0 = max(0, y0); reg = f[y0:y0 + 320, x0:x0 + 320]
    hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV); white = ((hsv[..., 1] < 50) & (hsv[..., 2] > 185)).astype(np.uint8)
    dark = (cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY) < 95).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(white, 8); best = None
    for i in range(1, n):
        a = st[i, 4]; w, h = st[i, 2], st[i, 3]
        if not (120 < a < 2600) or max(w, h) > 80 or min(w, h) < 9: continue
        m = (lab == i).astype(np.uint8)
        filled = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        cnts, _ = cv2.findContours(filled, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        if not cnts or len(cnts[0]) < 8: continue
        c = max(cnts, key=cv2.contourArea); hull = cv2.convexHull(c); ha = cv2.contourArea(hull)
        if ha < 1: continue
        solidity = cv2.contourArea(c) / ha
        (ex, ey), (MA, ma), ang = cv2.fitEllipse(c) if len(c) >= 5 else ((0, 0), (0, 0), 0)
        hullm = np.zeros_like(m); cv2.drawContours(hullm, [hull], -1, 1, -1)
        inner_dark = (dark & hullm & (1 - m)).sum() / max(1, hullm.sum())
        ring = cv2.dilate(hullm, np.ones((5, 5), np.uint8)) - hullm; ring_dark = (dark & ring).sum() / max(1, ring.sum())
        d = np.hypot(x0 + ex - prev[0], y0 + ey - prev[1])
        score = ring_dark * 2 + inner_dark * 3 - d / 120 + (0.3 if 0.25 < min(MA, ma) / max(MA, ma, 1) else -1)
        if inner_dark < 0.04 or ring_dark < 0.25: continue
        if best is None or score > best[0]: best = (score, x0 + ex, y0 + ey, MA, ma, ang, ring_dark, inner_dark, d)
    if best and best[8] < 110:
        prev = (best[1], best[2]); res.append(dict(k=k, x=best[1], y=best[2], MA=best[3], ma=best[4], ang=best[5], ring=round(best[6], 2), ink=round(best[7], 2), d=round(best[8], 1)))
    else:
        res.append(dict(k=k, x=None))
res.sort(key=lambda r: r['k']); json.dump(res, open(out, 'w'), indent=0)
for r in res: print(r)
