import numpy as np, sys
from plan import T, P, P0, prog, H, tA, S
m = (T >= float(sys.argv[1]) if len(sys.argv) > 1 else T >= 83.5) & (T <= 86.25)
VP = np.array([np.array(s['VP']).reshape(4, 4).T for s in S])[m]; PPU = np.array([np.mean([s['h'][n]['show']['ppu'] for n in H]) for s in S])[m]
Tm = T[m]; pr = {n: prog[n][m] for n in H}; Pm = {n: P[n][m] for n in H}; pre = {n: Tm < tA[n] for n in H}
d = np.array([0.42, 0.9]); d /= np.linalg.norm(d); r = np.array([d[1], -d[0]])
from plan import E0
W = {n: ((Pm[n][:, 0] - P0[n][0]) + 1j * (Pm[n][:, 1] - P0[n][1])) / complex(E0[n][0] - P0[n][0], E0[n][1] - P0[n][1]) for n in H}
ORDER = tuple(sys.argv[3].split(',')) if len(sys.argv) > 3 else ('max', 'jade', 'charlie')
def pos_of(E):
    out = {}
    for n in H:
        e = complex(E[n][0] - P0[n][0], E[n][1] - P0[n][1]); z = W[n] * e; p = np.stack([P0[n][0] + z.real, P0[n][1] + z.imag], 1); p[pre[n]] = Pm[n][pre[n]]; out[n] = p
    return out
def shx(p):
    X = np.stack([p[:, 0], np.full(len(p), 34.0), p[:, 1], np.ones(len(p))], 1); v = np.einsum('kij,kj->ki', VP, X); return (v[:, 0] / v[:, 3] + 1) * 480
ZL = float(__import__('os').environ.get('ZL', 20))
CP = np.array([s['cp'] for s in S])[m]; JW = (Tm >= 84.0) & (Tm <= 84.65)
NAT = {'jade': 84, 'charlie': 51, 'max': 60}
def pen(E):
    q = 0
    for n in H:
        dx, dz = E[n][0] - P0[n][0], E[n][1] - P0[n][1]; S = np.hypot(dx, dz) / NAT[n]
        q += 30 * max(0, SMIN[n] - S) + 30 * max(0, S - SMAX[n])  + max(0, abs(np.degrees(np.arctan2(dz, dx))) - 45)
    return q
SMIN = {'jade': 0.8, 'charlie': 0.6, 'max': float(__import__('os').environ.get('MSMIN', 0.6))}; SMAX = {'jade': float(__import__('os').environ.get('JSMAX', 1.4)), 'charlie': float(sys.argv[2]), 'max': float(sys.argv[2])}
def score(E):
    p = pos_of(E); tr = {n: p[n] @ r for n in H}; sh = {n: shx(p[n]) for n in H}
    g = []
    for a, b in zip(ORDER, ORDER[1:]): g.append(np.minimum(tr[b] - tr[a], (sh[b] - sh[a]) / PPU))
    g = np.minimum(*g); k = g.argmin(); spread = max(p[n][-1][0] for n in H) - min(p[n][-1][0] for n in H)
    zo = sum(np.clip(np.abs(p[n][:, 1]) - ZL, 0, None).max() for n in H); dj = np.hypot(CP[JW, 0] - p['jade'][JW, 0], CP[JW, 2] - p['jade'][JW, 1]).min(); return g[k] - 3 * zo - 2 * max(0, float(__import__('os').environ.get('DJ', 133)) - dj) - 0.1 * max(0, spread - float(sys.argv[4]) if len(sys.argv) > 4 else spread - 100) - pen(E), g[k], Tm[k], spread
rng = np.random.default_rng(1); best = None
for rs in range(40):
    E = {'jade': [rng.uniform(215, 330), rng.uniform(-30, 45)], 'charlie': [rng.uniform(220, 360), rng.uniform(-30, 45)], 'max': [rng.uniform(195, 300), rng.uniform(-30, 45)]}
    cur = score(E)[0]; step = 8
    while step > 0.5:
        imp = False
        for n in H:
            for i in (0, 1):
                for s in (-step, step):
                    E2 = {k: list(v) for k, v in E.items()}; E2[n][i] += s; v = score(E2)[0]
                    if v > cur: E, cur, imp = E2, v, True
        if not imp: step /= 2
    if best is None or cur > best[0]: best = (cur, {k: [round(x) for x in v] for k, v in E.items()}, score(E))
print(best)
