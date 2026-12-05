# er_grey.py OUT TAG|base[:file] ... : r5 er debug. Grey n.l shaded zoom of both ears (front, q34_l, q34_r, profile_l) for several geometries (rows). -> OUT jpg
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr, geoclean
S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; tri = S.btri.long(); st0 = dict(np.load(f'{W15}/build/n9_fit.npz')); V0, *_ = geoclean.topo()
rows = []
for tg in sys.argv[2:]:
    Vb = T(V0.astype(np.float32)) if tg == 'base' else T(np.load(tg if tg.endswith('.npz') else f'{W15}/build/{tg}_fit.npz')['Vb'])
    nrm = vnormals(Vb, S.ntri); tiles = []
    for v, s in (('head_front', 1), ('head_front', -1), ('head_q34_l', 1), ('head_q34_r', -1), ('head_profile_l', 1), ('head_profile_r', -1)):
        p = T(st0['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st0['camt_' + v]) + p[4] * B[0] + p[5] * B[1]
        em = torch.as_tensor(b['w_ears'] > 0.5, device=DEV) & (Vb[:, 0] * s > 0); ctr = Vb[em].mean(0)
        cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]) / 4, target=ctr)
        clip, _, _ = project(Vb, cam, 512); c = clip.clone(); c[:, 1] = -c[:, 1]
        fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); keep = ((fn @ B.T)[:, 2] > 0) & torch.as_tensor(S.tri_inner < 0.5, device=DEV)
        t2 = tri[keep].int(); rast, _ = dr.rasterize(ctx(), c[None], t2, (512, 512)); n_, _ = dr.interpolate(nrm[None], rast, t2.contiguous())
        L = F.normalize(B[2] + 0.5 * B[1] + 0.3 * B[0], dim=0); sh = (F.normalize(n_[0], dim=-1) @ L).clamp(0, 1) * 0.8 + 0.2
        im = (sh * (rast[0, ..., 3] > 0)).cpu().numpy(); im = (im * 255).astype(np.uint8)
        eo = np.zeros((512, 512), np.uint8); idx = rast[0, ..., 3].long().cpu().numpy() - 1; eartri = np.zeros(len(t2) + 1, bool); eartri[:-1] = (b['w_ears'][t2.cpu().numpy()] > 0.5).all(1)
        im = np.dstack([im, im, im]); m = eartri[np.where(idx >= 0, idx, len(t2))]; im[m, 2] = np.minimum(255, im[m, 2].astype(int) + 40)
        cv2.putText(im, f'{tg[-12:]} {v[5:]}', (5, 15), 0, 0.45, (0, 0, 255), 1); tiles.append(cv2.resize(im, (300, 300)))
    rows.append(np.hstack(tiles))
cv2.imwrite(sys.argv[1], np.vstack(rows))
