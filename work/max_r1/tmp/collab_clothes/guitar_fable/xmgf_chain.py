# xmgf: Rapier settled chain -> strap centreline npy (160 pts, arc-length resampled, ends blended back onto the designed buttons).
# usage: xmgf_chain.py PHYS_IN.json PHYS_OUT.json OUT.npy
import sys, json, numpy as np
from scipy.interpolate import CubicSpline
i = json.load(open(sys.argv[1])); o = json.load(open(sys.argv[2])); C = np.array(o['chain'])
d0 = np.array(i['horn']) - C[0]; d1 = np.array(i['tail']) - C[-1]; n = len(C); t = np.linspace(0, 1, n)
C = C + np.clip(1 - t / 0.15, 0, 1)[:, None] * d0 + np.clip(1 - (1 - t) / 0.15, 0, 1)[:, None] * d1
L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; X = CubicSpline(L, C)(np.linspace(0, L[-1], 160))
for _ in range(4): X[1:-1] = 0.5 * X[1:-1] + 0.25 * (X[:-2] + X[2:])
np.save(sys.argv[3], X); print('CHAIN', sys.argv[3], 'len', round(float(np.linalg.norm(np.diff(X, axis=0), axis=1).sum()), 3), 'end shift mm', np.round(np.linalg.norm(d0) * 1000, 1), np.round(np.linalg.norm(d1) * 1000, 1))
