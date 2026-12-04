# fm3: scale a take's horizontal TRAVEL over a window (the body is translated, limbs untouched): new hip xz = hip(t_a) + integral of
# k(t) * hip xz velocity, k ramped (smoothstep) from 1 to K over [a, a + ramp] and back to 1 over [b - ramp, b] (b = end: stays K).
# For a fast mocap move whose momentum carries further than the scene allows (Mixamo running vault: 3 m of flight -> a 1.7 m hop up).
# Planted feet slide in the result: retarget.py's contact locks pin them.
#   .venv/bin/python bakeoff/free_mocap/tools/take_travel_scale.py IN OUT --k 0.52 --from 0.35 --ramp 0.15 [--to b]
import json, argparse, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--k', type=float, required=True)
ap.add_argument('--from', dest='a', type=float, required=True); ap.add_argument('--to', dest='b', type=float, default=None); ap.add_argument('--ramp', type=float, default=0.15)
A = ap.parse_args(); T = json.load(open(A.inp)); P = np.array(T['P']); ix = {n: i for i, n in enumerate(T['names'])}; fps = T['fps']
t = T.get('t0', 0.0) + np.arange(len(P)) / fps
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
w = ss((t - A.a) / A.ramp) * (1.0 if A.b is None else 1 - ss((t - (A.b - A.ramp)) / A.ramp)); k = 1 - (1 - A.k) * w
hm = 0.5 * (P[:, ix['L_Hip']] + P[:, ix['R_Hip']])[:, [0, 2]]; v = np.diff(hm, axis=0)
new = np.vstack([hm[:1], hm[:1] + np.cumsum(v * k[1:, None], axis=0)])
P[:, :, 0] += (new - hm)[:, 0, None]; P[:, :, 2] += (new - hm)[:, 1, None]
T['P'] = P.round(5).tolist(); T.setdefault('source', {})['travel_scale'] = {'k': A.k, 'from': A.a, 'to': A.b, 'ramp': A.ramp, 'src': A.inp}
json.dump(T, open(A.out, 'w')); print('TRAVEL_SCALE', A.out, 'travel', round(float(np.linalg.norm(hm[-1] - hm[0])), 2), '->', round(float(np.linalg.norm(new[-1] - new[0])), 2))
