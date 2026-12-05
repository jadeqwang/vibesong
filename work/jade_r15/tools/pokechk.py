# pokechk.py TAG [view..] : r20 eyes. Per view and image eye: pixels OUTSIDE the drawn opening (mediapipe contour dilated 4 px) where the eyeball is in front of the front-facing skin
# (true poke-through, gap in mm) or where no skin covers it (hole); and the opening IoU. Writes log/poke_TAG.png (red = poke, blue = hole, green = drawn opening) for the first view.
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; VW = sys.argv[2:] or ['head_front', 'head_q34_l', 'head_q34_r']; S = Scene(f'{W15}/build/r13d_base.npz'); tri = S.btri.long(); RZ = 2048; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); Vb = T(st['Vb'])
RI = [[33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]]
tiles = []
for v in VW:
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt); Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v]))
    def zmap(V, t):
        clip, _, _ = project(V, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]; t = t.int().contiguous(); rast, _ = dr.rasterize(ctx(), c[None], t, (RZ, RZ)); z, _ = dr.interpolate(((V - tgt) @ B.T)[:, 2:3].contiguous()[None], rast, t); return torch.where(rast[0, ..., 3] > 0, z[0, ..., 0], torch.full_like(z[0, ..., 0], -9)).cpu().numpy()
    fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); ft = (fn @ B.T)[:, 2] > 0; zs = zmap(Vb, tri[(S.tri_inner < 0.5) & ft]); ze = zmap(Ve, S.etri.long()); raw = target(v)['raw']; lm = np.load(f'{W15}/metric/ref/{v}_mp.npy'); img = cv2.resize(raw, (RZ, RZ))
    for i in range(2):
        m = np.zeros((1024, 1024), np.uint8); cv2.fillPoly(m, [np.round(lm[RI[i], :2]).astype(np.int32)], 1); m2 = cv2.resize(cv2.dilate(m, np.ones((9, 9), np.uint8)), (RZ, RZ), interpolation=cv2.INTER_NEAREST) > 0; m1 = cv2.resize(m, (RZ, RZ), interpolation=cv2.INTER_NEAREST) > 0
        ys, xs = np.nonzero(m2); box = np.zeros_like(m2); box[ys.min() - 60:ys.max() + 60, max(0, xs.min() - 80):xs.max() + 80] = True
        vis = (ze > zs + 0.0002) & (ze > -1) & box; poke = vis & (zs > ze - 0.03) & ~m2; hole = vis & (zs <= ze - 0.03) & ~m2; gap = (ze - zs)[poke] * 1000; op = vis; iou = (op & m1).sum() / max(1, (op | m1).sum())
        print('POKE', TAG, v, 'image eye', i, 'opening IoU %.3f' % iou, 'poke px', int(poke.sum()), 'gap mm p50 %.1f p90 %.1f max %.1f' % (tuple(np.percentile(gap, [50, 90, 100])) if len(gap) else (0, 0, 0)), 'hole px', int(hole.sum()), 'drawn-opening px not showing eyeball', int((m1 & ~op).sum()), flush=True)
        img[poke] = (0, 0, 255); img[hole] = (255, 0, 0); cv2.drawContours(img, cv2.findContours(m1.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, (0, 255, 0), 1)
    y = int(lm[RI[0] + RI[1], 1].mean() * 2); x0 = int(lm[RI[0], 0].min() * 2) - 90; x1 = int(lm[RI[1], 0].max() * 2) + 90; tiles.append(cv2.resize(img[y - 90:y + 80, x0:x1], (1400, int(170 * 1400 / (x1 - x0)))))
cv2.imwrite(f'{W15}/log/poke_{TAG}.png', np.vstack(tiles))
