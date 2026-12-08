# CPU preview of the collar zone of a crisp/suit npz: python collar_view.py BODY_T.glb OUT.png A.npz [B.npz ...]
import sys, numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
body = trimesh.load(sys.argv[1], force='mesh', process=False)
BV = body.vertices[:, [0, 2, 1]] * [1, 1, -1]  # glTF -> Blender-like (x, -z?, y) ; we only need z up
yaws = [0, 45, 90, 180]; files = sys.argv[3:]
fig, axs = plt.subplots(len(files), 4, figsize=(16, 4.2 * len(files)))
axs = np.atleast_2d(axs)
for r, f in enumerate(files):
    S = np.load(f, allow_pickle=True); X = S['X']; SF = S['SF']; cf = set(S['collarF'].tolist()) if 'collarF' in S else set()
    tris = []; col = []
    for i, fc in enumerate(SF):
        fc = list(fc)
        for k in range(1, len(fc) - 1): tris.append((fc[0], fc[k], fc[k + 1])); col.append(i in cf)
    tris = np.array(tris); col = np.array(col)
    for c, yaw in enumerate(yaws):
        a = np.radians(yaw); R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        P = X @ R.T  # view from -y
        sel = (P[tris][:, :, 2].mean(1) > 1.18)
        T = tris[sel]; C = col[sel]; p = P[T]
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        sh = 0.35 + 0.65 * np.abs(n @ np.array([0.3, -0.8, 0.5]) / np.linalg.norm([0.3, -0.8, 0.5]))
        o = np.argsort(-p[:, :, 1].mean(1))  # far (large y) first
        ax = axs[r, c]
        cols = [((0.9 * s, 0.3 * s, 0.3 * s) if C[i] else (0.75 * s, 0.8 * s, 0.9 * s)) for i, s in zip(range(len(T)), sh)]
        ax.add_collection(PolyCollection(p[o][:, :, [0, 2]], facecolors=[cols[i] for i in o], edgecolors='none'))
        ax.set_xlim(-0.25, 0.25); ax.set_ylim(1.18, 1.48); ax.set_aspect('equal'); ax.set_title(f'{f.split("/")[-1]} yaw {yaw}', fontsize=8); ax.axis('off')
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=70)
