"""Classify the head-proof pixels that changed above the collar row (dressed TAG vs bare BARE renders, xcc).
Per changed px: what the BARE render shows there (hair = dark low-sat, skin = orange hue, background = light grey) and how far it
is above the collar row / from the garment ID mask. Writes view/pixclass_TAG.jpg (worst views, changed px circled in magenta).
usage: pixclass.py TAG BARE"""
import sys, glob, os, json, numpy as np, cv2
W = '/home/jade/Documents/vibesong/work/charlie_r1/metric/out/'; T, B = sys.argv[1:3]; tot = {}; crops = []
for f in sorted(glob.glob(W+T+'_id/head_*.png')):
    v = os.path.basename(f)[:-4]
    a = cv2.imread(W+T+'/'+v+'.png'); b = cv2.imread(W+B+'/'+v+'.png'); mid = cv2.imread(f).astype(int)
    garm = ((mid[..., 0]+mid[..., 2])//2-mid[..., 1]) > 60; gy = np.flatnonzero(garm.any(1)); top = int(gy[0]) if len(gy) else a.shape[0]
    d = np.abs(a.astype(int)-b.astype(int)).max(2) > 0; d[top:] = False
    if not d.any(): continue
    hsv = cv2.cvtColor(b, cv2.COLOR_BGR2HSV); L = b.mean(2)
    dist = cv2.distanceTransform((~garm).astype(np.uint8), cv2.DIST_L2, 3)
    ys, xs = np.nonzero(d); cls = []
    for y, x in zip(ys, xs):
        h, s, val = hsv[y, x]
        c = 'bg' if (s < 25 and L[y, x] > 170) else 'hair' if L[y, x] < 90 else 'skin' if (5 <= h <= 25 and s > 60) else 'mixed'
        cls.append(c)
    cls = np.array(cls); r = {k: int((cls == k).sum()) for k in ('hair', 'skin', 'bg', 'mixed')}
    r.update(n=int(d.sum()), rows_above_collar_max=int(top-ys.min()), garm_dist_px_max=round(float(dist[ys, xs].max()), 1),
             garm_dist_px_med=round(float(np.median(dist[ys, xs])), 1), maxdiff=int(np.abs(a.astype(int)-b.astype(int)).max(2)[d].max()))
    tot[v] = r
    if r['n'] >= 20:
        y0, y1 = max(ys.min()-40, 0), min(ys.max()+40, a.shape[0]); x0, x1 = max(xs.min()-60, 0), min(xs.max()+60, a.shape[1])
        def mark(im):
            im = im[y0:y1, x0:x1].copy()
            for y, x in zip(ys, xs): cv2.circle(im, (x-x0, y-y0), 3, (255, 0, 255), 1)
            return cv2.resize(im, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)
        ba, aa = cv2.resize(b[y0:y1, x0:x1], None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST), mark(a)
        cv2.putText(ba, v+' bare', (5, 20), 0, 0.6, (0, 0, 0), 2); cv2.putText(aa, 'dressed, changed px', (5, 20), 0, 0.6, (0, 0, 0), 2)
        crops.append(np.hstack([ba, np.full((ba.shape[0], 8, 3), 255, np.uint8), aa]))
for k, r in tot.items(): print('PIXCLASS', k, json.dumps(r))
s = {k: sum(r[k] for r in tot.values()) for k in ('n', 'hair', 'skin', 'bg', 'mixed')}; print('PIXCLASS total', s,
    'max rows above collar', max(r['rows_above_collar_max'] for r in tot.values()), 'max px from garment', max(r['garm_dist_px_max'] for r in tot.values()))
if crops:
    wmax = max(c.shape[1] for c in crops); crops = [np.pad(c, ((0, 6), (0, wmax-c.shape[1]), (0, 0)), constant_values=255) for c in crops]
    cv2.imwrite(f'view/pixclass_{T}.jpg', np.vstack(crops)[:4000], [cv2.IMWRITE_JPEG_QUALITY, 88])
