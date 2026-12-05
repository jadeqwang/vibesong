# liptip26.py TAG [gain=0.8 cap=1.5(mm) y0=1.4105 y1=1.4240 hw=0.014 dry show=FILE] : r23 nose3. PREP-stage midline sculpt of the UPPER LIP profile (subnasale to the tubercle): the model's
# upper lip is pointed in profile (straight ramp to a tip); both drawn profiles are rounder / fuller above the tip. Per midline vertex on the model's profile outline: signed gap along the
# image row to the drawn skin outline in head_profile_l and head_profile_r; used only where BOTH drawings agree in sign (the two profiles disagree by 3-4 mm on lip projection), value = the
# smaller of the two; the vertex moves along z only (front outline untouched), capped; spread harmonically over |x| < hw (zero at the border and at the parting line).
# Edits Vb in build/TAG_fit.npz (backup TAG_fit_preliptip26.npz; re-runs start from it). Constants y0 / y1 are Jade's (Vb frame): re-derive per character.
import sys, os, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr, geoclean
t = sys.argv[1]; Q = dict(gain=0.8, cap=1.5, y0=1.4105, y1=1.4240, hw=0.014); Q.update({k: float(v) for k, v in (x.split('=') for x in sys.argv[2:] if '=' in x and not x.startswith('show='))})
SHOW = ([x[5:] for x in sys.argv if x.startswith('show=')] or [None])[0]; fp = f'{W15}/build/{t}_fit.npz'; bk = f'{W15}/build/{t}_fit_preliptip26.npz'
if not os.path.exists(bk): shutil.copy(fp, bk)
st = dict(np.load(bk)); V = st['Vb'].astype(np.float64); S = Scene(f'{W15}/build/r13d_base.npz'); V0, tri_, A, N0, skt_ = geoclean.topo(); btri = S.btri.int(); R = 4096
used = np.zeros(len(V), bool); used[tri_[skt_].ravel()] = True; tong = geoclean.zone_tongue(V0, N0, A); sktab = np.zeros(len(tri_) + 1, bool); sktab[:len(tri_)][skt_] = True
zone = used & ~tong & (np.abs(V[:, 0]) < Q['hw']) & (V[:, 1] > Q['y0'] - 0.0012) & (V[:, 1] < Q['y1'] + 0.003) & (V[:, 2] > 0.095)
mid = zone & (np.abs(V[:, 0]) < 0.003) & (V[:, 1] > Q['y0']) & (V[:, 1] < Q['y1']); gaps = {}; tiles = []
for v in ('head_profile_l', 'head_profile_r'):
    tg = target(v); skin = cv2.morphologyEx((tg['face'] | (tg['masks']['lips'] if 'lips' in tg['masks'] else False)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0; left = 'profile_l' in v
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    P3 = torch.stack([tgt, tgt + 0.01 * B[0]]); _, px3, _ = project(P3, cam, 1024); px3 = px3.cpu().numpy(); mmpx = 10.0 / np.linalg.norm(px3[1] - px3[0])
    clip, pix, _ = project(T(V), cam, R); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], btri, (R, R)); tid = rast[0, ..., 3].long().cpu().numpy() - 1; cov = (tid >= 0) & sktab[np.clip(tid, 0, len(tri_))]
    pix = pix.cpu().numpy() * (1024 / R) if pix.max() > 1100 else pix.cpu().numpy(); g = np.full(len(V), np.nan); im = tg['raw'].copy()
    for k in np.nonzero(mid)[0]:
        y = int(round(pix[k, 1])); r = np.nonzero(skin[y])[0]; m = np.nonzero(cov[y * 4:y * 4 + 4].any(0))[0] / 4.0
        if len(r) == 0 or len(m) == 0: continue
        xr, xm = (r.min(), m.min()) if left else (r.max(), m.max())
        if abs(pix[k, 0] - xm) > 2.5: continue                        # this vertex is not on the model's profile outline (e.g. hidden behind the tubercle)
        g[k] = ((xr - xm) if left else (xm - xr)) * mmpx              # + = model further forward than drawn
        cv2.circle(im, (int(round(xr)), y), 0, (0, 255, 0), -1); cv2.circle(im, (int(round(xm)), y), 0, (0, 0, 255), -1)
    gaps[v] = g; ys = pix[mid, 1]; xs = pix[mid, 0]; x0 = int(xs.mean()) - 40; y0 = int(ys.min()) - 25; tiles.append(cv2.resize(im[y0:y0 + 90, x0:x0 + 80], None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST))
gl, gr = gaps['head_profile_l'], gaps['head_profile_r']; both = np.isfinite(gl) & np.isfinite(gr) & (np.sign(gl) == np.sign(gr)); g = np.where(both, np.sign(gl) * np.minimum(np.abs(gl), np.abs(gr)), 0.0)
for k in np.nonzero(mid)[0][np.argsort(-V[mid, 1])]: print(f'LIPTIP26 v{k} y {V[k, 1] * 1e3:.1f} z {V[k, 2] * 1e3:.1f} gap l {gl[k]:+.2f} r {gr[k]:+.2f} -> use {g[k]:+.2f} mm', flush=True)
fix = mid & both; D = np.zeros((len(V), 3)); D[fix, 2] = np.clip(-g[fix] * Q['gain'], -Q['cap'], Q['cap']) * 1e-3
D = geoclean.harmonic(D, zone & ~fix, A, power=2); D[:, :2] = 0; D[~zone] = 0; Vn = V + D
print(f'LIPTIP26 {t} midline verts used {int(fix.sum())} of {int(mid.sum())}, moved {int((np.abs(D[:, 2]) > 2e-6).sum())}, dz mm mean on midline {1e3 * D[fix, 2].mean() if fix.any() else 0:+.2f} max |dz| {1e3 * np.abs(D[:, 2]).max():.2f}', flush=True)
if SHOW: cv2.imwrite(SHOW, np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 92])
if 'dry' not in sys.argv: st['Vb'] = Vn.astype(st['Vb'].dtype); np.savez(fp, **st)
