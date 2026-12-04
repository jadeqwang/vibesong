# free_mocap (round 2): cross-fade two world takes on the same 60 fps song-time grid (A then B): pose (positions about the pelvis +
# global quats) over --pose a b, pelvis height over --root a b (pelvis xz is the same blocking in both). Contacts / ground: A then B at the
# pose midpoint.   python -I take_xfade.py A.json B.json OUT.json --pose 95.40 95.50 --root 95.27 95.33
import argparse, json, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('A'); ap.add_argument('B'); ap.add_argument('out')
ap.add_argument('--pose', type=float, nargs=2, required=True); ap.add_argument('--root', type=float, nargs=2, required=True); a = ap.parse_args()
A = json.load(open(a.A)); B = json.load(open(a.B)); f = A['fps']; assert B['fps'] == f
t0 = A['t0']; t1 = B['t0'] + (len(B['P']) - 1) / f; t = t0 + np.arange(int(round((t1 - t0) * f)) + 1) / f
def grid(T, key):
    X = np.array(T[key]); i = np.clip(np.round((t - T['t0']) * f).astype(int), 0, len(X) - 1); return X[i]
PA, PB, QA, QB = grid(A, 'P'), grid(B, 'P'), grid(A, 'Q'), grid(B, 'Q')
def ease(x, lo, hi): u = np.clip((x - lo) / (hi - lo), 0, 1); return u * u * (3 - 2 * u)
wp = ease(t, *a.pose)[:, None, None]; wr = ease(t, *a.root)
rel = PA - PA[:, :1] + wp * ((PB - PB[:, :1]) - (PA - PA[:, :1]))
QB = np.where((np.sum(QA * QB, -1) < 0)[..., None], -QB, QB); Q = QA + wp * (QB - QA); Q /= np.linalg.norm(Q, axis=-1, keepdims=True)
root = PA[:, 0].copy(); root[:, 1] = PA[:, 0, 1] + wr * (PB[:, 0, 1] - PA[:, 0, 1])
mid = 0.5 * sum(a.pose); useB = t >= mid
out = dict(A); out['t0'] = float(t0); out['P'] = (root[:, None] + rel).round(5).tolist(); out['Q'] = Q.round(6).tolist()
out['contact'] = {s: {'flag': np.where(useB, grid(B, 'contact')[s]['flag'] if False else np.array(B['contact'][s]['flag'])[np.clip(np.round((t - B['t0']) * f).astype(int), 0, len(B['P']) - 1)],
                                np.array(A['contact'][s]['flag'])[np.clip(np.round((t - A['t0']) * f).astype(int), 0, len(A['P']) - 1)]).astype(int).tolist()} for s in ('L', 'R')}
out['ground_track'] = {s: np.where(useB, np.array(B['ground_track'][s])[np.clip(np.round((t - B['t0']) * f).astype(int), 0, len(B['P']) - 1)],
                                   np.array(A['ground_track'][s])[np.clip(np.round((t - A['t0']) * f).astype(int), 0, len(A['P']) - 1)]).tolist() for s in ('L', 'R')}
out['source'] = {'kind': 'free_mocap xfade', 'A': A.get('source'), 'B': B.get('source'), 'pose': a.pose, 'root': a.root}
json.dump(out, open(a.out, 'w')); print('XFADE', a.out, round(t0, 3), round(t1, 3), len(t), 'root y at fade', round(float(PA[np.argmin(abs(t - a.root[0])), 0, 1]), 3), round(float(PB[np.argmin(abs(t - a.root[0])), 0, 1]), 3))
