# print a swap take's hips (world xz), speed, facing, contacts every STEP s:  takepath.py <takes/<id>.final.json> [a b step]
import json, sys, numpy as np
T = json.load(open(sys.argv[1])); a = float(sys.argv[2]) if len(sys.argv) > 2 else -1e9; b = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9; st = float(sys.argv[4]) if len(sys.argv) > 4 else 0.1
P = np.array(T['P']); ix = {n: i for i, n in enumerate(T['names'])}; fps = T['fps']; t = T['t0'] + np.arange(len(P)) / fps
hm = 0.5 * (P[:, ix['L_Hip']] + P[:, ix['R_Hip']]); v = np.linalg.norm(np.gradient(hm[:, [0, 2]], axis=0), axis=1) * fps
hl = P[:, ix['L_Hip']] - P[:, ix['R_Hip']]; face = np.degrees(np.arctan2(-hl[:, 2], hl[:, 0])); cL = T['contact']['L']['flag']; cR = T['contact']['R']['flag']
for x in np.arange(max(a, t[0]), min(b, t[-1]) + 1e-9, st):
    i = int(np.argmin(abs(t - x))); print(f'{t[i]:7.3f} x {hm[i,0]:6.2f} z {hm[i,2]:6.2f} y {hm[i,1]:5.2f} v {v[i]:4.2f} face {face[i]:6.0f} c {cL[i]}{cR[i]}')
