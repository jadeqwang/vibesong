# Posed (body A-pose shot) shoulder/neck measures on Body+MaxBody: bideltoid width (hh), neck width / cranium width, trapezius slope.
# usage: xmc_shoulders.py GLB POSE.json SHOT
import sys, numpy as np
sys.argv = [sys.argv[0], sys.argv[1], '/dev/null', '/dev/null', 'x', sys.argv[2], sys.argv[3]]
src = open('/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/audit/xmc_stack.py').read().split('CLS = dict')[0]; exec(src)
Xs = []
for n in ('Body', 'MaxBody'):
    r = mesh(n)
    if r: X, F = r; Xs.append(X[np.unique(F)])
X = np.concatenate(Xs); HH, CRW = 0.230, 0.160
za = np.stack([Xd['LeftArm'][0], -Xd['LeftArm'][2], Xd['LeftArm'][1]])[2]
m = (X[:, 2] > za - 0.09) & (X[:, 2] < za + 0.03); bid = np.ptp(X[m, 0])
nw = min(np.ptp(X[(np.abs(X[:, 2] - z) < 0.004) & (np.abs(X[:, 0]) < 0.09) & (np.abs(X[:, 1]) < 0.10), 0]) for z in np.arange(1.31, 1.39, 0.01))
top = lambda x: X[(np.abs(X[:, 0] - x) < 0.006) & (X[:, 2] > 1.1) & (X[:, 2] < 1.36), 2].max()
xa = abs(Xd['LeftArm'][0]); tr = np.degrees(np.arctan2(top(0.065) - top(xa), xa - 0.065))
print(GLBP.split('/')[-1], 'bideltoid %.3f m = %.2f hh; neck %.3f = %.2f cranium; trapezius %.0f deg; shoulder joints %.3f m apart' % (bid, bid / HH, nw, nw / CRW, tr, 2 * xa))
