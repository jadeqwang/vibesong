# free_mocap: limit knee splay in a playthru take (e.g. CMU 69_70's deep squat: the actor's rear knee opens ~50 cm sideways, which on
# Jade's baggy trousers reads as the legs "going out"). Per leg and frame: the knee's swing angle phi about the hip->ankle axis, measured
# from the pelvis-forward direction (+ = toward that leg's outside). Where phi > --max-deg the thigh + shank are turned back about the
# hip->ankle axis to --max-deg (ankle / foot positions and the foot's global rotation unchanged; hip, ankle, pelvis untouched), eased by a
# smooth weight so nothing pops. Only frames where the knee is bent more than --min-bend degrees are touched.
#   .venv/bin/python bakeoff/free_mocap/tools/knee_in.py IN.take.json OUT.take.json [--max-deg 25] [--min-bend 30] [--from a --to b]
import json, argparse, numpy as np


def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def axang(ax, th):
    h = th / 2; return np.concatenate([ax * np.sin(h)[:, None], np.cos(h)[:, None]], 1)


def qmul(a, b):
    x1, y1, z1, w1 = a.T; x2, y2, z2, w2 = b.T
    return np.stack([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
                     w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2], 1)


def qrot(q, v):
    u = q[:, :3]; w = q[:, 3:]; return v + 2 * np.cross(u, np.cross(u, v) + w * v)


ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--max-deg', type=float, default=25.0)
ap.add_argument('--min-bend', type=float, default=30.0); ap.add_argument('--from', dest='a', type=float, default=None); ap.add_argument('--to', dest='b', type=float, default=None)
A_ = ap.parse_args()
T = json.load(open(A_.inp)); P = np.array(T['P']); Q = np.array(T['Q']); n = T['names']; ix = {k: i for i, k in enumerate(n)}; fps = T['fps']
t = T.get('t0', 0.0) + np.arange(len(P)) / fps
gate = np.ones(len(P))
if A_.a is not None: gate *= np.clip((t - A_.a) / 0.15, 0, 1)
if A_.b is not None: gate *= np.clip((A_.b - t) / 0.15, 0, 1)
Lax = P[:, ix['L_Hip']] - P[:, ix['R_Hip']]; Lax[:, 1] = 0; Lax = nrm(Lax); fwd = np.cross(Lax, [0, 1.0, 0])
rep = {}
for s, side in (('L', 1.0), ('R', -1.0)):
    H, K, A = P[:, ix[s + '_Hip']], P[:, ix[s + '_Knee']], P[:, ix[s + '_Ankle']]
    ax = nrm(A - H); fp = nrm(fwd - np.sum(fwd * ax, 1)[:, None] * ax); kp = nrm((K - H) - np.sum((K - H) * ax, 1)[:, None] * ax)
    out_dir = np.cross(ax, fp)                                    # perpendicular to forward in the swing plane
    phi = np.degrees(np.arctan2(np.sum(np.cross(fp, kp) * ax, 1), np.sum(fp * kp, 1)))
    # orient so + = toward the leg's outside (left leg: +Lax, right leg: -Lax)
    sgn = np.sign(np.sum(out_dir * Lax, 1) * side); sgn[sgn == 0] = 1; phi_out = phi * sgn
    bend = np.degrees(np.arccos(np.clip(np.sum(nrm(K - H) * nrm(A - K), 1), -1, 1)))
    excess = np.clip(phi_out - A_.max_deg, 0, None) * np.clip((bend - A_.min_bend) / 15.0, 0, 1) * gate
    k = np.exp(-0.5 * (np.arange(-12, 13) / 4.0) ** 2); k /= k.sum(); excess = np.convolve(np.pad(excess, 12, mode='edge'), k, mode='valid')
    th = -np.radians(excess) * sgn                                 # back toward forward
    r = axang(ax, th)
    for j in (s + '_Hip', s + '_Knee'): Q[:, ix[j]] = qmul(r, Q[:, ix[j]])
    P[:, ix[s + '_Knee']] = H + qrot(r, K - H)
    rep[s] = {'phi_out_max_deg': round(float(phi_out[bend > A_.min_bend].max()) if (bend > A_.min_bend).any() else 0, 1), 'frames_fixed': int((excess > 0.5).sum()),
              'max_turn_deg': round(float(excess.max()), 1)}
T['P'] = P.round(5).tolist(); T['Q'] = Q.round(6).tolist(); T.setdefault('source', {})['knee_in'] = {'max_deg': A_.max_deg, 'report': rep}
json.dump(T, open(A_.out, 'w')); print('KNEE_IN', json.dumps(rep))
