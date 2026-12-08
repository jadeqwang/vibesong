# xmgf: tidy the rolled cuffs after xmgf_sleevelen.py (rest-pose MaxShirt POSITION only; run xmgf_sleeve2.py afterwards).
# Cause of the 'ragged/torn white cuff edge': the sleeve TUBE's open end (22-vert loop, +-10..36 mm out of plane) sits at the cuff end inside a roll
# band that is ~2x the forearm (a bell), so the camera sees the ragged tube end through the gap. Here: (1) the roll band + sleeve end are scaled
# about the arm SKIN centreline so the end ring is skin radius + GAP (ramped over RAMP m up the sleeve, never closer than MINC to the mean skin
# radius); (2) the tube end loop is flattened to its plane and pulled IN m up the arm; (3) the two band end loops are flattened.
# usage: xmgf_cuff.py IN.glb OUT.glb [gap=0.009 ramp=0.10 band=0.05 in=0.02 minc=0.004]
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'; sys.path.insert(0, D + '/torso/tools'); import xmc_glb; from xmc_glb import GLB
import xmgf_loops as XL
xmc_glb.NC['MAT4'] = 16; KW = dict(a.split('=') for a in sys.argv[3:] if '=' in a); GAP = float(KW.get('gap', 0.009)); RAMP = float(KW.get('ramp', 0.10)); BAND = float(KW.get('band', 0.05)); IN = float(KW.get('in', 0.02)); MINC = float(KW.get('minc', 0.004))
g = GLB(sys.argv[1]); M = {m['name']: m['primitives'][0] for m in g.J['meshes']}; N_ = g.J['nodes']; jn = {N_[j]['name']: j for j in g.J['skins'][0]['joints']}
sys.path.insert(0, D + '/male'); import xmc_skel as xs; Gm = xs.node_globals(g.J)
ai = M['MaxShirt']['attributes']['POSITION']; X = g.get(ai).astype(float); F = g.get(M['MaxShirt']['indices']).reshape(-1, 3); G = g.get(M['MaxBody']['attributes']['POSITION']).astype(float)
LP = XL.loops(X, F)
for sd, nm in ((1, 'Left'), (-1, 'Right')):
    # slices square to the Arm->Hand axis (the cuff rings are square to it); the rest elbow is bent, so the forearm skin runs up to 65 mm off that
    # line: centres come from the real skin slices (dense) and from the roll band's two end loops (the sleeve tube rings are too sparse to slice)
    a0 = Gm[jn[nm + 'Arm']][:3, 3]; ax = Gm[jn[nm + 'Hand']][:3, 3] - a0; LA = np.linalg.norm(ax); ax /= LA
    gb = G[G[:, 0] * sd > 0.2]; tg = (gb - a0) @ ax; rg = (gb - a0) - np.outer(tg, ax); ts = np.arange(0.05, LA - 0.03, 0.005)
    C = np.array([rg[np.abs(tg - t) < 0.010].mean(0) for t in ts]); R = np.array([np.linalg.norm(rg[np.abs(tg - t) < 0.010] - c, axis=1).mean() for t, c in zip(ts, C)])
    from scipy.ndimage import gaussian_filter1d; C = gaussian_filter1d(C, 2, axis=0); R = gaussian_filter1d(R, 2)
    cs = lambda t: np.stack([np.interp(t, ts, C[:, k]) for k in range(3)], -1); rs = lambda t: np.interp(t, ts, R)
    bl = sorted([L for L in LP if L['side'] == nm and len(L['w']) >= 30], key=lambda L: (L['c'] - a0) @ ax); tu, te = [(L['c'] - a0) @ ax for L in bl]
    ou, oe = [(L['c'] - a0) - ((L['c'] - a0) @ ax) * ax for L in bl]; cb = lambda t: ou + np.clip((np.asarray(t) - tu) / (te - tu), 0, 1)[..., None] * (oe - ou)
    m = X[:, 0] * sd > 0.20; t = (X - a0) @ ax; t1 = tu - 0.008; t0 = t1 - RAMP; u = np.clip((t - t0) / (t1 - t0), 0, 1); u = u * u * (3 - 2 * u); mv = m & (u > 0)
    k = min(1.0, (rs(te) + GAP) / bl[1]['rad'].mean()); s = 1 + u * (k - 1)
    Y = X + u[:, None] * (cs(np.clip(t, tu, te)) - cb(t)); rr = (Y - a0) - np.outer(t, ax) - cs(t); X[mv] = (Y + rr * (s - 1)[:, None])[mv]
    print(nm, 'band t %.3f..%.3f end ring r mm %.1f -> %.1f (skin %.1f), scale %.2f, centre shift mm %.1f, verts %d' % (tu, te, 1000 * bl[1]['rad'].mean(), 1000 * bl[1]['rad'].mean() * k, 1000 * rs(te), k, 1000 * np.linalg.norm(cs(te) - oe), mv.sum()))
for L in XL.loops(X, F):
    if len(L['w']) >= 30: continue                      # band end loops stay as modelled (flattening single verts made shards)
    a0 = Gm[jn[L['side'] + 'Arm']][:3, 3]; ax = Gm[jn[L['side'] + 'Hand']][:3, 3] - a0; ax /= np.linalg.norm(ax)
    n = L['n'] * np.sign(L['n'] @ ax); dev = (L['P'] - L['c']) @ n
    for ids, d_ in zip(L['idx'], dev): X[ids] += n * (-d_ - IN)
    print(L['side'], 'tube end loop n', len(L['w']), 'flattened %.1f mm, pulled in %.0f mm' % (1000 * np.abs(dev).max(), 1000 * IN))
g.put(ai, X.astype(np.float32)); g.save(sys.argv[2]); print('CUFF done')
