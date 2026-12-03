# peak hip acceleration / speed and final facing of a swap take in a window: acc.py <spec id> <a> <b>
import json, sys, numpy as np
T = json.load(open(f'takes/{sys.argv[1]}.final.json')); a, b = float(sys.argv[2]), float(sys.argv[3])
P = np.array(T['P']); ix = {n: i for i, n in enumerate(T['names'])}; t = T['t0'] + np.arange(len(P)) / T['fps']; fps = T['fps']
h = 0.5 * (P[:, ix['L_Hip']] + P[:, ix['R_Hip']])[:, [0, 2]]; k = int(0.05 * fps); R = 3 * k + 1; g = np.exp(-0.5 * (np.arange(-R, R + 1) / k) ** 2); g /= g.sum()
hs = np.stack([np.convolve(np.pad(h[:, d], R, mode='edge'), g, mode='valid') for d in range(2)], 1); v = np.gradient(hs, axis=0) * fps; sp = np.linalg.norm(v, axis=1)
ac = np.gradient(sp) * fps; m = (t >= a) & (t <= b); hl = P[:, ix['L_Hip']] - P[:, ix['R_Hip']]; f = np.degrees(np.arctan2(-hl[:, 2], hl[:, 0]))
print(f'{sys.argv[1]} {a}-{b}: peak speed {sp[m].max():.2f} m/s @ {t[m][np.argmax(sp[m])]:.2f}, peak decel {-ac[m].min():.1f} m/s2 @ {t[m][np.argmin(ac[m])]:.2f}, peak acc {ac[m].max():.1f}, facing end {f[m][-1]:.0f}')
