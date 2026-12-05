# earpaint22.py solve SRC [k=v] | apply TAG [k=v] : r21 ear (wave two). The ear paint is authored (cheek base x sky-visibility), so its big light / dark pattern is not
# the drawn one (flat ear). The model ear OUTLINE matches the drawings in front and both 3/4 (tools/ear22_probe.py), so the drawn tone can be transferred at low frequency:
#   solve SRC : for each view (front, 3/4 l, 3/4 r) gain = lowpass(drawing) / lowpass(Godot render of SRC, metric/out/SRC/VIEW.png) in IMAGE space (masked to skin pixels of
#               both: no hair strands, sigma px `sig`), sampled per ear texel through the fit camera (visible + facing texels only), blended over views by facing weight,
#               clamped, blurred in uv, multiplied into the frozen CUMULATIVE gain file build/ear22_gain.npz (GAIN env S22_EARGAIN overrides the path). Re-run on a build
#               that already applied the gain = one more refinement step.
#   apply TAG : build/TAG_tex_final.png ear texels x gain (texture step: after skinclean, BEFORE neckalpha21). Layout-stable: ear uvs do not change between builds.
# k=v: sig=3.0 lo=0.5 hi=1.5 uvblur=2.0 amt=1.0 rings=1 views=head_front,head_q34_l,head_q34_r
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import geoclean
import nvdiffrast.torch as dr
MODE, TAG = sys.argv[1], sys.argv[2]; A_ = dict(a.split('=') for a in sys.argv[3:] if '=' in a); fa = lambda k, d: float(A_.get(k, d)); GP = os.environ.get('S22_EARGAIN', f'{W15}/build/ear22_gain.npz')
RR = '/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'; pt = f'{W15}/build/{TAG}_tex_final.png'
if MODE == 'apply':
    g = np.load(GP); tex = cv2.imread(pt, cv2.IMREAD_UNCHANGED).astype(np.float32); G = g['gain'].astype(np.float32); m = g['mask'].astype(np.float32)[..., None]; amt = fa('amt', 1.0)
    y0, x0 = g['org']; h, w = G.shape[:2]; sub = tex[y0:y0 + h, x0:x0 + w, :3]; tex[y0:y0 + h, x0:x0 + w, :3] = sub * (1 - m) + sub * (G ** amt) * m
    cv2.imwrite(pt, tex.clip(0, 255).astype(np.uint8)); print('EARPAINT22 apply', TAG, 'texels', int((m > 0.5).sum()), 'gain p5/50/95', np.percentile(G[m[..., 0] > 0.5], [5, 50, 95]).round(2), flush=True); sys.exit()
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); skin_t = S.tri_inner < 0.5; nrm = vnormals(Vb, S.ntri)
_V0, _tri, _A, _N, _sk = geoclean.topo(); ear_all = S.D['Body']['w_ears'] > 0.5; used = np.abs(_N).sum(1) > 0; tex = cv2.imread(pt); H, W = tex.shape[:2]
zone = geoclean.grow(ear_all, _A, int(fa('rings', 1))) & used; wv = ear_all.astype(np.float32)
sel = torch.nonzero(skin_t & T(zone[_tri].all(1), torch.bool))[:, 0]
cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); covt = r2[0, ..., 3] > 0
Pt, _ = dr.interpolate(Vb[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); Nt, _ = dr.interpolate(nrm[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); Wt, _ = dr.interpolate(T(wv)[tri[sel]].reshape(-1, 1).contiguous()[None], r2, ti)
Pt = Pt[0][covt]; Nt = F.normalize(Nt[0][covt], dim=-1); Wt = Wt[0][covt][:, 0]
def fcam(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]), B
SIG = fa('sig', 3.0); num = torch.zeros(len(Pt), 3, device=DEV); den = torch.zeros(len(Pt), device=DEV); dbg = []
for v in A_.get('views', 'head_front,head_q34_l,head_q34_r').split(','):
    cam, B = fcam(v); R = 2048; clip, pix, _ = project(Vb, cam, 1024); c_ = clip.clone(); c_[:, 1] = -c_[:, 1]
    fnz = (torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1) @ B.T)[:, 2]; t2 = tri[fnz > 0].int()
    rast, _ = dr.rasterize(ctx(), c_[None], t2, (R, R)); zb, _ = dr.interpolate(clip[:, 2:3].contiguous()[None], rast, t2); zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], 9.0))
    cp, pp, _ = project(Pt, cam, 1024); xi = (pp[:, 0] * R / 1024).long().clamp(0, R - 1); yi = (pp[:, 1] * R / 1024).long().clamp(0, R - 1)
    zn = torch.stack([zb[(yi + dy).clamp(0, R - 1), (xi + dx).clamp(0, R - 1)] for dy in (-1, 0, 1) for dx in (-1, 0, 1)])
    ztol = float(A_.get('ztol', 0.004)); vis = ((cp[:, 2][None] - zn).abs().min(0).values < ztol * float((clip[:, 2].max() - clip[:, 2].min())))
    ref = cv2.imread(f'{RR}/{v}.png').astype(np.float32); ren = cv2.imread(f'{W15}/metric/out/{TAG}/{v}.png').astype(np.float32)
    if ref.shape[0] != 1024: ref = cv2.resize(ref, (1024, 1024), interpolation=cv2.INTER_AREA)
    sk = np.load(f'{W15}/metric/ref/{v}_masks.npz')['skin'].astype(np.uint8); ok_ref = cv2.erode(sk, np.ones((3, 3), np.uint8)) * (ref.sum(2) > 200); ok_ren = (ren.sum(2) > 200) & (ren[..., 2] > ren[..., 0] * 1.15)   # skin-coloured pixels only (hair is black, collar white)
    ok_ren = cv2.erode(ok_ren.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32); ok_ref = ok_ref.astype(np.float32)
    lp = lambda im, m: cv2.GaussianBlur(im * m[..., None], (0, 0), SIG) / np.maximum(cv2.GaussianBlur(m, (0, 0), SIG), 1e-3)[..., None]
    lr = lp(ref, ok_ref); ln = lp(ren, ok_ren); gimg = (lr + 2.0) / (ln + 2.0); conf = np.minimum(cv2.GaussianBlur(ok_ref, (0, 0), SIG), cv2.GaussianBlur(ok_ren, (0, 0), SIG)); conf = np.clip((conf - 0.35) / 0.4, 0, 1)
    gt = torch.nn.functional.grid_sample(T(np.dstack([gimg, conf]).astype(np.float32)).permute(2, 0, 1)[None], (pp / 1024 * 2 - 1)[None, None], align_corners=False)[0, :, 0].T
    fc = (Nt @ B[2]); w = vis.float() * fc.clamp(min=0) ** 1.5 * gt[:, 3]
    num += w[:, None] * torch.log(gt[:, :3].clamp(min=0.05)); den += w; dbg.append((v, int((w > 0.05).sum())))
g = torch.exp(num / den.clamp(min=1e-6)[:, None]).clamp(fa('lo', 0.5), fa('hi', 1.5)); cf = (den / 0.5).clamp(0, 1) * Wt.clamp(0, 1)
G = np.ones((H, W, 3), np.float32); M = np.zeros((H, W), np.float32); WM = np.zeros((H, W), np.float32); cn = covt.cpu().numpy(); G[cn] = g.cpu().numpy(); M[cn] = (den / 0.5).clamp(0, 1).cpu().numpy(); WM[cn] = Wt.clamp(0, 1).cpu().numpy(); G = np.flipud(G).copy(); M = np.flipud(M).copy(); WM = np.flipud(WM).copy()
ub = fa('uvblur', 2.0); wb = fa('wide', 30.0); bl = lambda sg: cv2.GaussianBlur(np.log(G) * M[..., None], (0, 0), sg) / np.maximum(cv2.GaussianBlur(M, (0, 0), sg), 1e-3)[..., None]
cvf = np.flipud(cn).astype(np.float32); c_ = np.clip(cv2.GaussianBlur(M, (0, 0), ub) / np.maximum(cv2.GaussianBlur(cvf, (0, 0), ub), 1e-3), 0, 1)[..., None]; Gl = c_ * bl(ub) + (1 - c_) * bl(wb) * fa('unseen', 1.0)   # texels no view sees (lobe underside, back of the ear) take the wide average of the seen gain
Mb = cv2.GaussianBlur(WM, (0, 0), ub) / np.maximum(cv2.GaussianBlur(cvf, (0, 0), ub), 1e-3) * (cv2.GaussianBlur(cvf, (0, 0), 4) > 0.02)
ys, xs = np.nonzero(Mb > 0.01); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; Gs = np.exp(Gl[y0:y1, x0:x1] * Mb[y0:y1, x0:x1, None]); Ms = np.ones_like(Mb[y0:y1, x0:x1])
if os.path.exists(GP) and 'fresh' not in sys.argv:
    o = np.load(GP); assert tuple(o['org']) == (y0, x0) and o['gain'].shape == Gs.shape, 'ear gain layout changed: rerun with fresh'; Gs = (Gs * o['gain']).clip(fa('lo', 0.5) ** 1.5, fa('hi', 1.5) ** 1.5)
np.savez(GP, gain=Gs.astype(np.float32), mask=Ms.astype(np.float32), org=np.array([y0, x0]))
print('EARPAINT22 solve', TAG, dbg, 'box', (y0, x0, y1 - y0, x1 - x0), 'cum gain p5/50/95', np.percentile(Gs[Mb[y0:y1, x0:x1] > 0.3], [5, 50, 95]).round(2), '->', GP, flush=True)
os.makedirs(f'{W15}/tmp/r22_ear', exist_ok=True); cv2.imwrite(f'{W15}/tmp/r22_ear/gain_{TAG}.png', (np.clip(Gs / 2, 0, 1) * 255).astype(np.uint8))
