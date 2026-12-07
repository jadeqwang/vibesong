# CPU check of the DRESSED glb in the solved A-pose: pose Body + MaxShirt + MaxJeans with their own glb skin weights,
# z-buffer per view, mark where Body is in front of cloth (red) -> poke-through map.  usage: xmc_posedz.py GLB OUT.jpg
import sys, numpy as np, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/garm'); import xmc_posed as xp
from xmc_glb import GLB
g = GLB(sys.argv[1]); names = [m.get('name') for m in g.J['meshes']]
skin = g.J['skins'][0]; idx = np.array([xp.cs.bi.get(g.J['nodes'][j]['name'], -1) for j in skin['joints']])
def posed(name):
    pr = g.J['meshes'][names.index(name)]['primitives'][0]
    P = g.get(pr['attributes']['POSITION']).astype(float); V = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
    J = g.get(pr['attributes']['JOINTS_0']).astype(int); Wt = g.get(pr['attributes']['WEIGHTS_0']).astype(float)
    if Wt.max() > 1.5: Wt /= 255.0
    W = np.zeros((len(V), len(xp.cs.names)))
    for c in range(4): np.add.at(W, (np.arange(len(V)), np.maximum(idx[J[:, c]], 0)), Wt[:, c] * (idx[J[:, c]] >= 0))
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    return xp.pose_points(V, W), g.get(pr['indices']).reshape(-1, 3)
M = {n: posed(n) for n in ('Body', 'MaxShirt', 'MaxJeans')}
R = 600; tiles = []
for yaw in (0, 180, 90):
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    Z = {}; 
    for n, (V, F) in M.items():
        x = c * V[:, 0] - s * V[:, 1]; dep = -(s * V[:, 0] + c * V[:, 1])
        u = R / 2 + x * 700; v = R - (V[:, 2] - 0.75) * 700
        zb = np.full((R, R), -9.0)
        for t in F:
            pts = np.stack([u[t], v[t]], 1); lo = np.floor(pts.min(0)).astype(int); hi = np.ceil(pts.max(0)).astype(int)
            if (hi < 0).any() or (lo >= R).any(): continue
            m = np.zeros((hi[1] - lo[1] + 1, hi[0] - lo[0] + 1), np.uint8)
            cv2.fillConvexPoly(m, np.round((pts - lo) * 4).astype(np.int32), 1, shift=2)
            yy, xx = np.nonzero(m); yy += lo[1]; xx += lo[0]; ok = (yy >= 0) & (yy < R) & (xx >= 0) & (xx < R)
            zb[yy[ok], xx[ok]] = np.maximum(zb[yy[ok], xx[ok]], dep[t].mean())
        Z[n] = zb
    zc = np.maximum(Z['MaxShirt'], Z['MaxJeans']); zb = Z['Body']
    img = np.full((R, R, 3), 230, np.uint8); img[zb > -9] = (150, 180, 220); img[zc > -9] = (200, 160, 120)
    poke = (zc > -9) & (zb > zc + 0.002); img[poke] = (0, 0, 255)
    cv2.putText(img, f'yaw {yaw} poke {int(poke.sum())}', (5, 20), 0, 0.6, (0, 0, 0), 1); tiles.append(img)
cv2.imwrite(sys.argv[2], np.hstack(tiles)); print('POSEDZ', sys.argv[1])
if len(sys.argv) > 3:   # report the Body / cloth vertices behind the back-view poke blobs
    V, F = M['Body']; S, SFc = M['MaxShirt']
    from scipy.spatial import cKDTree
    kd = cKDTree(S[:, [0, 2]]); d, i = kd.query(V[:, [0, 2]])
    front = V[:, 1] > S[i, 1] + 0.002     # body further back (toward +y camera) than the nearest shirt vertex in x,z
    used = np.zeros(len(V), bool); used[F.reshape(-1)] = True
    sel = front & used & (V[:, 2] > 1.1) & (V[:, 2] < 1.45) & (d < 0.01) & (V[:, 1] > 0)
    pr = g.J['meshes'][0]['primitives'][0]; P = g.get(pr['attributes']['POSITION']).astype(float); G0 = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
    print('poke body verts', sel.sum(), 'posed', V[sel].mean(0).round(3) if sel.any() else None, 'rest', G0[sel].mean(0).round(3) if sel.any() else None)
    J = g.get(pr['attributes']['JOINTS_0']); Wt = g.get(pr['attributes']['WEIGHTS_0'])
    jn = [g.J['nodes'][j]['name'] for j in g.J['skins'][0]['joints']]
    import collections; print(collections.Counter(jn[J[k, np.argmax(Wt[k])]] for k in np.flatnonzero(sel)))
    pr2 = g.J['meshes'][names.index('MaxShirt')]['primitives'][0]; J2 = g.get(pr2['attributes']['JOINTS_0']); W2 = g.get(pr2['attributes']['WEIGHTS_0'])
    near = np.unique(i[sel]); print('shirt verts there: top joint', collections.Counter(jn[J2[k, np.argmax(W2[k])]] for k in near))
