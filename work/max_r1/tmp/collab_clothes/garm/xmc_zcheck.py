# CPU z-buffer check: where does the Body show through the shirt/jeans in the rest pose? (back / front / sides)
# usage: xmc_zcheck.py BODY.glb SUIT_FIT.npz OUT.jpg   (uses the dressed X after xmc_dress clearance if DRESSED npz given)
import sys, numpy as np, cv2, trimesh
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); from xmc_glb import GLB
g = GLB(sys.argv[1]); out = sys.argv[3]
def mesh(i):
    pr = g.J['meshes'][i]['primitives'][0]; P = g.get(pr['attributes']['POSITION']).astype(float)
    return np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1), g.get(pr['indices']).reshape(-1, 3)
names = [m.get('name') for m in g.J['meshes']]
B = mesh(0); C = [mesh(names.index(n)) for n in ('MaxShirt', 'MaxJeans') if n in names]
R = 500; sc = R / 1.0
def zbuf(V, F, yaw):
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    x = c * V[:, 0] - s * V[:, 1]; dep = -(s * V[:, 0] + c * V[:, 1])     # yaw 0: camera at -y looking +y -> depth = -y
    u = R / 2 + x * sc; v = R - (V[:, 2] - 0.5) * sc
    Z = np.full((R, R), -9.0)
    for t in F:
        pts = np.stack([u[t], v[t]], 1)
        lo = np.floor(pts.min(0)).astype(int); hi = np.ceil(pts.max(0)).astype(int)
        if (hi < 0).any() or (lo >= R).any(): continue
        m = np.zeros((hi[1] - lo[1] + 1, hi[0] - lo[0] + 1), np.uint8)
        cv2.fillConvexPoly(m, np.round((pts - lo) * 4).astype(np.int32), 1, shift=2)
        yy, xx = np.nonzero(m); yy += lo[1]; xx += lo[0]; ok = (yy >= 0) & (yy < R) & (xx >= 0) & (xx < R)
        d = dep[t].max()
        Z[yy[ok], xx[ok]] = np.maximum(Z[yy[ok], xx[ok]], d)
    return Z
tiles = []
for yaw in (0, 90, 180, 270):
    zb = zbuf(*B, yaw); zc = np.full((R, R), -9.0)
    for V, F in C: zc = np.maximum(zc, zbuf(V, F, yaw))
    img = np.full((R, R, 3), 230, np.uint8); img[zb > -9] = (150, 180, 220); img[zc > -9] = (200, 160, 120)
    poke = (zc > -9) & (zb > zc + 0.001); img[poke] = (0, 0, 255)
    cv2.putText(img, f'yaw {yaw} poke {int(poke.sum())}', (5, 20), 0, 0.6, (0, 0, 0), 1); tiles.append(img)
cv2.imwrite(out, np.hstack(tiles)); print('ZCHECK done')
