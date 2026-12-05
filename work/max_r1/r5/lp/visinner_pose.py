# r5/lp/visinner_pose.py BASE.npz SHOTS.json out.npz : mouth-bag (MH_Inner) tris visible in the culled raster of each EXPRESSION shot (posed with the base keys at the shot weights)
import sys, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
bz = np.load(sys.argv[1]); names = [str(x) for x in bz['Body/key_names']]; V0 = bz['Body/V']; K = bz['Body/keys']
S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; n0 = len(b['V']); tri = S.btri.long(); mats = list(b['mats']); inn = b['tri_mat'] == mats.index('MH_Inner')
seen = {}
for sh in json.load(open(sys.argv[2])):
    Vp = V0.copy()
    for k, w in sh['shapes'].items():
        if k in names: Vp = Vp + w * (K[names.index(k)] - V0)
    Vb = T(Vp[:n0].astype(np.float32)); cam = shot_to_cam(sh); B = cam_basis(cam['yaw'], cam['pitch'], cam['roll'])
    fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); ff = torch.nonzero((fn @ B.T)[:, 2] > 0)[:, 0]
    clip, _, _ = project(Vb, cam, 4096); cc = clip.clone(); cc[:, 1] = -cc[:, 1]; r, _ = dr.rasterize(ctx(), cc[None], tri[ff].int().contiguous(), (4096, 4096)); ids = (r[0, ..., 3].long() - 1).cpu().numpy(); ids = ff.cpu().numpy()[ids[ids >= 0]]
    u, n = np.unique(ids, return_counts=True); k = inn[u] & (n >= 3); c = Vp[b['tri'][u[k]]].mean(1)
    print(sh['name'], 'inner tris seen', int(k.sum()), int(n[k].sum()), 'px'); seen[sh['name']] = (u[k], n[k], c)
np.savez(sys.argv[3], **{f'{s}_tris': v[0] for s, v in seen.items()}, **{f'{s}_px': v[1] for s, v in seen.items()}, **{f'{s}_c': v[2] for s, v in seen.items()})
