# r6/m/ppick.py TAG SHOTNAME x y [x y ...] : posed pick (base.npz keys at the shot weights). Per mesh: tri hit at the full-frame pixel, depth (mm toward camera), n.v, uv, centroid mm
import sys, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG, V = sys.argv[1], sys.argv[2]; pts = np.array([int(a) for a in sys.argv[3:]]).reshape(-1, 2)
bz = np.load(f'{W15}/build/{TAG}_base.npz')
shots = {s['name']: s for s in json.load(open(f'{W15}/build/{TAG}_shots.json'))}; shots.update({s['name']: s for s in json.load(open(f'{W15}/build/{TAG}_expr_shots.json'))})
sh = shots[V]; cam = shot_to_cam(sh); B = cam_basis(cam['yaw'], cam['pitch'], cam['roll'])
for m in ('Body', 'Lash', 'Teeth', 'Tongue'):
    Vp = bz[m + '/V'].astype(np.float64).copy()
    if m + '/key_names' in bz:
        names = [str(x) for x in bz[m + '/key_names']]; K = bz[m + '/keys']
        for k, w in sh.get('shapes', {}).items():
            if k in names: Vp += w * (K[names.index(k)] - K[0])
    Vt = T(Vp.astype(np.float32)); tri = T(bz[m + '/tri'].astype(np.int64)).long()
    fn = F.normalize(torch.cross(Vt[tri[:, 1]] - Vt[tri[:, 0]], Vt[tri[:, 2]] - Vt[tri[:, 0]], dim=1), dim=1); nv = (fn @ B.T)[:, 2].cpu().numpy()
    sel = torch.arange(len(tri), device=tri.device) if m == 'Lash' else torch.nonzero(T(nv) > 0)[:, 0]
    clip, _, dep = project(Vt, cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]
    r, _ = dr.rasterize(ctx(), c[None], tri[sel].int().contiguous(), (1024, 1024)); tid = r[0, ..., 3].long().cpu().numpy() - 1
    uvl = bz[m + '/loop_uv'][bz[m + '/tri_loop']]
    for x, y in pts:
        i = tid[y, x]
        if i < 0: print(m, x, y, '-'); continue
        t = int(sel[i]); cen = Vp[bz[m + '/tri'][t]].mean(0)
        print(m, x, y, 'tri', t, 'poly', int(bz[m + '/tri_poly'][t]), 'n.v %.2f' % nv[t], 'zmm %.1f' % float(((cen - np.array(cam['target'] if not torch.is_tensor(cam['target']) else cam['target'].cpu().numpy())) @ B.cpu().numpy()[2]) * 1000), 'uv', np.round(uvl[t].mean(0), 4), 'cen', np.round(cen * 1000, 1))
