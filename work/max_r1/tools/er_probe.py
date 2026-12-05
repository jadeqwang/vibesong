# er_probe.py TAG [views] : r5 er. Ear outline probe: model Body silhouette (fit camera, back-face culled like Godot) over the drawing, zoomed on each ear.
# red = model silhouette edge, green = drawn face/ear mask edge, yellow dots = ear verts (w_ears > .5), cyan = ear-root ring (first ring outside the ear group).
# -> r5/er/probe_TAG.jpg
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import geoclean
import nvdiffrast.torch as dr
TAG = sys.argv[1]; VIEWS = (sys.argv[2] if len(sys.argv) > 2 else 'head_front,head_q34_l,head_q34_r,head_q34_high,head_q34_low,head_high_front').split(',')
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; Vb = T(st['Vb']); tri = S.btri.long()
ear = b['w_ears'] > 0.5; V0, _t, A, N0, _sk = geoclean.topo(); root = geoclean.grow(ear, A, 1) & ~ear
skin = torch.as_tensor(S.tri_inner < 0.5, device=DEV)
tiles = []
for v in VIEWS:
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); keep = ((fn @ B.T)[:, 2] > 0) & skin
    clip, pix, _ = project(Vb, cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], tri[keep].int(), (1024, 1024)); sil = (rast[0, ..., 3] > 0).cpu().numpy().astype(np.uint8)
    t = target(v); img = t['raw'].copy(); fm = t['face'].astype(np.uint8)
    img[(cv2.dilate(sil, np.ones((3, 3), np.uint8)) - sil) > 0] = (0, 0, 255); img[(cv2.dilate(fm, np.ones((3, 3), np.uint8)) - fm) > 0] = (0, 255, 0)
    px = pix.cpu().numpy()
    for i in np.nonzero(ear)[0][::3]: cv2.circle(img, (int(px[i, 0]), int(px[i, 1])), 1, (0, 255, 255), -1)
    for i in np.nonzero(root)[0]: cv2.circle(img, (int(px[i, 0]), int(px[i, 1])), 1, (255, 255, 0), -1)
    for s in (1, -1):
        m = ear & (V0[:, 0] * s > 0)
        if not m.any(): continue
        cx, cy = px[m].mean(0); h = 90; x0, y0 = int(np.clip(cx - h, 0, 1024 - 2 * h)), int(np.clip(cy - h, 0, 1024 - 2 * h))
        tl = cv2.resize(img[y0:y0 + 2 * h, x0:x0 + 2 * h], (360, 360), interpolation=cv2.INTER_NEAREST); cv2.putText(tl, f'{v[5:]} {"L" if s > 0 else "R"}', (5, 15), 0, 0.5, (0, 0, 0), 1); tiles.append(tl)
while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(f'{W15}/r5/er/probe_{TAG}.jpg', np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]))
print('ERPROBE', TAG, 'ear verts', int(ear.sum()), 'root ring', int(root.sum()))
