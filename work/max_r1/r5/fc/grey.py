# r5/fc/grey.py OUT TAG [TAG ...] : grey n.l zooms of the Body from build/TAG_base.npz (stored custom loop normals, back faces culled like Godot):
# profile nose/lip (both), chin bottom in q34_l/q34_r/q34_high/high_front. Rows = tags.
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
st0 = dict(np.load(f'{W15}/build/n9_fit.npz')); rows = []
VIEWS = [('head_profile_l', (0, 1.432, 0.105), 6), ('head_profile_r', (0, 1.432, 0.105), 6), ('head_q34_l', (0, 1.375, 0.07), 7), ('head_q34_r', (0, 1.375, 0.07), 7),
         ('head_q34_high', (0, 1.375, 0.07), 7), ('head_high_front', (0, 1.38, 0.06), 4), ('head_q34_low', (0, 1.38, 0.06), 4)]
for tg in sys.argv[2:]:
    d = np.load(f'{W15}/build/{tg}_base.npz', allow_pickle=True); V = T(d['Body/V'].astype(np.float32)); lv = torch.as_tensor(d['Body/loop_v'].astype(np.int64), device=DEV)
    P = V[lv]; N = T(d['Body/loop_n'].astype(np.float32)); tri = torch.as_tensor(d['Body/tri_loop'].astype(np.int64), device=DEV); tiles = []
    for v, ctr, z in VIEWS:
        p = T(st0['cam_' + v]); B = cam_basis(p[0], p[1], p[2])
        cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]) / z, target=T(np.array(ctr, np.float32)))
        clip, _, _ = project(P, cam, 512); c = clip.clone(); c[:, 1] = -c[:, 1]
        fn = torch.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]], dim=1); keep = (fn @ B.T)[:, 2] > 0
        t2 = tri[keep].int().contiguous(); rast, _ = dr.rasterize(ctx(), c[None], t2, (512, 512)); n_, _ = dr.interpolate(N[None], rast, t2)
        L = F.normalize(B[2] + 0.5 * B[1] + 0.3 * B[0], dim=0); sh = (F.normalize(n_[0], dim=-1) @ L).clamp(0, 1) * 0.8 + 0.2
        im = (sh * (rast[0, ..., 3] > 0)).cpu().numpy(); im = (im * 255).astype(np.uint8); im = np.dstack([im, im, im])
        cv2.putText(im, f'{tg} {v[5:]}', (5, 15), 0, 0.45, (0, 0, 255), 1); tiles.append(cv2.resize(im, (300, 300)))
    rows.append(np.hstack(tiles))
cv2.imwrite(sys.argv[1], np.vstack(rows))
