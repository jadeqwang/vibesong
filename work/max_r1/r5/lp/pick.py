# r5/lp/pick.py TAG VIEW x y [x y ...] : culled (Godot-like) raster: which Body tri is seen at each full-frame pixel, its material, n.v, centroid (mm)
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG, V = sys.argv[1], sys.argv[2]; pts = np.array([int(a) for a in sys.argv[3:]]).reshape(-1, 2)
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long(); b = S.D['Body']; mats = list(b['mats'])
p = T(st['cam_' + V]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + V]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
fn = F.normalize(torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1), dim=1); nv = (fn @ B.T)[:, 2].cpu().numpy(); ff = torch.nonzero(T(nv) > 0)[:, 0]
clip, _, _ = project(Vb, cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]
for nm, sel in (('culled', ff), ('all', torch.arange(len(tri), device=ff.device))):
    r, _ = dr.rasterize(ctx(), c[None], tri[sel].int().contiguous(), (1024, 1024)); ids = (r[0, ..., 3].long() - 1).cpu().numpy(); s_ = sel.cpu().numpy()
    for x, y in pts:
        i = ids[y, x]; i = s_[i] if i >= 0 else -1
        print(nm, (x, y), i, mats[b['tri_mat'][i]] if i >= 0 else '-', 'n.v %.2f' % nv[i] if i >= 0 else '', np.round(st['Vb'][b['tri'][i]].mean(0) * 1000, 1).tolist() if i >= 0 else '')
