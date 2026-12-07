# r22/audit.py : whole-head pixel audit r21x1 vs r22a (tmp/r22/o_*/w_*.png): changed px outside the two projected eye windows + per-view changed px at 640 -> tmp/r22/diff.json
# (192x192 native = 96x96 at 640, Astra's window, eye [+-.036,1.491,.095]) and per-view changed px at 640 (>12 summed RGB) -> tmp/r22/diff.json
import glob, os, json, numpy as np, cv2
CT = np.array([0.0, 1.445, 0.045]); OR = .4624
def proj(P, yaw, pitch, R):
    y, p = np.radians(yaw), np.radians(pitch); d = np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)]); f = -d
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); q = P - CT; return R / 2 + q @ r / OR * R, R / 2 - q @ u / OR * R
SH = {s['name']: s for s in json.load(open('tmp/r22/sh/_w.json'))}; res = {}; out_tot = 0
for f in sorted(glob.glob('tmp/r22/o_r22a/w_*.png')):
    n = os.path.basename(f)[:-4]; a = cv2.imread(f'tmp/r22/o_r21x1/{n}.png'); b = cv2.imread(f); s = SH[n]
    err = np.abs(a.astype(int) - b).max(2); m = np.zeros(err.shape, bool)
    for sd in (-1, 1):
        x, y = proj(np.array([sd * .036, 1.491, .095]), s['yaw'], s['pitch'], 1280); x, y = int(x), int(y); m[max(0, y - 76):y + 116, max(0, x - 96):x + 96] = 1
    a6, b6 = [cv2.resize(i, (640, 640), interpolation=cv2.INTER_AREA) for i in (a, b)]
    res[n] = dict(outside=int((err[~m] > 0).sum()), d640=int((np.abs(a6.astype(int) - b6).sum(2) > 12).sum())); out_tot += res[n]['outside']
json.dump(res, open('tmp/r22/diff.json', 'w'), indent=1)
print('views', len(res), 'outside-window changed px total', out_tot)
v = sorted(res.items(), key=lambda x: x[1]['d640']); print('d640 quantiles', [v[int(q * (len(v) - 1))][1]['d640'] for q in (0, .25, .5, .75, 1)])
for k, x in v: print(k, x['d640'], x['outside'])
