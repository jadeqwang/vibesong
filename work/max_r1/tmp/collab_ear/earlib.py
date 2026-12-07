# collab_ear/earlib.py : shared camera projection + crop helpers
import os, json, glob, numpy as np, cv2
D = os.path.dirname(os.path.abspath(__file__))
EAR = {'L': np.array([0.080, 1.468, -0.005]), 'R': np.array([-0.080, 1.468, -0.005])}
CT = np.array([0.0, 1.445, 0.045]); OR = 0.4624; H = 192
def cam(yaw, pitch):
    y, p = np.radians(yaw), np.radians(pitch)
    d = np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)]); f = -d
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); return d, r, u
def proj(P, yaw, pitch, R, ct=CT, ortho=OR):
    d, r, u = cam(yaw, pitch); q = np.asarray(P) - ct
    return R / 2 + q @ r / ortho * R, R / 2 - q @ u / ortho * R
allsh = {}
for j in sorted(glob.glob(f'{D}/sh_*/b*.json')):
    for s in json.load(open(j)): allsh.setdefault(s['name'], s)
def box(n, R=1280):
    s = allsh[n]; sd = 'L' if s['yaw'] > 0 else 'R'
    x, y = proj(EAR[sd], s['yaw'], s['pitch'], R); x0 = int(np.clip(x - H, 0, R - 2 * H)); y0 = int(np.clip(y - H, 0, R - 2 * H))
    return x0, y0
def crop(d, n):
    im = cv2.imread(f'{d}/{n}.png'); x0, y0 = box(n, im.shape[0]); return im[y0:y0 + 2 * H, x0:x0 + 2 * H]
