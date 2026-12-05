# zov.py TAG zone.npz out.jpg : overlay the zone tris (red) + sliver tris (yellow) over a n.v-shaded raster of the fit mesh, nose crop in front / q34_l / q34_r / profile_l
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; Z = np.load(sys.argv[2]); st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long()
sl = (Z['rel'] < 0.5) | (Z['aniso'] > 3.0); rows = []
for V in ['head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_q34_low']:
    p = T(st['cam_' + V]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + V]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    clip, pix, _ = project(Vb, cam, 4096); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], tri.int(), (4096, 4096)); tid = (rast[0, ..., 3].long() - 1).cpu().numpy()
    fn = F.normalize(torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1), dim=1); nv = (fn @ B.T)[:, 2].cpu().numpy()
    _, pc, _ = project(T(np.array([[0.0, 1.438, 0.11]], np.float32)), cam, 4096); cx, cy = [int(x) for x in pc[0].cpu().numpy()]
    t = tid[cy - 260:cy + 260, cx - 260:cx + 260]; ok = t >= 0; g = np.zeros(t.shape + (3,), np.float32); g[ok] = np.clip(nv[t[ok]], 0, 1)[:, None] * 0.8
    g[ok & Z['alar'][np.clip(t, 0, None)]] = g[ok & Z['alar'][np.clip(t, 0, None)]] * 0.5 + [0, 0, 0.5]
    g[ok & sl[np.clip(t, 0, None)] & Z['alar'][np.clip(t, 0, None)]] += [0, 0.4, 0]
    bk = nv[np.clip(t, 0, None)] < 0; g[ok & bk] = [1, 0, 1]
    e = (np.abs(np.diff(t, axis=0, prepend=t[:1])) > 0) | (np.abs(np.diff(t, axis=1, prepend=t[:, :1])) > 0); g[e] *= 0.6
    rows.append((g * 255).astype(np.uint8))
cv2.imwrite(sys.argv[3], cv2.resize(np.hstack(rows), None, fx=0.7, fy=0.7))
