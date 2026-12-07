# quick body measures on an MPFB rig npz at Max's scale (s = Max Neck z / MPFB Neck z). usage: xmc_bodymeas.py RIG.npz [..]
import sys, numpy as np
HH, CRW, MAXNECK = 0.230, 0.160, 1.313
for f in sys.argv[1:]:
    R = np.load(f); V = R['V'].copy(); nm = list(R['names']); H = R['heads'].copy()
    s = MAXNECK / H[nm.index('Neck')][2]; V *= s; H *= s
    la, ra = H[nm.index('LeftArm')], H[nm.index('RightArm')]
    W = R['W']; arm = W[:, nm.index('LeftArm')] + W[:, nm.index('RightArm')] + W[:, nm.index('LeftShoulder')] + W[:, nm.index('RightShoulder')]
    m = (V[:, 2] > la[2] - 0.07) & (V[:, 2] < la[2] + 0.03); bid = np.ptp(V[m, 0])
    # neck width: narrowest |x| extent between Neck and Head joints
    zn, zh = H[nm.index('Neck')][2], H[nm.index('Head')][2]; nw = []
    for z in np.linspace(zn, zh + 0.02, 8):
        mm = (abs(V[:, 2] - z) < 0.004) & (abs(V[:, 0]) < 0.09) & (abs(V[:, 1] - H[nm.index('Neck')][1]) < 0.08)
        if mm.sum() > 5: nw.append(np.ptp(V[mm, 0]))
    # trapezius: top contour (front view) from x=0.06 to the acromion x ~ joint x
    top = lambda x: V[(abs(V[:, 0] - x) < 0.006) & (V[:, 2] > 1.1) & (V[:, 2] < zn + 0.03), 2].max()
    x0, x1 = 0.065, la[0] - 0.01; tr = np.degrees(np.arctan2(top(x0) - top(x1), x1 - x0))
    print(f, 's %.3f' % s, 'joint spacing %.3f m' % (la[0] - ra[0]), 'bideltoid %.3f m = %.2f hh' % (bid, bid / HH), 'neck min w %.3f = %.2f cranium' % (min(nw), min(nw) / CRW),
          'trap %.0f deg' % tr, 'height %.3f' % V[:, 2].max())
