# print a hero's dump blocking: hip-mid xz, height, speed, heading, contacts every STEP s.   path.py <seg> <hero> [a b step]
import json, sys, numpy as np
seg, h = sys.argv[1], sys.argv[2]; a = float(sys.argv[3]) if len(sys.argv) > 3 else -1e9; b = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9; st = float(sys.argv[5]) if len(sys.argv) > 5 else 0.1
T = json.load(open(f'/home/jade/Documents/vibesong/bakeoff/act3_cast/takes/{seg}_{h}.json')); P = np.array(T['P']); ix = {n: i for i, n in enumerate(T['names'])}
t = T['t0'] + np.arange(len(P)) / T['fps']; hm = 0.5 * (P[:, ix['L_Hip']] + P[:, ix['R_Hip']]); fps = T['fps']
k = int(0.08 * fps); R = 3 * k + 1; ker = np.exp(-0.5 * (np.arange(-R, R + 1) / k) ** 2); ker /= ker.sum()
hs = np.stack([np.convolve(np.pad(hm[:, d], R, mode='edge'), ker, mode='valid') for d in range(3)], 1); v = np.gradient(hs[:, [0, 2]], axis=0) * fps
cL = np.array(T['contact']['L']['flag']); cR = np.array(T['contact']['R']['flag']); g = T.get('ground_track', {})
hl = P[:, ix['L_Hip']] - P[:, ix['R_Hip']]; face = np.degrees(np.arctan2(-hl[:, 2], hl[:, 0]))
for x in np.arange(max(a, t[0]), min(b, t[-1]) + 1e-9, st):
    i = int(np.argmin(abs(t - x))); sp = np.linalg.norm(v[i])
    print(f"{t[i]:7.3f} x {hm[i,0]:6.2f} z {hm[i,2]:6.2f} y {hm[i,1]:5.2f} v {sp:4.2f} hd {np.degrees(np.arctan2(v[i,0], v[i,1])):6.0f} face {face[i]:5.0f} c {cL[i]}{cR[i]} g {g.get('L',[0]*len(t))[i]:.2f}/{g.get('R',[0]*len(t))[i]:.2f}")
