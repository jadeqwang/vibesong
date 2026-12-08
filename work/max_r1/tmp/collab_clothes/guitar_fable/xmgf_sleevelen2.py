# xmgf: longer rolled sleeves v2. Like xmgf_sleevelen.py (slide the roll band EXT m down the arm axis, stretch the sleeve above it over RAMP m) but the
# moved band is re-centred on the arm SKIN centreline at its new place (the Arm->Hand line is not the forearm centreline; v1 left the cuff end inside
# the skin on one side = ragged cuff edge), scaled by (skin radius new / old)^FIT (FIT 1 = same snugness as at the old place, 0 = same size = bell),
# then every moved vertex is pushed out to >= CLR m off the local skin radius. Only MaxShirt POSITION changes; run xmgf_sleeve.py afterwards.
# usage: xmgf_sleevelen2.py IN.glb OUT.glb [ext=0.06 band=0.045 ramp=0.12 fit=0.7 clr=0.004]
import sys, numpy as np
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'; sys.path.insert(0, D + '/torso/tools'); import xmc_glb; from xmc_glb import GLB
xmc_glb.NC['MAT4'] = 16; KW = dict(a.split('=') for a in sys.argv[3:] if '=' in a); EXT = float(KW.get('ext', 0.06)); BAND = float(KW.get('band', 0.045)); RAMP = float(KW.get('ramp', 0.12))
FIT = float(KW.get('fit', 0.7)); CLR = float(KW.get('clr', 0.004))
g = GLB(sys.argv[1]); M = {m['name']: m['primitives'][0] for m in g.J['meshes']}; N_ = g.J['nodes']; jn = {N_[j]['name']: j for j in g.J['skins'][0]['joints']}
sys.path.insert(0, D + '/male'); import xmc_skel as xs; Gm = xs.node_globals(g.J)
ai = M['MaxShirt']['attributes']['POSITION']; X = g.get(ai).astype(float); G = g.get(M['MaxBody']['attributes']['POSITION']).astype(float); n = 0
for sd, nm in ((1, 'Left'), (-1, 'Right')):
    a0 = Gm[jn[nm + 'Arm']][:3, 3]; ax = Gm[jn[nm + 'Hand']][:3, 3] - a0; LA = np.linalg.norm(ax); ax /= LA
    e1 = np.cross(ax, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    gb = G[G[:, 0] * sd > 0.2]; tg = (gb - a0) @ ax; rg = (gb - a0) - np.outer(tg, ax); gb, tg, rg = gb[np.linalg.norm(rg, axis=1) < 0.09], tg[np.linalg.norm(rg, axis=1) < 0.09], rg[np.linalg.norm(rg, axis=1) < 0.09]
    ts = np.arange(tg.min() + 0.01, LA, 0.005); C = np.array([rg[np.abs(tg - t) < 0.012].mean(0) for t in ts])       # skin centreline offset from the axis
    R = np.array([np.linalg.norm(rg[np.abs(tg - t) < 0.012] - c, axis=1).mean() for t, c in zip(ts, C)])
    cen = lambda t: np.stack([np.interp(t, ts, C[:, k]) for k in range(3)], -1); rad_ = lambda t: np.interp(t, ts, R)
    m = X[:, 0] * sd > 0.20; t = (X - a0) @ ax; tc = t[X[:, 0] * sd > 0.25].max(); t1 = tc - BAND; t0 = t1 - RAMP
    u = np.clip((t - t0) / (t1 - t0), 0, 1); u = u * u * (3 - 2 * u); mv = m & (u > 0); tn = t + EXT * u
    r_old = (X - a0) - np.outer(t, ax) - cen(t); k = 1 + u * ((rad_(tn) / rad_(t)) ** FIT - 1)
    Xn = a0 + np.outer(tn, ax) + cen(tn) + r_old * k[:, None]; Xn = np.where((u >= 1)[:, None], Xn, a0 + np.outer(tn, ax) + cen(t) * (1 - u[:, None]) + cen(tn) * u[:, None] + r_old * k[:, None])
    # clearance push: local skin radius about the skin centreline (skin verts within 10 mm axial, 30 deg)
    gr = rg - cen(tg); ga = np.arctan2(gr @ e2, gr @ e1); gR = np.linalg.norm(gr, axis=1); npush = 0; mxp = 0.0
    for i in np.flatnonzero(mv):
        rr = Xn[i] - a0 - tn[i] * ax - cen(tn[i]); a = np.arctan2(rr @ e2, rr @ e1); rv = np.linalg.norm(rr)
        da = np.abs((ga - a + np.pi) % (2 * np.pi) - np.pi); kk = (np.abs(tg - tn[i]) < 0.010) & (da < np.radians(30))
        if kk.any() and rv < gR[kk].max() + CLR * u[i]:
            p = gR[kk].max() + CLR * u[i] - rv; Xn[i] += rr / rv * p; npush += 1; mxp = max(mxp, p)
    X[mv] = Xn[mv]; n += int(mv.sum()); print(nm, 'moved', int(mv.sum()), 'skin r old/new mm %.1f %.1f' % (1000 * rad_(tc - 0.02), 1000 * rad_(tc - 0.02 + EXT)), 'pushed', npush, 'max mm %.1f' % (1000 * mxp))
g.put(ai, X.astype(np.float32)); g.save(sys.argv[2]); print('SLEEVELEN2 verts', n, 'ext', EXT, 'fit', FIT, 'clr', CLR)
