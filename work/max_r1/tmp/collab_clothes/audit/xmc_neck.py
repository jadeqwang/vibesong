# Neck landmarks on the rest mesh (Body+MaxBody, or a rig npz): chin (bottom of the chin on the front midline), sternal notch
# (deepest point of the front midline between chin and chest), nape (back midline, top of the neck = deepest point under the skull),
# C7 (back midline, where the back profile turns from neck to upper back). usage: xmc_neck.py GLB|RIG.npz[:scale:dz] ...
import sys, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); import xmc_glb; from xmc_glb import GLB
HH = 0.230
def load(a):
    if a.endswith('.glb'):
        g = GLB(a); Xs = []
        for m in g.J['meshes']:
            if m['name'] in ('Body', 'MaxBody'):
                pr = m['primitives'][0]; P = g.get(pr['attributes']['POSITION']).astype(float); Xs.append(P[np.unique(g.get(pr['indices']))])
        P = np.concatenate(Xs); return np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
    f, s, dz = (a.split(':') + ['1', '0'])[:3]; V = np.load(f)['V'] * float(s); V[:, 2] += float(dz); return V
def profile(X, front):
    m = np.abs(X[:, 0]) < 0.006; zs = np.arange(1.15, 1.50, 0.002); y = []
    for z in zs:
        mm = m & (np.abs(X[:, 2] - z) < 0.002)
        y.append((X[mm, 1].min() if front else X[mm, 1].max()) if mm.any() else np.nan)
    return zs, np.array(y)
for a in sys.argv[1:]:
    X = load(a); zs, yf = profile(X, True); _, yb = profile(X, False)
    ok = ~np.isnan(yf)
    # chin: going down from z 1.50, the largest backward jump of the front profile (under-chin)
    d = np.diff(yf); i = np.nanargmax(np.where((zs[1:] > 1.33) & (zs[1:] < 1.47), d[::1] * -1 if False else -d, -np.inf))
    chin_z = zs[i + 1]
    # notch: deepest (largest y) front point between chest (chin-0.15) and chin
    w = (zs < chin_z - 0.01) & (zs > chin_z - 0.16) & ok; j = np.flatnonzero(w)[np.nanargmax(yf[w])]; notch_z, notch_y = zs[j], yf[j]
    # nape: back profile, deepest (smallest y) point between chin-0.12 and chin+0.06; C7: largest back bulge below the nape within 10 cm
    wb = (zs > chin_z - 0.12) & (zs < chin_z + 0.06) & ~np.isnan(yb); k = np.flatnonzero(wb)[np.nanargmin(yb[wb])]; nape_z = zs[k]
    w7 = (zs < nape_z) & (zs > nape_z - 0.12) & ~np.isnan(yb)
    # C7: where the back profile slope changes most (neck -> upper back), max 2nd derivative
    yy = yb[w7]; zz = zs[w7]; dd = np.gradient(np.gradient(yy)); c7_z = zz[np.argmax(dd)] if len(dd) > 4 else np.nan
    depth = []
    for z in (chin_z - 0.02, chin_z - 0.04):
        mm = (np.abs(X[:, 2] - z) < 0.003) & (np.abs(X[:, 0]) < 0.07); depth.append(np.ptp(X[mm, 1]) if mm.any() else np.nan)
    print(a.split('/')[-1], 'chin z %.3f  notch z %.3f  chin->notch %.1f cm = %.2f hh  nape z %.3f  C7 z %.3f  nape->C7 %.1f cm  neck depth (2/4 cm under chin) %.1f / %.1f cm'
          % (chin_z, notch_z, (chin_z - notch_z) * 100, (chin_z - notch_z) / HH, nape_z, c7_z, (nape_z - c7_z) * 100, depth[0] * 100, depth[1] * 100))
