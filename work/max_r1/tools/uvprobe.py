# uvprobe.py TAG : r4 UV probe of the chin/jaw/neck zone. (1) per-triangle texel density (uv area / 3D area) vs the face median; (2) uv overlap: texels covered by
# >1 front-facing-anywhere triangle of the zone + others; (3) a UV-coded render (R=u, G=v) of the profiles and q34_low at the fit cameras -> log/uvprobe_TAG.jpg
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; st = np.load(f'{W15}/build/{TAG}_fit.npz'); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
V = st['Vb']; tri = b['tri']; uv = S.buv.cpu().numpy().reshape(-1, 3, 2); mats = list(b['mats']); tm = b['tri_mat']
P = V[tri]; a3 = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); a2 = 0.5 * np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1]))
c = P.mean(1); face = tm == mats.index('MH_Face'); dens = a2 / np.maximum(a3, 1e-12)
zone = (c[:, 1] < 1.40) & (c[:, 1] > 1.29) & (np.abs(c[:, 0]) < 0.08) & (c[:, 2] > -0.04)
med = np.median(dens[face & (c[:, 1] > 1.40) & (c[:, 2] > 0.05)])
for nm, m in (('zone MH_Face', zone & face), ('zone MH_Skin', zone & (tm == mats.index('MH_Skin'))), ('zone Inner', zone & (tm == mats.index('MH_Inner')))):
    if m.any(): print(f'UVPROBE {nm}: tris {m.sum()} density/face median: p10 {np.percentile(dens[m]/med,10):.3f} p50 {np.median(dens[m]/med):.3f} p90 {np.percentile(dens[m]/med,90):.3f}')
# overlap: rasterise the uv triangles of all face tris; count coverage per texel at 1024
R = 1024; cnt = np.zeros((R, R), np.int32); zc = np.zeros((R, R), np.int32)
for i in np.nonzero(face)[0]:
    pts = (uv[i] * R).astype(np.int32); m_ = np.zeros((R, R), np.uint8); cv2.fillConvexPoly(m_, pts, 1); cnt += m_
    if zone[i]: zc += m_
ov = (zc > 0) & (cnt > 1); print('UVPROBE zone texels', int((zc > 0).sum()), 'shared with another tri', int(ov.sum()))
# UV-coded render
tiles = []
for v in ('head_profile_l', 'head_profile_r', 'head_front', 'head_q34_l', 'head_q34_high'):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    Vb = T(V); clip, _, _ = project(Vb, cam, 1024); cc = clip.clone(); cc[:, 1] = -cc[:, 1]
    fnz = (torch.cross(Vb[S.btri[:, 1]] - Vb[S.btri[:, 0]], Vb[S.btri[:, 2]] - Vb[S.btri[:, 0]], dim=1) @ B.T)[:, 2]; keep = torch.nonzero(fnz > 0)[:, 0]
    t2 = S.btri[keep].int(); rast, _ = dr.rasterize(ctx(), cc[None], t2, (1024, 1024)); tid = keep[(rast[0, ..., 3].long() - 1).clamp(min=0)]; cov = (rast[0, ..., 3] > 0)
    cuv = S.buv.reshape(-1, 3, 2)[keep].reshape(-1, 2); ti = torch.arange(len(keep) * 3, device=DEV).reshape(-1, 3).int(); u_, _ = dr.interpolate(cuv[None], rast, ti)
    u_ = u_[0].cpu().numpy(); im = np.zeros((1024, 1024, 3), np.uint8); im[..., 2] = (u_[..., 0] * 255 * 6 % 255); im[..., 1] = (u_[..., 1] * 255 * 6 % 255); im[..., 0] = np.where(face[tid.cpu().numpy()], 0, 200); isl_ = (u_[..., 0] > 0.66) & (u_[..., 1] < 0.16); im[isl_] = (255, 0, 255); im[~cov.cpu().numpy()] = 0
    tiles.append(im[480:840, 250:610] if 'profile_l' in v else im[480:840, 420:780] if 'profile_r' in v else im[500:860, 330:690])
cv2.imwrite(f'{W15}/log/uvprobe_{TAG}.jpg', cv2.resize(np.hstack(tiles), None, fx=1.4, fy=1.4, interpolation=cv2.INTER_NEAREST))
