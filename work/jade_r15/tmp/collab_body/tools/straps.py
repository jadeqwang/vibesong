# drawn pants straps / buckles -> parametric world bands per view (no texture projection): each band = rows of (z, u_centre, half_width)
# with u = screen-right metres of its view (front +x, profile +y, back -x). usage: straps.py OUT.json
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cam, seg, silfit as sf
from scipy.ndimage import median_filter
M = seg.seg(); out = []
for v in ('front', 'profile', 'back'):
    x0, x1 = cam.PANEL[v]
    for cls, minA in (('orange', 120), ('black', 40)):
        m = np.zeros_like(M[cls]); m[405:880, x0:x1] = M[cls][405:880, x0:x1]
        if cls == 'black':   # buckles only: dark blobs touching a strap (dilated orange), not belt / pocket shadows
            m &= cv2.dilate(M['orange'].astype(np.uint8), np.ones((9, 9))) > 0; m[:440] = False
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 7))) 
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        for i in range(1, n):
            if st[i, 4] < minA: continue
            rows = np.arange(st[i, 1], st[i, 1] + st[i, 3]); c = []; h = []
            for r in rows:
                cc = np.flatnonzero(lab[r] == i)
                c.append((cc[0] + cc[-1]) / 2 if len(cc) else np.nan); h.append((cc[-1] - cc[0] + 1) / 2 if len(cc) else np.nan)
            c = np.array(c); h = np.array(h); ok = ~np.isnan(c)
            c = np.interp(rows, rows[ok], c[ok]); h = np.interp(rows, rows[ok], h[ok])
            c = median_filter(c, 9, mode='nearest'); hw = float(np.median(h))
            if cls == 'orange' and st[i, 3] > 30:   # straps: straight segments -> fit a line per component
                p = np.polyfit(rows, c, 1); c = np.polyval(p, rows)
            u = sf.px2world_h(c, v); hwm = hw * cam.mm_per_px(v) / 1000 if 'mm_per_drawing_px' in cam.A[v] else None
            if hwm is None: hwm = abs(float(sf.px2world_h(c[0] + hw, v) - u[0]))
            z = np.array([cam.y_of_row(r, v) for r in rows])
            out.append(dict(view=v, cls=cls, area=int(st[i, 4]), z=z[::-1].round(4).tolist(), u=u[::-1].round(4).tolist(), hw=round(hwm, 4)))
json.dump(out, open(sys.argv[1], 'w'))
for o in out: print(o['view'], o['cls'], o['area'], 'z', o['z'][0], o['z'][-1], 'u', o['u'][0], o['u'][-1], 'hw', o['hw'])
