# er_ghostwipe.py TAG [k=v] : r5 er (EAR5). Profile GHOST EAR wipe. viewpaint's profile paint projected the drawn profile ear onto the SKULL behind the mesh ear
# (the drawings put the ear 1-2 cm further back than front/3-4; Jade: the ear matches the FRONT): with the r3 ear card on the mesh ear, profiles show two ears
# (texpick ert head_profile_l: the second ear = spherical-uv skull texels u .77-.80 v .70-.81, n.v .95). Every skull texel (non-ear, non-inner skin tri in the
# spherical uv) whose 3D point projects inside the drawn ear ellipse of a profile view (visible, facing it) is replaced by a smooth fill from the surrounding
# skin-hued texels (hair-dark texels never feed the fill: hair is hair, skin is skin). Soft edge. Edits TAG_tex_final.png. Debug r5/er/ghost_TAG.jpg.
# k=v: rx=62 ry=88 (ellipse radii px @1024 round the drawn ear centre) soft=0.25 (edge width, fraction of radius) nzmin=0.2
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(Aa.get(k, d))
DRAWN = {'head_profile_l': (622, 445), 'head_profile_r': (450, 445)}   # = featcard.py EARCARD drawn ear centres
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; tri = S.btri.long(); nT = len(tri); Vb = T(st['Vb']); nrm = vnormals(Vb, S.ntri)
ear_t = (b['w_ears'][b['tri']] > 0.5).all(1); uvn = S.buv.reshape(nT, 3, 2).cpu().numpy()
# skull tris: skin, not ear, uv spread > 0 (swatch tris share one point), not in the jaw island rectangle
spread = uvn.max(1) - uvn.min(1); swatch = spread.max(1) < 1e-6; inner = S.tri_inner.cpu().numpy() > 0.5
cand = ~ear_t & ~swatch & ~inner & (np.abs(b['V'][b['tri']].mean(1)[:, 0]) > 0.045)
sel = T(np.nonzero(cand)[0], torch.int64)
pt = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt).astype(np.float32) / 255.0; H, W = tex.shape[:2]
cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov = r2[0, ..., 3] > 0
att = torch.cat([Vb[tri[sel]].reshape(-1, 3), nrm[tri[sel]].reshape(-1, 3)], 1).contiguous(); a_, _ = dr.interpolate(att[None], r2, ti); a_ = a_[0][cov]; P = a_[:, :3]; N = F.normalize(a_[:, 3:6], dim=-1)
yv, xv = np.nonzero(cov.cpu().numpy()); yi = H - 1 - yv; zmask = np.zeros(len(P), np.float32); RZ = 2048
fn_all = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1)
for v, (dx, dy) in DRAWN.items():
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    keep = (fn_all @ B.T)[:, 2] > 0; t2 = tri[keep].int(); clip, _, _ = project(Vb, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], t2, (RZ, RZ)); qz = ((Vb - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, t2); zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], -9.0))
    _, pix, _ = project(P, cam, 1024); q = (P - tgt) @ B.T; nz = (N @ B.T)[:, 2]; ix = (pix[:, 0] * 2).long().clamp(0, RZ - 1); iy = (pix[:, 1] * 2).long().clamp(0, RZ - 1)
    vis = (q[:, 2] >= zb[iy, ix] - 0.002) & (nz > fa('nzmin', 0.2)); px = pix.cpu().numpy()
    el = np.sqrt(((px[:, 0] - dx) / fa('rx', 62)) ** 2 + ((px[:, 1] - dy) / fa('ry', 88)) ** 2); sf = fa('soft', 0.25)
    side = (P[:, 0] > 0) if v.endswith('_l') else (P[:, 0] < 0); em = torch.as_tensor(b['w_ears'] > 0.5, device=DEV) & ((Vb[:, 0] > 0) if v.endswith('_l') else (Vb[:, 0] < 0)); ez = float(Vb[em][:, 2].mean())
    behind = (side & (P[:, 2] < ez + fa('zfront', 0.0))).cpu().numpy()   # only skull behind the mesh ear centre: the cheek / tragus in front keeps its (front / 3-4 painted) texels
    m = np.clip((1 + sf - el) / sf, 0, 1) * vis.cpu().numpy() * behind; zmask = np.maximum(zmask, m); print(f'ERGHOST {v} texels in drawn-ear ellipse {int((m > 0.5).sum())}', flush=True)
Z = np.zeros((H, W), np.float32); Z[yi, xv] = zmask; isl = np.zeros((H, W), np.float32); isl[yi, xv] = 1
skinhue = ((tex[..., 2] - tex[..., 0]) > 0.10) & (tex.sum(2) > 1.0)
src = (isl > 0) & (Z < 0.01) & skinhue; src = src.astype(np.float32)
fill = np.zeros_like(tex); den = np.zeros((H, W), np.float32)
for sg in (8, 20, 50, 120):
    a2 = cv2.GaussianBlur(tex * src[..., None], (0, 0), sg); d2 = cv2.GaussianBlur(src, (0, 0), sg); use = (den < 1e-3) & (d2 > 0.02); fill[use] = a2[use] / d2[use][:, None]; den[use] = 1
Zs = cv2.GaussianBlur(Z, (0, 0), 2.0) * (den > 0)
out = tex * (1 - Zs[..., None]) + fill * Zs[..., None]
ys, xs = np.nonzero(Zs > 0.01)
if len(ys):
    y0, y1, x0, x1 = max(ys.min() - 30, 0), ys.max() + 30, max(xs.min() - 30, 0), xs.max() + 30
    cv2.imwrite(f'{W15}/r5/er/ghost_{TAG}.jpg', cv2.resize(np.hstack([tex[y0:y1, x0:x1], out[y0:y1, x0:x1], np.dstack([Zs, src, Zs * 0])[y0:y1, x0:x1]]) * 255, None, fx=0.5, fy=0.5).clip(0, 255).astype(np.uint8))
cv2.imwrite(pt, (out * 255).clip(0, 255).astype(np.uint8)); print('ERGHOST', TAG, 'wiped texels', int((Zs > 0.5).sum()), flush=True)
