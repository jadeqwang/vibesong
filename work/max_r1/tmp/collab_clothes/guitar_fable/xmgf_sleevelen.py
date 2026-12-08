# xmgf: TRIAL longer rolled sleeves (drawing roll ends ~74% shoulder->wrist, xmc90 ~60%): slide the roll band EXT m down the arm axis and stretch
# the sleeve above it (ramp over RAMP m). Only MaxShirt POSITION changes; run xmgf_sleeve.py afterwards for slab weights + hidden skin.
# usage: xmgf_sleevelen.py IN.glb OUT.glb [ext=0.06 band=0.045 ramp=0.12 inflate=0.0 (radial growth of the moved band)]
import sys, numpy as np
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'; sys.path.insert(0, D + '/torso/tools'); import xmc_glb; from xmc_glb import GLB
xmc_glb.NC['MAT4'] = 16; KW = dict(a.split('=') for a in sys.argv[3:] if '=' in a); EXT = float(KW.get('ext', 0.06)); BAND = float(KW.get('band', 0.045)); RAMP = float(KW.get('ramp', 0.12)); INF = float(KW.get('inflate', 0.0))
g = GLB(sys.argv[1]); M = {m['name']: m['primitives'][0] for m in g.J['meshes']}; N_ = g.J['nodes']; jn = {N_[j]['name']: j for j in g.J['skins'][0]['joints']}
sys.path.insert(0, D + '/male'); import xmc_skel as xs; Gm = xs.node_globals(g.J)
ai = M['MaxShirt']['attributes']['POSITION']; X = g.get(ai).astype(float); n = 0
for sd, nm in ((1, 'Left'), (-1, 'Right')):
    a0 = Gm[jn[nm + 'Arm']][:3, 3]; ax = Gm[jn[nm + 'Hand']][:3, 3] - a0; ax /= np.linalg.norm(ax)
    m = X[:, 0] * sd > 0.20; t = (X - a0) @ ax; tc = t[X[:, 0] * sd > 0.25].max(); t1 = tc - BAND; t0 = t1 - RAMP
    u = np.clip((t - t0) / (t1 - t0), 0, 1); u = u * u * (3 - 2 * u); rad = (X - a0) - np.outer(t, ax); X[m] += (EXT * u[m])[:, None] * ax + (INF * u[m])[:, None] * rad[m]; n += int((m & (u > 0)).sum())
g.put(ai, X.astype(np.float32)); g.save(sys.argv[2]); print('SLEEVELEN verts', n, 'ext', EXT)
