# flipchk.py BASE.npz [FIT.npz] : count skin triangles near the eyes whose normal points into the head (flipped), Godot coords
import sys, numpy as np
z = np.load(sys.argv[1]); V = z['Body/V'].copy(); tri = z['Body/tri']; mats = list(z['Body/mats']); tm = z['Body/tri_mat']
if len(sys.argv) > 2: V = np.load(sys.argv[2])['Vb']
skin = np.isin(tm, [mats.index('MH_Face'), mats.index('MH_Skin')])
P = V[tri]; c = P.mean(1); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
ctr = np.array([0, 1.47, 0.0])
for s in (1, -1):
    near = skin & (np.abs(c[:, 0] - s * 0.036) < 0.03) & (np.abs(c[:, 1] - 1.48) < 0.02) & (c[:, 2] > 0.04)
    out = c - ctr; out /= np.linalg.norm(out, axis=1, keepdims=True)
    fl = near & ((n * out).sum(1) < 0.0)
    print('side', s, 'near-eye skin tris', near.sum(), 'facing inward', fl.sum(), 'centres', np.round(c[fl][:8] * 1000).astype(int).tolist())
