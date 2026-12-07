# r23/audit.py CAND [BASE=r23b] : whole-head pixel audit (r22/audit.py logic) tmp/r23/o_BASE vs o_CAND w_*.png: changed px outside the two projected
# eye windows (192x192 native) + per-view changed px at 640 (>12 summed RGB); blink strips: per strip changed px over the 9 frames at 200 px tiles.
# -> tmp/r23/diff_CAND.json
import sys, glob, os, json, numpy as np, cv2
C = sys.argv[1]; BS = sys.argv[2] if len(sys.argv) > 2 else 'r23b'; CT = np.array([0.0, 1.445, 0.045]); OR = .4624
def proj(P, yaw, pitch, R):
    y, p = np.radians(yaw), np.radians(pitch); d = np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)]); f = -d
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); q = P - CT; return R / 2 + q @ r / OR * R, R / 2 - q @ u / OR * R
SH = {s['name']: s for s in json.load(open('tmp/r23/sh/_w.json'))}; res = {}; out_tot = 0; mx = 0
for f in sorted(glob.glob(f'tmp/r23/o_{C}/w_*.png')):
    n = os.path.basename(f)[:-4]; a = cv2.imread(f'tmp/r23/o_{BS}/{n}.png'); b = cv2.imread(f); s = SH[n]
    err = np.abs(a.astype(int) - b).max(2); m = np.zeros(err.shape, bool); mx = max(mx, int(err.max()))
    for sd in (-1, 1):
        x, y = proj(np.array([sd * .036, 1.491, .095]), s['yaw'], s['pitch'], 1280); x, y = int(x), int(y); m[max(0, y - 76):y + 116, max(0, x - 96):x + 96] = 1
    a6, b6 = [cv2.resize(i, (640, 640), interpolation=cv2.INTER_AREA) for i in (a, b)]
    res[n] = dict(outside=int((err[~m] > 0).sum()), d640=int((np.abs(a6.astype(int) - b6).sum(2) > 12).sum())); out_tot += res[n]['outside']
strips = {}
for f in sorted(glob.glob(f'tmp/r23/o_{C}/b_*_c0.png')):
    n = os.path.basename(f)[:-7]; t = 0
    for c in range(9):
        a, b = [cv2.resize(cv2.imread(f'tmp/r23/o_{X}/{n}_c{c}.png'), (200, 200), interpolation=cv2.INTER_AREA) for X in (BS, C)]; t += int((np.abs(a.astype(int) - b).sum(2) > 12).sum())
    strips[n[2:]] = t
json.dump(dict(views=res, strips=strips), open(f'tmp/r23/diff_{C}.json', 'w'), indent=1)
keep = sorted(k for k, v in res.items() if v['d640'] >= 40)
print(C, 'views', len(res), 'outside px', out_tot, 'max err', mx, 'kept(>=40px@640)', len(keep), 'strips kept(>=40)', sum(v >= 40 for v in strips.values()), '/', len(strips))
import collections; K = collections.Counter(k.split('_')[1] for k in keep); print(' kept by closure', dict(K))
print(' strips', {k: v for k, v in strips.items()})
