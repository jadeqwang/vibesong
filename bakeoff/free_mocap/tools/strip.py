# free_mocap: stick-figure filmstrip of a playthru take (pick windows by eye, no GPU).
#   .venv/bin/python bakeoff/free_mocap/tools/strip.py TAKE.json OUT.jpg [--every 0.5] [--from a --to b] [--yaw deg]
import json, sys, argparse, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

ap = argparse.ArgumentParser(); ap.add_argument('take'); ap.add_argument('out'); ap.add_argument('--every', type=float, default=0.5)
ap.add_argument('--from', dest='a', type=float, default=None); ap.add_argument('--to', dest='b', type=float, default=None)
ap.add_argument('--yaw', type=float, default=30.0); ap.add_argument('--cols', type=int, default=10)
A = ap.parse_args()
T = json.load(open(A.take)); P = np.array(T['P']); fps = T['fps']; t0 = T.get('t0', 0.0); par = T['parents']; n = T['names']
t = t0 + np.arange(len(P)) / fps; a = A.a if A.a is not None else t[0]; b = A.b if A.b is not None else t[-1]
ts = np.arange(a, b + 1e-6, A.every); K = len(ts); cols = min(A.cols, K); rows = int(np.ceil(K / cols))
fig, axs = plt.subplots(rows, cols, figsize=(1.6 * cols, 2.2 * rows), squeeze=False)
c, s = np.cos(np.radians(A.yaw)), np.sin(np.radians(A.yaw))
for k, tk in enumerate(ts):
    ax = axs[k // cols][k % cols]; i = int(np.argmin(abs(t - tk))); p = P[i] - [P[i, 0, 0], 0, P[i, 0, 2]]
    # view from the front (+Z toward camera), yawed: screen x = x*c + z*s
    sx = p[:, 0] * c + p[:, 2] * s; sy = p[:, 1]
    for j, pj in enumerate(par):
        if pj < 0: continue
        col = 'tab:red' if n[j].startswith('R_') else 'tab:blue' if n[j].startswith('L_') else 'k'
        ax.plot([-sx[pj], -sx[j]], [sy[pj], sy[j]], color=col, lw=1.5)
    for sd, col in (('L', 'tab:blue'), ('R', 'tab:red')):
        if T['contact'][sd]['flag'][i]: ax.plot(-sx[n.index(sd + '_Ankle')], sy[n.index(sd + '_Ankle')], 'o', color=col, ms=3)
    ax.set_xlim(-1, 1); ax.set_ylim(-0.1, 2.0); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(f'{tk:.1f}', fontsize=7)
for k in range(K, rows * cols): axs[k // cols][k % cols].axis('off')
fig.suptitle(A.take.split('/')[-1], fontsize=9); fig.tight_layout(); fig.savefig(A.out, dpi=70); print(A.out, K)
