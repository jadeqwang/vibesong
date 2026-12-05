# pick.py TAG REGION SHOTIDX x0 y0 x1 y1 : which Body triangles / vertices are seen inside a pixel box of the geoview image (1024 px tile) -> prints vertex ids, base + fit positions, material
import sys, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG, REG, SI = sys.argv[1], sys.argv[2], int(sys.argv[3]); x0, y0, x1, y1 = [int(a) for a in sys.argv[4:8]]
st = np.load(f'{W15}/build/{TAG}_fit.npz'); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; Vb = T(st['Vb']); tri = S.btri; mats = list(b['mats']); tm = b['tri_mat']
sh = json.load(open(f'{W15}/metric/out/{TAG}/region/{REG}_shots.json'))[1:][SI]
cam = shot_to_cam(sh); clip, pix, _ = project(Vb, cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]; B = cam_basis(cam['yaw'], cam['pitch'], cam['roll'])
fnz = (torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1) @ B.T)[:, 2]; keep = torch.nonzero(fnz > 0)[:, 0]; t2 = tri[keep].int()
rast, _ = dr.rasterize(ctx(), c[None], t2, (1024, 1024)); tid = keep[(rast[0, ..., 3].long() - 1).clamp(min=0)].cpu().numpy(); cov = (rast[0, ..., 3] > 0).cpu().numpy()
ts, cnt = np.unique(tid[y0:y1, x0:x1][cov[y0:y1, x0:x1]], return_counts=True); V0 = b['V']; Vn = st['Vb']; px = pix.cpu().numpy()
print('tris', len(ts)); vs = np.unique(b['tri'][ts])
for t_, n_ in zip(ts, cnt): print('T', t_, mats[tm[t_]], 'px', n_, 'v', b['tri'][t_])
for v in vs: print('V', v, 'base', V0[v].round(4), 'fit', Vn[v].round(4), 'pix', px[v].round(0))
