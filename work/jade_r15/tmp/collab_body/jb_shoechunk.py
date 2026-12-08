# chunkier "dad sneaker" sole (coordinator 12-08): the lowest 30 mm of each shoe is stretched up 35 % (sole ~+10 mm, floor contact kept)
# and flared 6 % outward around each shoe's own centre. usage: jb_shoechunk.py IN.npz OUT.npz [k=v]
import sys, numpy as np
G = dict(np.load(sys.argv[1])); P = dict(band=0.03, up=0.35, flare=0.06)
for kv in sys.argv[3:]: k, v = kv.split('='); P[k] = float(v)
V = G['V'].copy(); zmin = V[:, 2].min()
h = np.clip(V[:, 2] - zmin, 0, P['band']); V[:, 2] += P['up'] * h
for s in (1, -1):
    m = np.sign(V[:, 0]) == s; c = V[m, :2].mean(0); w = 1 + P['flare'] * np.clip(1 - (V[m, 2] - zmin) / (P['band'] * (1 + P['up'])), 0, 1)
    V[m, :2] = c + (V[m, :2] - c) * w[:, None]
G['V'] = V; np.savez(sys.argv[2], **G); print('SHOECHUNK z', zmin.round(3), V[:, 2].max().round(3))
