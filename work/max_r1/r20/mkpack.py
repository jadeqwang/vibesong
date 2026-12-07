# r20/mkpack.py OUT BASEDIR CANDDIR mode=wh|cr seed=N names=a,b,.. : r19-style A/B pack (pairNN.jpg, 1 left | 2 right), p1/p2 sides swapped,
# exactly half the pairs pin-left in p1. wh = 640 whole head (1280 downsampled), cr = 2x ear crop (384 native around the visible ear -> 576).
# Key -> OUT/../keys/<pack>.json (outside the pack): {pairNN: {name, p1_left: 'A'(base)|'B'(cand), diff_px}}.
import sys, os, json, random, numpy as np, cv2
OUT, BD, CD = sys.argv[1:4]; A = dict(a.split('=', 1) for a in sys.argv[4:]); MODE = A['mode']; rnd = random.Random(int(A['seed']))
names = A['names'].split(','); EAR = {'L': np.array([0.080, 1.468, -0.005]), 'R': np.array([-0.080, 1.468, -0.005])}
CT = np.array([0.0, 1.445, 0.045]); OR = 0.4624; H = 192
def proj(P, yaw, pitch, R):
    y, p = np.radians(yaw), np.radians(pitch); d = np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)]); f = -d
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); q = P - CT; return R / 2 + q @ r / OR * R, R / 2 - q @ u / OR * R
SH = {s['name']: s for s in json.load(open(f'{os.path.dirname(BD.rstrip("/"))}/sh_aw4w/_shots.json'))}
def get(d, n):
    im = cv2.imread(f'{d}/{n}.png')
    if MODE == 'wh': return cv2.resize(im, (640, 640), interpolation=cv2.INTER_AREA)
    s = SH[n]; sd = 'L' if s['yaw'] > 0 else 'R'; x, y = proj(EAR[sd], s['yaw'], s['pitch'], im.shape[0])
    x0 = int(np.clip(x - H, 0, im.shape[0] - 2 * H)); y0 = int(np.clip(y - H, 0, im.shape[0] - 2 * H))
    return cv2.resize(im[y0:y0 + 2 * H, x0:x0 + 2 * H], (576, 576), interpolation=cv2.INTER_CUBIC)
rnd.shuffle(names); key = {}; pk = os.path.basename(OUT.rstrip('/')); os.makedirs(f'{os.path.dirname(OUT.rstrip("/"))}/keys', exist_ok=True)
for p in ('p1', 'p2'): os.makedirs(f'{OUT}/{p}', exist_ok=True)
for i, n in enumerate(names):
    a, b = get(BD, n), get(CD, n); L = 'AB'[i % 2]; im = {'A': a, 'B': b}
    key[f'pair{i:02d}'] = dict(name=n, p1_left=L, diff_px=int((np.abs(a.astype(int) - b).sum(2) > 12).sum()))
    for p, left in (('p1', L), ('p2', 'B' if L == 'A' else 'A')):
        l, r = im[left], im['B' if left == 'A' else 'A']; row = np.hstack([l, np.full((l.shape[0], 12, 3), 255, np.uint8), r])
        lab = np.full((30, row.shape[1], 3), 255, np.uint8)
        cv2.putText(lab, '1', (l.shape[1] // 2, 23), 0, .8, (0, 0, 0), 2); cv2.putText(lab, '2', (l.shape[1] + 12 + l.shape[1] // 2, 23), 0, .8, (0, 0, 0), 2)
        cv2.imwrite(f'{OUT}/{p}/pair{i:02d}.jpg', np.vstack([lab, row]), [cv2.IMWRITE_JPEG_QUALITY, 92])
json.dump(key, open(f'{os.path.dirname(OUT.rstrip("/"))}/keys/{pk}.json', 'w'), indent=1); print(pk, len(names))
