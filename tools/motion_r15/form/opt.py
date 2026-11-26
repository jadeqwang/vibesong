import json, numpy as np, itertools
from plan import T, P, P0, prog, H, tA, S
VP = [np.array(s['VP']).reshape(4, 4).T for s in S]
def proj(M, x, z, y=34):
    v = M @ np.array([x, y, z, 1.0]); return (v[0] / v[3] + 1) * 480, v[3]
def trio_sx(pos, k):
    c = np.mean([pos[n][k] for n in H], axis=0); d = np.array([0.42, 0.08, 0.9]); d /= np.linalg.norm(d)
    r = np.array([d[2], 0, -d[0]]); r /= np.linalg.norm(r)  # right vector
    return {n: ((pos[n][k][0] - c[0]) * r[0] + (pos[n][k][1] - c[1]) * r[2]) for n in H}
def score(E, t0=83.5, order=('max', 'jade', 'charlie'), verbose=False):
    pos = {n: P0[n] + prog[n][:, None] * (np.array(E[n]) - P0[n]) for n in H}
    for n in H: pos[n][T < tA[n]] = P[n][T < tA[n]]
    worst = []
    for k in range(len(T)):
        if T[k] < t0 or T[k] > 86.25: continue
        tr = trio_sx(pos, k); sh = {}; 
        for n in H:
            x, w = proj(VP[k], pos[n][k][0], pos[n][k][1]); sh[n] = (x, w)
        ppu = np.mean([S[k]['h'][n]['show']['ppu'] for n in H])
        for a, b in zip(order, order[1:]):
            g1 = tr[b] - tr[a]; g2 = (sh[b][0] - sh[a][0]) / ppu
            worst.append((min(g1, g2), T[k], g1, g2, a + b))
    worst.sort(); return worst[0], pos
if __name__ == '__main__':
    best = []
    for ej in itertools.product(range(215, 266, 5), range(-10, 61, 10)):
        for ec in itertools.product(range(260, 361, 10), range(-40, 11, 10)):
            for em in itertools.product(range(195, 261, 5), range(0, 61, 10)):
                E = {'jade': ej, 'charlie': ec, 'max': em}
                # S feasibility: travel / natural (jade 95*?); keep max travel S>=0.45
                w, pos = score(E); spread = pos['charlie'][-1][0] - pos['max'][-1][0]
                best.append((w[0] - 0.05 * max(0, spread - 90), w, E, spread))
    best.sort(key=lambda b: -b[0])
    for b in best[:15]: print(round(b[0], 1), [round(x, 2) if isinstance(x, float) else x for x in b[1]], b[2], round(b[3]))
