# tragus23.py TAG [k=v] : r22 skin. Texture step (after earpaint22, BEFORE neckalpha21; keeps an existing alpha). The 'yellow seam at the tragus' is not a uv seam: the
# region probe (metric/out/TAG/region/ear_*_puv.npy) shows a strip of ear-island texels along the ear root / tragus whose CHROMA is off (green up, blue down = yellow;
# fitted from hair-shadowed drawing pixels, then lifted by the ear tone gain). Fix: per ear texel, G/R above and B/R below the wide local mean of the ear (sigma `wide`
# texels, coverage-normalised) by more than `tg` / `tb` is pulled back to the mean + tolerance; luminance (R) untouched. Only the yellow side is clipped: the warm bowl stays.
# k=v: wide=40 tg=0.008 tb=0.012 soft=0.01 rings=1 dbg=0
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import geoclean
import nvdiffrast.torch as dr
TAG = sys.argv[1]; A_ = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(A_.get(k, d)); pt = f'{W15}/build/{TAG}_tex_final.png'
S = Scene(f'{W15}/build/r13d_base.npz'); tri = S.btri.long(); nT = len(tri); skin_t = S.tri_inner < 0.5
_V0, _tri, _A, _N, _sk = geoclean.topo(); ear_all = S.D['Body']['w_ears'] > 0.5; used = np.abs(_N).sum(1) > 0; zone = geoclean.grow(ear_all, _A, int(fa('rings', 1))) & used
tex = cv2.imread(pt, cv2.IMREAD_UNCHANGED); H, W = tex.shape[:2]
sel = torch.nonzero(skin_t & T(zone[_tri].all(1), torch.bool))[:, 0]; cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov = np.flipud((r2[0, ..., 3] > 0).cpu().numpy()).copy(); cf = cov.astype(np.float32)
x = tex[..., :3].astype(np.float32); B, G, R = x[..., 0], x[..., 1], x[..., 2]; Rm = np.maximum(R, 8.0); rg = G / Rm; rb = B / Rm; sg = fa('wide', 40.0)
ok = cf * (R > 60); den = np.maximum(cv2.GaussianBlur(ok, (0, 0), sg), 1e-3); mg = cv2.GaussianBlur(rg * ok, (0, 0), sg) / den; mb = cv2.GaussianBlur(rb * ok, (0, 0), sg) / den
if fa('abs', 1) > 0:   # absolute rule (default): only BRIGHT texels (R > rmin) count, against fixed skin ratios g0 / b0 (the wide-mean rule flagged half the island: the bowl is redder than the rim)
    mg = np.full_like(rg, fa('g0', 0.700)); mb = np.full_like(rb, fa('b0', 0.555)); cov = cov & (R > fa('rmin', 185))
so = max(fa('soft', 0.01), 1e-4); eg = rg - mg - fa('tg', 0.008); eb = mb - rb - fa('tb', 9.0)
kg = np.clip(eg / so, 0, 1) * cov; kb = np.clip(eb / so, 0, 1) * cov   # how far past the tolerance
G2 = G - kg * np.maximum(eg, 0) * Rm; B2 = B + kb * np.maximum(eb, 0) * Rm
out = tex.copy(); out[..., 1] = np.where(cov, G2, G).clip(0, 255).round().astype(np.uint8); out[..., 0] = np.where(cov, B2, B).clip(0, 255).round().astype(np.uint8); cv2.imwrite(pt, out)
print('TRAGUS23', TAG, 'ear texels', int(cov.sum()), 'green pulled', int((kg > 0.5).sum()), 'blue lifted', int((kb > 0.5).sum()), 'max dG %.0f dB %.0f' % (float((G - G2)[cov].max()), float((B2 - B)[cov].max())), flush=True)
if fa('dbg', 0) > 0: ys, xs = np.nonzero(cov); cv2.imwrite(f'{W15}/tmp/r23_skin/tragus_{TAG}.jpg', np.hstack([tex[ys.min():ys.max(), xs.min():xs.max(), :3], out[ys.min():ys.max(), xs.min():xs.max(), :3], cv2.cvtColor((255 * np.maximum(kg, kb)[ys.min():ys.max(), xs.min():xs.max()]).astype(np.uint8), cv2.COLOR_GRAY2BGR)]))
