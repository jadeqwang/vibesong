# er_earpaint.py TAG [k=v] : r5 er (EAR5). Re-projection paint of the EAR uv islands (fitlib.new_uvs: MH ear uvs, overlap-free, both sides).
# The fitted ear texels are streaky (orange slashes, dark marks) and flat. Every ear-island texel = its 3D point on the current geometry, coloured by re-projecting
# the drawings that see it (front, 3/4 L/R, 3/4 high/low, high front; profiles OFF by default: their ear sits 1-2 cm further back, Jade: ear matches the FRONT),
# de-lit by the fit's SH shade, blended by facing^POW; drawing pixels that are hair / background / dark never paint (hair is hair, skin is skin); unseen texels
# (back of the ear) get a smooth pyramid fill from the seen ones. Within BORDER vertex rings of the island's open edge (ear root) it fades into the old texels.
# Edits TAG_tex_final.png in place (texture step; run after texfill, any order with jawpaint).
# k=v: pow=2 nzmin=0.12 border=1.0 erode=3 soft=1.0 views=... amt=1 (blend of new over old) hue=0.08 (min (R-B) of a skin drawing pixel)
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import fitlib, geoclean
import nvdiffrast.torch as dr
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); POW = float(Aa.get('pow', 2)); BORDER = float(Aa.get('border', 1.0)); AMT = float(Aa.get('amt', 1.0))
VIEWS = Aa.get('views', 'head_front,head_q34_l,head_q34_r,head_q34_low,head_q34_high,head_high_front').split(',')
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
ez = (b['w_ears'][b['tri']] > 0.5).all(1); sel = T(np.nonzero(ez)[0], torch.int64); tri = S.btri; nT = len(tri)
Vb = T(st['Vb']); nrm = vnormals(Vb, S.ntri); sh = T(st['sh'])
pt = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt).astype(np.float32) / 255.0; H, W = tex.shape[:2]
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
def sstep(a, b_, x): t = np.clip((x - a) / (b_ - a), 0, 1); return t * t * (3 - 2 * t)
tz = b['tri'][ez]; V0, _t, A, N0, _sk = geoclean.topo(); cnt = {}
for t3 in tz:
    for a_, b_ in ((0, 1), (1, 2), (2, 0)): k = (min(t3[a_], t3[b_]), max(t3[a_], t3[b_])); cnt[k] = cnt.get(k, 0) + 1
bv = np.zeros(len(V0), bool); bv[[x for k, c in cnt.items() if c == 1 for x in k]] = True
zv = np.zeros(len(V0), bool); zv[tz.reshape(-1)] = True; ring = np.full(len(V0), 99.0); ring[bv] = 0; cur = bv.copy()
for r in range(1, 6): nx = geoclean.grow(cur, A, 1) & zv & ~cur; ring[nx] = r; cur |= nx
beta_v = sstep(0.0, BORDER, ring) if BORDER > 0 else np.ones(len(V0))
cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov = r2[0, ..., 3] > 0
att = torch.cat([Vb[tri[sel]].reshape(-1, 3), nrm[tri[sel]].reshape(-1, 3), T(beta_v)[tri[sel]].reshape(-1, 1)], 1).contiguous()
a_, _ = dr.interpolate(att[None], r2, ti); a_ = a_[0][cov]; P = a_[:, :3]; N = F.normalize(a_[:, 3:6], dim=-1); beta = a_[:, 6].cpu().numpy()
yv, xv = np.nonzero(cov.cpu().numpy()); yi = H - 1 - yv
old = tex[yi, xv]
acc = np.zeros((len(P), 3), np.float64); wsum = np.zeros(len(P)); RZ = 2048
fn_all = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1)
VW = {v: float(x) for v, x in (kv.split(':') for kv in Aa.get('vw', 'head_front:1').split(','))}
for v in VIEWS:
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    t = target(v); clean = defreckle(t['raw'], t['masks'])[0]; e_ = int(Aa.get('erode', 3))
    ok = cv2.erode(t['face'].astype(np.uint8), np.ones((e_, e_), np.uint8)) & (cv2.dilate((t['other'] | t['masks']['dark']).astype(np.uint8), np.ones((5, 5), np.uint8)) == 0)
    keep = (fn_all @ B.T)[:, 2] > 0; t2 = tri[keep].int(); clip, _, _ = project(Vb, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], t2, (RZ, RZ)); qz = ((Vb - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, t2); zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], -9.0))
    _, pix, _ = project(P, cam, 1024); q = (P - tgt) @ B.T; nv = N @ B.T; ix = (pix[:, 0] * 2).long().clamp(0, RZ - 1); iy = (pix[:, 1] * 2).long().clamp(0, RZ - 1)
    vis = (q[:, 2] >= zb[iy, ix] - 0.0010).cpu().numpy(); nz = nv[:, 2].cpu().numpy(); mx = pix[:, 0].cpu().numpy().astype(np.float32); my = pix[:, 1].cpu().numpy().astype(np.float32)
    k_ = (-len(mx)) % 2048; ax = np.pad(mx, (0, k_)).reshape(-1, 2048); ay = np.pad(my, (0, k_)).reshape(-1, 2048)
    refc = cv2.remap(clean, ax, ay, cv2.INTER_LINEAR).reshape(-1, 3)[:len(mx)].astype(np.float32) / 255.0; okp = cv2.remap(ok.astype(np.float32), ax, ay, cv2.INTER_LINEAR).reshape(-1)[:len(mx)]
    shade = (sh9(nv)[:, :, None] * sh[None]).sum(1).clamp(min=0.25).cpu().numpy(); alb = srgb(np.clip(lin(refc[:, ::-1]) / shade, 0, 1))[:, ::-1]
    w = VW.get(v, 1.0) * vis * (okp > 0.99) * ((refc[:, 2] - refc[:, 0]) > float(Aa.get('hue', 0.08))) * (nz > float(Aa.get('nzmin', 0.12))) * np.clip(nz, 0, 1) ** POW * (mx > 2) * (mx < 1021) * (my > 2) * (my < 1021)
    acc += alb * w[:, None]; wsum += w; print(f'EREARPAINT {v:16s} texels painted {int((w > 0.02).sum())}', flush=True)
newc = np.zeros((H, W, 3), np.float32); kn = np.zeros((H, W), np.float32); isl = np.zeros((H, W), np.float32)
WK = float(Aa.get('wk', 0.05)); seen = wsum > 0.01; newc[yi, xv] = np.where(seen[:, None], acc / np.maximum(wsum, 1e-6)[:, None], 0); kn[yi, xv] = np.clip(wsum / WK, 0, 1) * seen; isl[yi, xv] = 1
fill = np.zeros_like(newc); den = np.zeros((H, W), np.float32)
for sg in (4, 10, 25, 60):
    a2 = cv2.GaussianBlur(newc * kn[..., None], (0, 0), sg); d2 = cv2.GaussianBlur(kn * isl, (0, 0), sg); use = (den < 1e-3) & (d2 > 1e-4); fill[use] = a2[use] / d2[use][:, None]; den[use] = 1
painted = newc * kn[..., None] + fill * (1 - kn[..., None])
painted = np.where(isl[..., None] > 0, cv2.GaussianBlur(painted, (0, 0), float(Aa.get('soft', 1.0))), painted)
bt = np.zeros((H, W), np.float32); bt[yi, xv] = beta * AMT; ot = np.zeros((H, W, 3), np.float32); ot[yi, xv] = old
out = np.where(isl[..., None] > 0, ot * (1 - bt[..., None]) + painted * bt[..., None], tex)
from scipy import ndimage as ndi
dist, idx = ndi.distance_transform_edt(isl == 0, return_indices=True)
for u0 in (0.36, 0.52):   # pad each ear island rectangle outwards (bilinear / mip sampling at the rim)
    rect = np.zeros((H, W), bool); rect[int(H * (1 - 0.02 - 0.11)) - 10:int(H * (1 - 0.02)) + 10, int(W * u0) - 10:int(W * (u0 + 0.12)) + 10] = True
    pad = rect & (isl == 0) & (dist < 9); out[pad] = out[idx[0][pad], idx[1][pad]]
os.makedirs(f'{W15}/r5/er', exist_ok=True)
y0_, y1_ = int(H * (1 - 0.13)) - 20, int(H * 0.98) + 20; x0_, x1_ = int(W * 0.36) - 20, int(W * 0.64) + 20
cv2.imwrite(f'{W15}/r5/er/earpaint_{TAG}.jpg', np.vstack([(tex[y0_:y1_, x0_:x1_] * 255), (out[y0_:y1_, x0_:x1_] * 255), np.dstack([kn, isl, isl * 0])[y0_:y1_, x0_:x1_] * 255]).clip(0, 255).astype(np.uint8))
cv2.imwrite(pt, (out * 255).clip(0, 255).astype(np.uint8))
print('EREARPAINT', TAG, 'ear texels', int(isl.sum()), 'seen', int(seen.sum()), 'strong', int((kn > 0.99).sum()), 'border-faded', int((beta < 0.99).sum()), flush=True)
