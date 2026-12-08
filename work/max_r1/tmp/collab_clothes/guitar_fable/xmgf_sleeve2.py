# xmgf v2 (arm-axis slices; v1 = xmgf_sleeve.py x slices left some roll verts on old 0.4/0.6 arm/forearm weights = torn cuff edge at a bent elbow)
# xmgf: xmc90 + sleeve-slab shirt weights (same rule as garm/xmc_dress.py sleeve_slab_x, xmc91+): each sleeve vertex beyond |x| > SLX takes the
# mean MaxBody weights of the arm slice at its x, so the rolled cuff follows the forearm skin under it (no torn cuff when the forearm twists).
# Only MaxShirt JOINTS_0/WEIGHTS_0 bytes change; rest pose identical. usage: xmgf_sleeve.py IN.glb OUT.glb [slx=0.30]
import sys, numpy as np
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'; sys.path.insert(0, D + '/torso/tools'); import xmc_glb; from xmc_glb import GLB
xmc_glb.NC['MAT4'] = 16
g = GLB(sys.argv[1]); SLX = float(dict(a.split('=') for a in sys.argv[3:] if '=' in a).get('slx', 0.30))
M = {m['name']: m['primitives'][0] for m in g.J['meshes']}; NJ = len(g.J['skins'][0]['joints'])
def dense(pr):
    J = g.get(pr['attributes']['JOINTS_0']).astype(int); W = g.get(pr['attributes']['WEIGHTS_0']).astype(float); W = W / W.sum(1, keepdims=True)
    Wd = np.zeros((len(J), NJ)); [np.add.at(Wd, (np.arange(len(J)), J[:, k]), W[:, k]) for k in range(4)]; return Wd
G = g.get(M['MaxBody']['attributes']['POSITION']).astype(float); WG = dense(M['MaxBody'])
ps = M['MaxShirt']; X = g.get(ps['attributes']['POSITION']).astype(float); Wd = dense(ps); n = 0
N_ = g.J['nodes']; jn = {N_[j]['name']: j for j in g.J['skins'][0]['joints']}
sys.path.insert(0, D + '/male'); import xmc_skel as xs; Gm = xs.node_globals(g.J)
for sd, nm in ((1, 'Left'), (-1, 'Right')):          # v2: slices square to the ARM AXIS (the cuff ring is square to the arm, not to x), widened until >= 6 skin verts: every sleeve vertex gets slab weights
    a0 = Gm[jn[nm + 'Arm']][:3, 3]; ax = Gm[jn[nm + 'Hand']][:3, 3] - a0; ax /= np.linalg.norm(ax)
    gm = (G[:, 0] * sd > SLX - 0.08); tg = (G[gm] - a0) @ ax; rg = np.linalg.norm((G[gm] - a0) - np.outer(tg, ax), axis=1); gm = np.flatnonzero(gm)[rg < 0.09]; tg = tg[rg < 0.09]
    for v in np.flatnonzero(X[:, 0] * sd > SLX):
        tv = (X[v] - a0) @ ax; h = 0.006
        while (np.abs(tg - tv) < h).sum() < 6: h *= 1.5
        Wd[v] = WG[gm[np.abs(tg - tv) < h]].mean(0); n += 1
J4 = np.argsort(-Wd, 1)[:, :4]; W4 = np.take_along_axis(Wd, J4, 1); W4 /= W4.sum(1, keepdims=True)
aw = g.J['accessors'][ps['attributes']['WEIGHTS_0']]
if aw['componentType'] == 5121: W4 = np.round(W4 * 255); W4[:, 0] += 255 - W4.sum(1)
elif aw['componentType'] == 5123: W4 = np.round(W4 * 65535); W4[:, 0] += 65535 - W4.sum(1)
# hide arm skin under the sleeve up to HM m before the cuff end (the kept margin poked through the cloth at the bent elbow)
HM = float(dict(a.split('=') for a in sys.argv[3:] if '=' in a).get('hide_margin', 0.03)); pb = M['MaxBody']; F = g.get(pb['indices']).reshape(-1, 3); keep = np.ones(len(F), bool)
for sd, nm in ((1, 'Left'), (-1, 'Right')):          # arm-axis coordinate (the cuff ring is square to the arm, not to x)
    a0 = Gm[jn[nm + 'Arm']][:3, 3]; ax = Gm[jn[nm + 'Hand']][:3, 3] - a0; ax /= np.linalg.norm(ax)
    tc = ((X[X[:, 0] * sd > 0.25] - a0) @ ax).max(); tb = (G - a0) @ ax; ft = tb[F]; keep &= ~((G[F][:, :, 0].min(1) * sd > 0.2) & (ft.max(1) < tc - HM))
ax_ = np.abs(G[F][:, :, 0]); ay_ = G[F][:, :, 1]; pit = (ax_.min(1) > 0.08) & (ax_.max(1) < 0.26) & (ay_.min(1) > 1.05) & (ay_.max(1) < 1.33); print('HIDE armpit/shoulder tris', int((pit & keep).sum())); keep &= ~pit   # always under the shirt; poked out at the armpit fold with the arms down
F2 = np.r_[F[keep], F[~keep]]; g.put(pb['indices'], F2.reshape(-1, 1)); g.J['accessors'][pb['indices']]['count'] = int(keep.sum() * 3); print('HIDE arm tris', int((~keep).sum()))
g.put(ps['attributes']['JOINTS_0'], J4); g.put(ps['attributes']['WEIGHTS_0'], W4); g.save(sys.argv[2]); print('SLEEVE_SLAB verts', n, 'of', len(X), 'wtype', aw['componentType'])
