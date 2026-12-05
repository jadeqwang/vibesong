# geoview.py TAG REGION [npz_with_Vb] : grey-shaded + wireframe zoom of the Body geometry at the region cameras (no texture) -> log/geo_TAG_REGION.jpg
import sys, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG, REG = sys.argv[1], sys.argv[2]; st = np.load(sys.argv[3] if len(sys.argv) > 3 else f'{W15}/build/{TAG}_fit.npz')
S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; Vb = T(st['Vb']); tri = S.btri; mats = list(b['mats']); tm = b['tri_mat']
shots = json.load(open(f'{W15}/metric/out/{TAG}/region/{REG}_shots.json'))[1:]; tiles = []
nrm = vnormals(Vb, S.ntri)
for sh in shots[:2]:
    cam = shot_to_cam(sh); clip, pix, _ = project(Vb, cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]; B = cam_basis(cam['yaw'], cam['pitch'], cam['roll'])
    fnz = (torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1) @ B.T)[:, 2]; keep = torch.nonzero(fnz > 0)[:, 0]; t2 = tri[keep].int()
    rast, _ = dr.rasterize(ctx(), c[None], t2, (1024, 1024)); nv, _ = dr.interpolate((nrm @ B.T)[None], rast, t2); nv = F.normalize(nv, dim=-1)[0]
    lit = (0.25 + 0.75 * (nv @ F.normalize(T([0.3, 0.5, 0.8]), dim=0)).clamp(0, 1)); tid = keep[(rast[0, ..., 3].long() - 1).clamp(min=0)].cpu().numpy(); cov = (rast[0, ..., 3] > 0).cpu().numpy()
    m = tm[tid]; im = (lit.cpu().numpy()[..., None] * np.array([200, 200, 200])).astype(np.uint8)
    im[cov & (m == mats.index('MH_EyeBag'))] = (im[cov & (m == mats.index('MH_EyeBag'))] * np.array([0.5, 0.5, 1.0])).astype(np.uint8)
    im[cov & (m == mats.index('MH_Inner'))] = (im[cov & (m == mats.index('MH_Inner'))] * np.array([1.0, 0.5, 0.5])).astype(np.uint8); im[~cov] = 60
    bar = rast[0, ..., :2].cpu().numpy(); edge = cov & ((bar[..., 0] < 0.03) | (bar[..., 1] < 0.03) | (1 - bar[..., 0] - bar[..., 1] < 0.03)); im[edge] = (im[edge] * 0.55).astype(np.uint8)
    tiles.append(im)
cv2.imwrite(f'{W15}/log/geo_{TAG}_{REG}.jpg', np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 90])
