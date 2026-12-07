# r27/audit.py CAND (copy of r26/audit.py: tmp/r27, base r27b=r26x1, far turn strips 50-64/2). Orig: r26/audit.py CAND [BASE=r27b] (from r25/audit.py, tmp/r26): whole-head changed px outside the two projected eye windows (192x192 and the 300x240 wide window)
# + per-view changed px at 640 (>12 summed RGB) + 2x eye crop (mkpack ey); blink strips (b_, 9 frames) and far turn strips (t_, 50-64/2, 8 frames) at 200 px tiles.
# Also max abs diff overall, and d640 split by pitch for open c0 views (aw11far gate check). -> tmp/r27/diff_CAND.json
import sys, glob, os, json, collections, numpy as np, cv2
C = sys.argv[1]; BS = sys.argv[2] if len(sys.argv) > 2 else 'r27b'; CT = np.array([0.0, 1.445, 0.045]); OR = .4624; EYE = np.array([0.0, 1.491, 0.095]); H = 224
def proj(P, yaw, pitch, R):
    y, p = np.radians(yaw), np.radians(pitch); d = np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)]); f = -d
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); q = P - CT; return R / 2 + q @ r / OR * R, R / 2 - q @ u / OR * R
SH = {s['name']: s for s in json.load(open('tmp/r27/sh/_w.json'))}; res = {}; out_tot = 0; ow = 0; mx = 0
def d12(a, b): return int((np.abs(a.astype(int) - b).sum(2) > 12).sum())
fs = sorted(glob.glob(f'tmp/r27/o_{C}/w_*.png')); assert len(fs) == len(SH) - 1, len(fs)
for f in fs:
    n = os.path.basename(f)[:-4]; a = cv2.imread(f'tmp/r27/o_{BS}/{n}.png'); b = cv2.imread(f); s = SH[n]
    err = np.abs(a.astype(int) - b).max(2); m = np.zeros(err.shape, bool); m2 = np.zeros(err.shape, bool); mx = max(mx, int(err.max()))
    for sd in (-1, 1):
        x, y = proj(np.array([sd * .036, 1.491, .095]), s['yaw'], s['pitch'], 1280); x, y = int(x), int(y); m[max(0, y - 76):y + 116, max(0, x - 96):x + 96] = 1; m2[max(0, y - 100):y + 140, max(0, x - 150):x + 150] = 1
    a6, b6 = [cv2.resize(i, (640, 640), interpolation=cv2.INTER_AREA) for i in (a, b)]
    x, y = proj(EYE, s['yaw'], s['pitch'], 1280); x0 = int(np.clip(x - H, 0, 1280 - 2 * H)); y0 = int(np.clip(y - H + 30, 0, 1280 - 2 * H))
    res[n] = dict(outside=int((err[~m] > 0).sum()), outside_wide=int((err[~m2] > 0).sum()), d640=d12(a6, b6), crop=d12(a[y0:y0 + 2 * H, x0:x0 + 2 * H], b[y0:y0 + 2 * H, x0:x0 + 2 * H]), maxerr=int(err.max())); out_tot += res[n]["outside"]; ow += res[n]["outside_wide"]
def strip(pat, frames):
    out = {}
    for n in sorted({os.path.basename(f).rsplit('_', 1)[0] for f in glob.glob(f'tmp/r27/o_{C}/{pat}')}):
        t = 0
        for fr in frames:
            a, b = [cv2.resize(cv2.imread(f'tmp/r27/o_{X}/{n}_{fr}.png'), (200, 200), interpolation=cv2.INTER_AREA) for X in (BS, C)]; t += d12(a, b)
            mxs[0] = max(mxs[0], int(np.abs(cv2.imread(f'tmp/r27/o_{BS}/{n}_{fr}.png').astype(int) - cv2.imread(f'tmp/r27/o_{C}/{n}_{fr}.png')).max()))
        out[n[2:]] = t
    return out
mxs = [0]
strips = strip('b_*_c0.png', [f'c{c}' for c in range(9)]); turns = strip('t_*_y050.png', [f'y{y:03d}' for y in range(50, 65, 2)])
pit = collections.defaultdict(int)
for k, v in res.items():
    if k.startswith('w_c0_'): pit[k.split('_p')[1]] += v['d640']
json.dump(dict(views=res, strips=strips, turns=turns, c0_by_pitch=pit), open(f'tmp/r27/diff_{C}.json', 'w'), indent=1)
keep = sorted(k for k, v in res.items() if v['d640'] >= 40); K = collections.Counter(k.split('_')[1] for k in keep)
print(C, 'vs', BS, 'views', len(res), 'outside px (192 window)', out_tot, 'outside wide (300x240)', ow, 'max err whole', mx, 'max err strips', mxs[0], 'kept(>=40px@640)', len(keep), dict(K), 'crop>=40', sum(v['crop'] >= 40 for v in res.values()),
      'blink strips >=40', sum(v >= 40 for v in strips.values()), '/', len(strips), 'far turn strips >=40', sum(v >= 40 for v in turns.values()), '/', len(turns), 'c0 d640 by pitch', dict(pit))
print(' d640', {k: v['d640'] for k, v in res.items() if v['d640']})
print(' strips', {k: v for k, v in strips.items() if v}); print(' turns', {k: v for k, v in turns.items() if v})
