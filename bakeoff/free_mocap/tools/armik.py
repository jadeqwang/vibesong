# free_mocap (round 2, Charlie fork): aim one arm (or leg: --chain Hip,Knee,Ankle --at T = foot-match a planted foot to the next segment) of a world take at a target track (two-bone IK on the take's global quats + positions)
# so a hand-off to a prop path authored against another body (here: the engine dump's right wrist, which the FX cap path starts / ends
# at) does not snap. The mocap arm motion stays everywhere else; the weight ramps in / out over each window.
#   .venv/bin/python -I bakeoff/free_mocap/tools/armik.py --take IN --out OUT --target DUMP_TAKE --side R --window T0 T1 T2 T3 [--window ...]
#   window = ramp-in start, full from, full to, ramp-out end (song time). The target = the DUMP take's wrist at the same song time.
import argparse, json, numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('--take', required=True); ap.add_argument('--out', required=True); ap.add_argument('--target', required=True)
ap.add_argument('--side', default='R'); ap.add_argument('--chain', default='Shoulder,Elbow,Wrist', help='e.g. Hip,Knee,Ankle for a leg'); ap.add_argument('--at', type=float, default=None, help='hold the target take\'s joint position at this song time (a planted foot spot)'); ap.add_argument('--window', type=float, nargs=4, action='append', required=True)
a = ap.parse_args()
T = json.load(open(a.take)); D = json.load(open(a.target))
ix = {k: i for i, k in enumerate(T['names'])}; S, E, W = (ix[f'{a.side}_{j}'] for j in a.chain.split(','))
P = np.array(T['P']); Q = np.array(T['Q']); t = T['t0'] + np.arange(len(P)) / T['fps']
DP = np.array(D['P']); dt = D['t0'] + np.arange(len(DP)) / D['fps']; DW = np.stack([np.interp(t if a.at is None else np.full(len(t), a.at), dt, DP[:, W, k]) for k in range(3)], 1)
if a.at is not None: DW[:, 1] = P[:, W, 1]   # planted-foot match: the spot in xz only, the take keeps its own sole height


def qmul(a_, b_):
    x1, y1, z1, w1 = a_; x2, y2, z2, w2 = b_
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def qbetween(u, v):   # shortest rotation u -> v (xyzw)
    u = u / np.linalg.norm(u); v = v / np.linalg.norm(v); c = np.cross(u, v); d = float(np.dot(u, v))
    q = np.array([c[0], c[1], c[2], 1.0 + d]); n = np.linalg.norm(q)
    return np.array([0, 0, 0, 1.0]) if n < 1e-8 else q / n


def wgt(x):
    w = 0.0
    for r0, f0, f1, r1 in a.window:
        if f0 <= x <= f1: w = max(w, 1.0)
        elif r0 < x < f0: u = (x - r0) / (f0 - r0); w = max(w, u * u * (3 - 2 * u))
        elif f1 < x < r1: u = (r1 - x) / (r1 - f1); w = max(w, u * u * (3 - 2 * u))
    return w


rep = []
for f in range(len(P)):
    w = wgt(t[f])
    if w <= 0: continue
    s, e, h = P[f, S].copy(), P[f, E].copy(), P[f, W].copy(); h0 = h.copy(); l1 = np.linalg.norm(e - s); l2 = np.linalg.norm(h - e)
    tgt = h + w * (DW[f] - h); d = tgt - s; L = np.linalg.norm(d); L = np.clip(L, abs(l1 - l2) + 1e-4, l1 + l2 - 1e-4); dn = d / np.linalg.norm(d)
    pole = (e - s) - np.dot(e - s, dn) * dn                      # keep the current elbow's bend plane
    pole = pole / np.linalg.norm(pole) if np.linalg.norm(pole) > 1e-6 else np.cross(dn, [0, 1, 0]) / max(np.linalg.norm(np.cross(dn, [0, 1, 0])), 1e-6)
    ca = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L); x = l1 * ca; y = np.sqrt(max(l1 * l1 - x * x, 0))
    e2 = s + dn * x + pole * y; h2 = s + dn * L
    r1 = qbetween(e - s, e2 - s); Q[f, S] = qmul(r1, Q[f, S])
    fore = qmul(r1, np.r_[h - e, 0.0]); fore = qmul(fore, r1 * np.array([-1, -1, -1, 1]))[:3]   # forearm after the shoulder turn
    r2 = qmul(qbetween(fore, h2 - e2), r1); Q[f, E] = qmul(r2, Q[f, E]); Q[f, W] = qmul(r2, Q[f, W])
    P[f, E] = e2; P[f, W] = h2
    rep.append((round(float(t[f]), 3), round(w, 2), round(float(np.linalg.norm(h0 - DW[f])) * 100, 1), round(float(np.linalg.norm(h2 - DW[f])) * 100, 1)))
Q /= np.linalg.norm(Q, axis=-1, keepdims=True)
T['P'] = P.round(5).tolist(); T['Q'] = Q.round(6).tolist(); T.setdefault('source', {})['armik'] = {'side': a.side, 'target': a.target, 'windows': a.window}
json.dump(T, open(a.out, 'w'))
for r in rep[::4]: print('ARMIK t %.3f w %.2f wrist->target %5.1f -> %5.1f cm' % r)
