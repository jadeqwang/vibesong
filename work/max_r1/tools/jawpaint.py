# jawpaint.py TAG : r4 paint of the chin/jaw underside + neck uv island (fitlib.jaw_zone_tris; needs JAWUV=1 for the whole build). Every island texel = its 3D point on
# the current geometry, coloured by re-projecting the drawings that see it (front, 3/4 L/R, 3/4 low/high, both profiles), de-lit by the fit's SH shade at that view, blended
# by facing^POW; drawing pixels that are hair / collar / background never paint skin (Jade: hair is hair, skin is skin) -> unseen texels get a smooth fill. Within BORDER
# vertex rings of the island edge it fades into the old texels at the old (spherical) uv, so the jaw edge has no seam. Island padded 10 texels outwards. Edits TAG_tex_final.png.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import fitlib, geoclean
import nvdiffrast.torch as dr
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); POW = float(Aa.get('pow', 3)); BORDER = float(Aa.get('border', 1.5))
VIEWS = Aa.get('views', 'head_front,head_q34_l,head_q34_r,head_q34_low,head_q34_high,head_profile_l,head_profile_r').split(',')
assert os.environ.get('JAWUV'), 'jawpaint needs JAWUV=1'
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
os.environ.pop('JAWUV'); uv_old, _, _ = new_uvs(S.D); os.environ['JAWUV'] = '1'; uv_old = T(uv_old)
jz = jaw_zone_tris(b); sel = T(np.nonzero(jz)[0], torch.int64); tri = S.btri; nT = len(tri)
Vb = T(st['Vb']); nrm = vnormals(Vb, S.ntri); sh = T(st['sh'])
pt = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt).astype(np.float32) / 255.0; H, W = tex.shape[:2]
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
def sstep(a, b_, x): t = np.clip((x - a) / (b_ - a), 0, 1); return t * t * (3 - 2 * t)
# border fade per vertex: graph rings from the island's open edge
tz = b['tri'][jz]; V0, _t, A, N0, _sk = geoclean.topo(); cnt = {}
for t3 in tz:
    for a_, b_ in ((0, 1), (1, 2), (2, 0)): k = (min(t3[a_], t3[b_]), max(t3[a_], t3[b_])); cnt[k] = cnt.get(k, 0) + 1
bv = np.zeros(len(V0), bool); bv[[x for k, c in cnt.items() if c == 1 for x in k]] = True
zv = np.zeros(len(V0), bool); zv[tz.reshape(-1)] = True; ring = np.full(len(V0), 99.0); ring[bv] = 0; cur = bv.copy()
for r in range(1, 6): nx = geoclean.grow(cur, A, 1) & zv & ~cur; ring[nx] = r; cur |= nx
beta_v = sstep(0.0, BORDER, ring) if BORDER > 0 else np.ones(len(V0))
# texel raster of the island
cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov = r2[0, ..., 3] > 0
att = torch.cat([Vb[tri[sel]].reshape(-1, 3), nrm[tri[sel]].reshape(-1, 3), uv_old.reshape(nT, 3, 2)[sel].reshape(-1, 2), T(beta_v)[tri[sel]].reshape(-1, 1)], 1).contiguous()
a_, _ = dr.interpolate(att[None], r2, ti); a_ = a_[0][cov]; P = a_[:, :3]; N = F.normalize(a_[:, 3:6], dim=-1); UO = a_[:, 6:8].cpu().numpy(); beta = a_[:, 8].cpu().numpy()
yv, xv = np.nonzero(cov.cpu().numpy()); yi = H - 1 - yv
def remap_list(img, x, y):   # cv2.remap on a flat list of points (rows of 2048: remap maps are limited to SHRT_MAX)
    k_ = (-len(x)) % 2048; ax = np.pad(x.astype(np.float32), (0, k_)).reshape(-1, 2048); ay = np.pad(y.astype(np.float32), (0, k_)).reshape(-1, 2048)
    o_ = cv2.remap(img, ax, ay, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return o_.reshape(-1, *o_.shape[2:])[:len(x)]
old = remap_list(tex, UO[:, 0] * W - 0.5, (1 - UO[:, 1]) * H - 0.5)
acc = np.zeros((len(P), 3), np.float64); wsum = np.zeros(len(P)); RZ = 2048
fn_all = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1)
for v in VIEWS:
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    t = target(v); clean = defreckle(t['raw'], t['masks'])[0]
    ok = cv2.erode(t['face'].astype(np.uint8), np.ones((int(Aa.get('erode', 15)),) * 2, np.uint8)) & (cv2.dilate((t['other'] | t['masks']['dark']).astype(np.uint8), np.ones((11, 11), np.uint8)) == 0)
    keep = (fn_all @ B.T)[:, 2] > 0; t2 = tri[keep].int(); clip, _, _ = project(Vb, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], t2, (RZ, RZ)); qz = ((Vb - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, t2); zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], -9.0))
    _, pix, _ = project(P, cam, 1024); q = (P - tgt) @ B.T; nv = N @ B.T; ix = (pix[:, 0] * 2).long().clamp(0, RZ - 1); iy = (pix[:, 1] * 2).long().clamp(0, RZ - 1)
    vis = (q[:, 2] >= zb[iy, ix] - 0.0010).cpu().numpy(); nz = nv[:, 2].cpu().numpy(); mx = pix[:, 0].cpu().numpy().astype(np.float32); my = pix[:, 1].cpu().numpy().astype(np.float32)
    k_ = (-len(mx)) % 2048; ax = np.pad(mx, (0, k_)).reshape(-1, 2048); ay = np.pad(my, (0, k_)).reshape(-1, 2048)
    refc = cv2.remap(clean, ax, ay, cv2.INTER_LINEAR).reshape(-1, 3)[:len(mx)].astype(np.float32) / 255.0; okp = cv2.remap(ok.astype(np.float32), ax, ay, cv2.INTER_LINEAR).reshape(-1)[:len(mx)]
    shade = (sh9(nv)[:, :, None] * sh[None]).sum(1).clamp(min=0.25).cpu().numpy(); alb = srgb(np.clip(lin(refc[:, ::-1]) / shade, 0, 1))[:, ::-1]
    w = vis * (okp > 0.99) * ((refc[:, 2] - refc[:, 0]) > 0.12) * (nz > float(Aa.get('nzmin', 0.25))) * np.clip(nz, 0, 1) ** POW * (mx > 2) * (mx < 1021) * (my > 2) * (my < 1021)
    acc += alb * w[:, None]; wsum += w; print(f'JAWPAINT {v:16s} texels painted {int((w > 0.02).sum())}', flush=True)
newc = np.zeros((H, W, 3), np.float32); kn = np.zeros((H, W), np.float32); isl = np.zeros((H, W), np.float32)
seen = wsum > 0.02; newc[yi, xv] = np.where(seen[:, None], acc / np.maximum(wsum, 1e-6)[:, None], 0); kn[yi, xv] = np.clip(wsum / 0.08, 0, 1) * seen; isl[yi, xv] = 1   # (bug fixed r4: weakly-seen texels carried black)
# unseen / weakly seen texels: pyramid fill from the seen ones (inside the island)
fill = np.zeros_like(newc); den = np.zeros((H, W), np.float32)
for sg in (6, 16, 40, 100):
    a2 = cv2.GaussianBlur(newc * kn[..., None], (0, 0), sg); d2 = cv2.GaussianBlur(kn, (0, 0), sg); use = (den < 1e-3) & (d2 > 1e-4); fill[use] = a2[use] / d2[use][:, None]; den[use] = 1
painted = newc * kn[..., None] + fill * (1 - kn[..., None])
painted = np.where(isl[..., None] > 0, cv2.GaussianBlur(painted, (0, 0), float(Aa.get('soft', 1.5))), painted)   # drawings are soft here: no pixel grain from the de-lighting
bt = np.zeros((H, W), np.float32); bt[yi, xv] = beta; ot = np.zeros((H, W, 3), np.float32); ot[yi, xv] = old
if Aa.get('oldclean'):   # r5: old border texels that are not skin (hair / shadow junk from the spherical UV) are replaced by the new paint
    lo_, lp_ = ot.mean(2), painted.mean(2); bad_ = (isl > 0) & ((lo_ < 0.8 * lp_) | (ot[..., 2] - ot[..., 0] < 0.6 * (painted[..., 2] - painted[..., 0])))
    bad_ = cv2.dilate(bad_.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; print('JAWPAINT oldclean texels', int((bad_ & (bt < 0.99) & (isl > 0)).sum()), flush=True)
    bt = np.where(bad_, 1.0, bt).astype(np.float32); bt = np.where(isl > 0, cv2.GaussianBlur(bt, (0, 0), 2.0), bt)
out = np.where(isl[..., None] > 0, ot * (1 - bt[..., None]) + painted * bt[..., None], tex)
# pad the island rectangle outwards (mip / bilinear sampling at the rim)
from scipy import ndimage as ndi
u0, v0, du, dv = fitlib.JAW_ISL; rect = np.zeros((H, W), bool); rect[int(H * (1 - v0 - dv)) - 12:int(H * (1 - v0)) + 12, int(W * u0) - 12:int(W * (u0 + du)) + 12] = True
dist, idx = ndi.distance_transform_edt(isl == 0, return_indices=True); pad = rect & (isl == 0) & (dist < 11); out[pad] = out[idx[0][pad], idx[1][pad]]
cv2.imwrite(f'{W15}/log/jawpaint_{TAG}_kn.jpg', (np.dstack([kn, isl, isl * 0]) * 255).astype(np.uint8)[int(H * (1 - fitlib.JAW_ISL[1] - fitlib.JAW_ISL[3])) - 20:int(H * (1 - fitlib.JAW_ISL[1])) + 20, int(W * fitlib.JAW_ISL[0]) - 20:int(W * (fitlib.JAW_ISL[0] + fitlib.JAW_ISL[2])) + 20]); cv2.imwrite(pt, (out * 255).clip(0, 255).astype(np.uint8)); cv2.imwrite(f'{W15}/log/jawpaint_{TAG}.jpg', (out[int(H * (1 - v0 - dv)) - 20:int(H * (1 - v0)) + 20, int(W * u0) - 20:int(W * (u0 + du)) + 20] * 255).astype(np.uint8))
print('JAWPAINT island texels', int(isl.sum()), 'seen', int(seen.sum()), 'border-faded', int((beta < 0.99).sum()), flush=True)
_lo = np.nonzero(wsum < 0.02)[0]
if len(_lo): print('JAWPAINT unseen texels: 3D centroid (mm)', (P[_lo].mean(0).cpu().numpy() * 1000).round(0), 'spread', (P[_lo].std(0).cpu().numpy() * 1000).round(0))
