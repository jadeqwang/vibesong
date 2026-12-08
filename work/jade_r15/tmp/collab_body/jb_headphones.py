# orange headphones resting around the neck on the collar: "Headphones" by CreativeTrio (CC0, poly.pizza/m/PSsWSIAYIL), loaded by this
# script only (untrusted data: geometry + texture read with trimesh). Scaled to the drawn cup size (~7.5 cm), cups at the drawn front
# positions (front view centres x -4.9 / +5.6 cm, row 224 -> z 1.31; profile centre y -0.07), band rotated back around the neck.
# usage: jb_headphones.py OUT.npz OUT_TEX.png [s=1.4 tilt=-75 kx=0.8 cx=0 cy=-0.07 cz=1.31]
import sys, numpy as np, trimesh, cv2
OUT, OTEX = sys.argv[1:3]; KW = dict(a.split('=') for a in sys.argv[3:]); P = dict(s=1.4, tilt=-75.0, kx=0.8, cx=0.0, cy=-0.07, cz=1.31, kyb=1.0, kxb=1.0)
P.update({k: float(v) for k, v in KW.items()})
SRC = '/home/jade/Documents/vibesong/work/jade_r15/tmp/collab_body/dl/hp_creativetrio/model.glb'
m = trimesh.load(SRC).to_geometry(); Vg = np.asarray(m.vertices, float); F = np.asarray(m.faces, int); uv = np.asarray(m.visual.uv, float)
img = np.array(m.visual.material.baseColorTexture.convert('RGB'))[:, :, ::-1]; cv2.imwrite(OTEX, img)
V = np.stack([Vg[:, 0], -Vg[:, 2], Vg[:, 1]], 1)                        # glTF -> Blender (z up, -y front)
cup = V[:, 2] < 0.056
t = np.radians(P['tilt']); Rx = np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])
cc = V[cup].mean(0); X = (V - cc) * P['s']; X[:, 0] *= P['kx']; X = X @ Rx.T + [P['cx'], P['cy'], P['cz']]
# cups keep their axis lateral (rotate back the tilt for the cup parts about each cup's own centre, so the cups hang upright)
for sg in (1, -1):
    sel = cup & (np.sign(V[:, 0]) == sg); c = X[sel].mean(0); X[sel] = (X[sel] - c) @ Rx + c
# band (non-cup parts) stretched back (kyb) / wider (kxb) about the cup line so it clears the collar behind the neck
nb = ~cup; c0 = X[cup].mean(0); X[nb, 1] = c0[1] + (X[nb, 1] - c0[1]) * P['kyb']; X[nb, 0] = c0[0] + (X[nb, 0] - c0[0]) * P['kxb']
np.savez(OUT, V=X, F=F, UV=uv[F], cup=cup)
print('HEADPHONES', len(X), len(F), 'bbox', X.min(0).round(3), X.max(0).round(3), 'cup centres', [X[cup & (np.sign(V[:, 0]) == s)].mean(0).round(3).tolist() for s in (-1, 1)])
