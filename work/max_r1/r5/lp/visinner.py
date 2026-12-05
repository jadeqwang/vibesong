# r5/lp/visinner.py TAG out.npz : (copy of r5/nz/visinner.py) mouth-bag MH_Inner tris visible in the culled raster (like Godot), mouth box y 1.38-1.418 |x|<.04
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import os
import nvdiffrast.torch as dr
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long(); b = S.D['Body']; mats = list(b['mats'])
inn = b['tri_mat'] == mats.index('MH_Inner'); c = st['Vb'][b['tri']].mean(1); box = inn & (c[:, 1] > 1.38) & (c[:, 1] < float(os.environ.get("LPY1", "1.418"))) & (np.abs(c[:, 0]) < 0.04) & (c[:, 2] > 0.06)
seen = np.zeros(len(tri), int)
for V in ['head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r', 'head_q34_high', 'head_q34_low', 'head_high_front']:
    p = T(st['cam_' + V]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + V]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); ff = torch.nonzero((fn @ B.T)[:, 2] > 0)[:, 0]
    clip, _, _ = project(Vb, cam, 4096); cc = clip.clone(); cc[:, 1] = -cc[:, 1]; r, _ = dr.rasterize(ctx(), cc[None], tri[ff].int().contiguous(), (4096, 4096)); ids = (r[0, ..., 3].long() - 1).cpu().numpy(); ids = ff.cpu().numpy()[ids[ids >= 0]]
    u, n = np.unique(ids, return_counts=True); k = box[u] & (n >= 3); seen[u[k]] += n[k]; print(V, 'inner box tris seen', int(k.sum()), int(n[k].sum()), 'px')
sel = np.nonzero(seen > 0)[0]; print('total', len(sel), sel.tolist()); np.savez(sys.argv[2], tris=sel)
for i in sel: print('T', int(i), 'px', int(seen[i]), 'c', np.round(c[i] * 1000, 1).tolist())
