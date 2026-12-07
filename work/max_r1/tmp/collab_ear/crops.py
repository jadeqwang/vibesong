# collab_ear/crops.py RENDERDIR OUTDIR [half=192] : from 1280 renders write OUTDIR/wh/NAME.jpg (640 whole head) and
# OUTDIR/cr/NAME_{L|R}.jpg (2x crop, 2*half px square at native 1280 around the visible ear's root; both ears at |yaw|<=10).
import sys, os, glob, json
import numpy as np, cv2
RD, OD = sys.argv[1], sys.argv[2]; A = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a); H = int(A.get('half', 192))
EAR = {'L': np.array([0.080, 1.468, -0.005]), 'R': np.array([-0.080, 1.468, -0.005])}
CT = np.array([0.0, 1.445, 0.045]); OR = 0.4624
os.makedirs(f'{OD}/wh', exist_ok=True); os.makedirs(f'{OD}/cr', exist_ok=True)
def proj(P, yaw, pitch, R):
    y, p = np.radians(yaw), np.radians(pitch)
    d = np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)]); f = -d
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    q = P - CT; return R / 2 + q @ r / OR * R, R / 2 - q @ u / OR * R
shots = {}
for j in glob.glob(f'{RD}/../sh_*/b*.json') + glob.glob(f'{RD}/_shots*.json'):
    for s in json.load(open(j)): shots[s['name']] = s
for fn in sorted(glob.glob(f'{RD}/*.png')):
    n = os.path.basename(fn)[:-4]
    if n not in shots: continue
    s = shots[n]; im = cv2.imread(fn); R = im.shape[0]
    cv2.imwrite(f'{OD}/wh/{n}.jpg', cv2.resize(im, (R // 2, R // 2), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
    sides = ['L', 'R'] if abs(s['yaw']) <= 10 else (['L'] if s['yaw'] > 0 else ['R'])
    for sd in sides:
        x, y = proj(EAR[sd], s['yaw'], s['pitch'], R)
        x0 = int(np.clip(x - H, 0, R - 2 * H)); y0 = int(np.clip(y - H, 0, R - 2 * H))
        cv2.imwrite(f'{OD}/cr/{n}_{sd}.jpg', im[y0:y0 + 2 * H, x0:x0 + 2 * H], [cv2.IMWRITE_JPEG_QUALITY, 93])
