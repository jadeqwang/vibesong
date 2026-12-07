# 3D front-back stack (body_refs REPORT s5 convention): offsets FORWARD (+, toward the face) relative to the torso centre
# (mid-depth) at armpit level, mm; rest pose; Body + MaxBody. usage: xmc_align3d.py GLB...
import sys, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); import xmc_glb; from xmc_glb import GLB
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/male'); import xmc_skel as xs
xmc_glb.NC['MAT4'] = 16
for path in sys.argv[1:]:
    g = GLB(path); Xs = []
    for m in g.J['meshes']:
        if m['name'] in ('Body', 'MaxBody'):
            pr = m['primitives'][0]; P = g.get(pr['attributes']['POSITION']).astype(float); used = np.unique(g.get(pr['indices']))
            Xs.append(P[used])
    P = np.concatenate(Xs); X = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)   # Blender: -y = forward
    JB = xs.joints_blender(g.J)
    fwd = lambda y: -y
    za = JB['LeftArm'][2] - 0.06
    m = (np.abs(X[:, 2] - za) < 0.01) & (np.abs(X[:, 0]) < 0.08); chest = (X[m, 1].max() + X[m, 1].min()) / 2
    head = X[:, 2] > 1.42
    ear = X[head & (np.abs(X[:, 0]) > np.percentile(np.abs(X[head, 0]), 99))]; ear_y = ear[:, 1].mean()
    def neck(z):
        mm = (np.abs(X[:, 2] - z) < 0.005) & (np.abs(X[:, 0]) < 0.06); return (X[mm, 1].max() + X[mm, 1].min()) / 2
    zn0, zn1 = 1.30, 1.38
    out = dict(ear=fwd(ear_y - chest), neck_mid=fwd(neck(1.35) - chest), neck_base=fwd(neck(1.31) - chest), shoulder_joint=fwd(JB['LeftArm'][1] - chest),
               hips=fwd(JB['Hips'][1] - chest), knee=fwd(JB['LeftLeg'][1] - chest), ankle=fwd(JB['LeftFoot'][1] - chest))
    lean = np.degrees(np.arctan2(fwd(neck(1.38) - neck(1.30)), 0.08))
    print(path.split('/')[-1], {k: round(v * 1000) for k, v in out.items()}, 'neck lean fwd %.0f deg' % lean, 'chest depth %.0f mm' % (np.ptp(X[m, 1]) * 1000))
