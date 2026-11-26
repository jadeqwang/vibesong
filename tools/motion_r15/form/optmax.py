import sys
sys.argv = ['x', '83.4', '2.0', 'max,charlie,jade', '100']
import numpy as np
import opt2 as O
best = []
for mx in range(195, 231, 3):
    for mz in range(10, 61, 5):
        for cx in (245, 250, 258, 265):
            for cz in (-10, 0, 8, 15):
                E = {'jade': [305, -18], 'charlie': [cx, cz], 'max': [mx, mz]}
                p = O.pos_of(E); tr = {n: p[n] @ O.r for n in O.H}; sh = {n: O.shx(p[n]) for n in O.H}
                g1 = np.minimum(tr['charlie'] - tr['max'], (sh['charlie'] - sh['max']) / O.PPU); g2 = np.minimum(tr['jade'] - tr['charlie'], (sh['jade'] - sh['charlie']) / O.PPU)
                S = {n: np.hypot(E[n][0] - O.P0[n][0], E[n][1] - O.P0[n][1]) / O.NAT[n] for n in ('max', 'charlie')}
                if min(S.values()) < 0.5: continue
                best.append((min(g1.min(), g2.min()), round(g1.min(), 1), round(g2.min(), 1), E, {k: round(v, 2) for k, v in S.items()}))
best.sort(key=lambda b: -b[0]); [print(b) for b in best[:8]]
