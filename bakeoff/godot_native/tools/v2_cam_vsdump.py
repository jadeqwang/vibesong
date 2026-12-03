# (v2) v2_bhv cameras (tools/v2_bhv_smoke.gd --vsdump) vs the engine's frame cameras at 120 Hz (world_v2a/hero_tracks.json cam[]), per shot
import json, numpy as np
D = json.load(open('out/bhv/v2_cam_vsdump.json')); H = json.load(open('../drop_oracle/world_v2a/hero_tracks.json'))
SH = [("C1", 94.2, 96.659), ("C2", 96.659, 98.292), ("C3", 98.292, 100.735), ("C4", 100.735, 101.0), ("F", 101.0, 101.9667), ("B1", 101.9667, 102.768), ("B2", 102.768, 103.581), ("FP", 103.581, 104.803), ("K", 104.803, 107.3)]
def fwd(q): x, y, z, w = q; return np.array([-(2 * (x * z + w * y)), -(2 * (y * z - w * x)), -(1 - 2 * (x * x + y * y))])
R = {s[0]: [0, 0.0, 0.0, 0.0, None] for s in SH}
for d, c in zip(D, H['cam']):
    t = float(d['t']); sh = next(s[0] for s in SH if s[1] - 1e-6 <= t < s[2] - 1e-6); r = R[sh]; r[0] += 1
    pe = float(np.abs(np.array(d['p']) - np.array(c['pos'])).max()); f0 = fwd(d['q']); f1 = np.array(c['tgt']) - np.array(c['pos'])
    de = float(np.degrees(np.arccos(np.clip(f0 @ f1 / np.linalg.norm(f0) / np.linalg.norm(f1), -1, 1))))
    if pe > r[1]: r[1] = pe; r[4] = round(t, 4)
    r[2] = max(r[2], de); r[3] = max(r[3], abs(d['fov'] - c['fov']))
for k, r in R.items(): print(f"{k}: {r[0]:4d} samples  pos {r[1]:.3g} u  dir {r[2]:.3g} deg  fov {r[3]:.3g}  (worst t {r[4]})")
