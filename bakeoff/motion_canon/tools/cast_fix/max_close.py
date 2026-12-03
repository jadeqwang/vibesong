# cast_fix mc2 (Max): add a "close" shot (front-right 3/4, tracking the smoothed Spine2 from the candidate's pose dump) to
# godot/shots_<cand>.json, for right-arm + strap before/after crops.   .venv/bin/python tools/cast_fix/max_close.py <cand> [--from-dump <cand>]
import sys, json, os, math, argparse, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap = argparse.ArgumentParser(); ap.add_argument('cand'); ap.add_argument('--from-dump'); ap.add_argument('--dist', type=float, default=1.8)
ap.add_argument('--az', type=float, default=35.0, help='deg from the facing direction toward the strumming (right) side'); ap.add_argument('--fov', type=float, default=27.0); ap.add_argument('--name', default='close')
a = ap.parse_args()
d = json.load(open(f'{R}/out/{a.from_dump or a.cand}.pose.json')); c = d['characters']['max']; J = c['joints']
P = np.array(c['pos']); t = np.array(c['t']); j = {n: i for i, n in enumerate(J)}
S2 = P[:, j['Spine2']]; H = P[:, j['Hips']]; LA = P[:, j['LeftArm']]; RA = P[:, j['RightArm']]
fps = 30; tc = np.arange(t[0], t[-1] + 1e-6, 1 / fps)
def box(v, w):
    w = max(1, int(w)); k = np.ones(w) / w; return np.convolve(np.pad(v, (w // 2, w - 1 - w // 2), mode='edge'), k, 'valid')
tgt = np.stack([box(np.interp(tc, t, 0.85 * S2[:, i] + 0.15 * H[:, i]), 0.6 * fps) for i in range(3)], 1)
lf = LA - RA; lf[:, 1] = 0; lf = np.stack([box(np.interp(tc, t, lf[:, i]), 1.0 * fps) for i in range(3)], 1); lf /= np.linalg.norm(lf, axis=1)[:, None]
up = np.array([0, 1.0, 0]); fwd = np.cross(lf, up)      # left x up = forward
az = math.radians(a.az); dirv = math.cos(az) * fwd - math.sin(az) * lf    # toward the right side
pos = tgt + a.dist * dirv + np.array([0, 0.12, 0]); qs = []
for p, g in zip(pos, tgt):
    z = p - g; z /= np.linalg.norm(z); x = np.cross(up, z); x /= np.linalg.norm(x); y = np.cross(z, x)
    m = np.stack([x, y, z], 1); w = math.sqrt(max(1e-9, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    qs.append([float((m[2, 1] - m[1, 2]) / (4 * w)), float((m[0, 2] - m[2, 0]) / (4 * w)), float((m[1, 0] - m[0, 1]) / (4 * w)), float(w)])
sp = f'{R}/godot/shots_{a.cand}.json'; s = json.load(open(sp))
s['shots'][a.name] = {'mode': 'track', 't': [float(v) for v in tc], 'pos': pos.tolist(), 'quat_xyzw': qs, 'fov_y_deg': [a.fov] * len(tc), 'near': 0.05, 'far': 300}
json.dump(s, open(sp, 'w')); print(a.name, 'shot ->', sp, len(tc), 'keys')
