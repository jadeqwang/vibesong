import json, math, itertools, numpy as np
D = json.load(open(__import__('os').environ.get('PJ','r15a.json'))); S = [s for s in D['samples'] if s['h'] and len(s['h']) == 3 and s['t'] <= 86.3]
H = ['jade', 'charlie', 'max']; T = np.array([s['t'] for s in S])
P = {n: np.array([[s['h'][n]['pel'][0], s['h'][n]['pel'][2]] for s in S]) for n in H}
E0 = {'jade': (250, 34), 'charlie': (340, -12), 'max': (300, 8)}; tA = {'jade': 82.044, 'charlie': 82.456, 'max': 82.044}
# P0 = position at tA ; progress along E0-P0 direction
prog = {}; P0 = {}
for n in H:
    i = np.argmin(abs(T - tA[n])); P0[n] = P[n][i]; d = np.array(E0[n]) - P0[n]; L = np.linalg.norm(d)
    prog[n] = np.clip(((P[n] - P0[n]) @ d) / L / L, -0.2, 1.2); prog[n][T < tA[n]] = 0
# show mapping per frame: affine sx = a x + b z + c from the 3 heroes (exact)
SH = []; PPU = []
for k, s in enumerate(S):
    A = np.array([[P[n][k][0], P[n][k][1], 1] for n in H]); y = np.array([(s['h'][n]['show']['lo'] + s['h'][n]['show']['hi']) / 2 for n in H])
    try: SH.append(np.linalg.solve(A, y))
    except Exception: SH.append(None)
    PPU.append(np.mean([s['h'][n]['show']['ppu'] for n in H]))
def evalE(E, verbose=False, t0=83.0):
    pos = {n: P0[n] + prog[n][:, None] * (np.array(E[n]) - P0[n]) for n in H}
    for n in H: pos[n][T < tA[n]] = P[n][T < tA[n]]
    worst = {}
    for a, b in [('jade', 'charlie'), ('charlie', 'max'), ('jade', 'max')]:
        tr = abs((0.9 * pos[a][:, 0] - 0.42 * pos[a][:, 1]) - (0.9 * pos[b][:, 0] - 0.42 * pos[b][:, 1]))
        sh = np.array([abs(SH[k][0] * (pos[a][k][0] - pos[b][k][0]) + SH[k][1] * (pos[a][k][1] - pos[b][k][1])) / PPU[k] if SH[k] is not None else 99 for k in range(len(T))])
        m = T >= t0; worst[a[0] + b[0]] = (tr[m].min(), T[m][tr[m].argmin()], sh[m].min(), T[m][sh[m].argmin()])
    return pos, worst
if __name__ == '__main__':
    pos, w = evalE(E0); print('r15a approx', {k: tuple(round(x, 2) for x in v) for k, v in w.items()})
    for t0 in [82.4, 82.8, 83.2, 83.6, 84.0, 84.4, 85.0, 85.6, 86.2]:
        k = np.argmin(abs(T - t0)); print(t0, {n[0]: round(float(prog[n][k]), 2) for n in H}, 'show a,b', None if SH[k] is None else np.round(SH[k][:2] / PPU[k], 2))
