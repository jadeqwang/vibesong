# nfill25.py TAG [k=v ..] : r23 nfill (exposed-skin fork). Texture step, run after neckalb24 and BEFORE neckalpha21 (alpha kept if present): edits build/TAG_tex_final.png in place
# (backup build/TAG_tex_final_prenfill25.png; a present backup is taken as the start, so the step can be repeated).
# Skin that the r8 hair (i20) newly exposes on the SIDE of the head (cheek / jaw side in front of the ear below the ear top, neck side, behind and under the ear) carried hair-shadow
# residue, baked strands and patch borders between the profile paint and the neck field (pale vertical streaks, dark blotches). "hair should be hair and skin should be skin".
# Zone (texel space, from the fit geometry): texels that do NOT face the front camera (1 - sstep(f0, f1, n.front)), not back-facing (scalp under the hair stays), below the ear top;
# ears, nose-base island and lip swatch are not in the spherical island and are never touched. In the zone the albedo becomes a robust smooth field of the zone's own clean skin:
# outliers (dark + desaturated = hair residue; pale streaks) are rejected, and the smoothing is done per facing class (soft bins of the normal's y: side / transition / down-facing),
# so the under-jaw shadow keeps its geometric edge while streaks and blotches inside each class go.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
import nfill25_common as common; TAG = sys.argv[1]; Q = dict(a.split('=') for a in sys.argv[2:] if '=' in a); f = lambda k, d: float(Q.get(k, d))
import numpy as _np, cv2 as _cv
_pt = f'/home/jade/Documents/vibesong/work/jade_r15/build/{TAG}_tex_final.png'; _bk = _pt.replace('.png', '_prenfill25.png')
if os.path.exists(_bk): _cv.imwrite(_pt, _cv.imread(_bk, _cv.IMREAD_UNCHANGED))
else: _cv.imwrite(_bk, _cv.imread(_pt, _cv.IMREAD_UNCHANGED))
common.setup(TAG, globals())
raw = cv2.imread(pt, cv2.IMREAD_UNCHANGED); tex = raw[..., :3].astype(np.float32) / 255.0
# ---- zone
cam, B, tgt = cam_of('head_front'); Bn = B.cpu().numpy(); nzf = Ni @ Bn[2]                       # facing the front camera
e = S.cls['ear']; ev = np.unique(tri.cpu().numpy()[e].ravel()); ear_top = float(Vn[ev][:, 1].max()); ear_bot = float(Vn[ev][:, 1].min()); ear_z = float(Vn[ev][:, 2].mean())
Y = Pi[..., 1]; Zc = Pi[..., 2]; nzb = Ni[..., 2]; ny = Ni[..., 1]
wz = (1 - sstep(f('f0', 0.22), f('f1', 0.48), nzf)) * (1 - sstep(ear_top - 0.012, ear_top + 0.002, Y))
back_lim = np.where(Y < ear_bot, f('backn', -0.75), f('backh', -0.25)); wz = wz * sstep(back_lim - 0.15, back_lim + 0.1, nzb) * cf
wz = cv2.GaussianBlur(wz.astype(np.float32), (0, 0), 3) * cf
# ---- clean-skin sources: covered texels in / around the zone, minus hair residue and streak outliers (two passes)
L = lab(tex); src = cf * (cv2.GaussianBlur(wz, (0, 0), 40) > 0.02)
dark = (L[..., 0] < f('lmin', 42)) | (np.hypot(L[..., 1], L[..., 2]) < f('cmin', 14)); clean = src * (~dark)
cls = [sstep(-0.35, -0.05, ny), None, 1 - sstep(-0.75, -0.45, ny)]; cls[1] = np.clip(1 - cls[0] - cls[2], 0, 1)   # side/up, transition, down-facing
def field(w, sg):
    out = np.zeros_like(tex); den = np.zeros(tex.shape[:2], np.float32)
    for c in cls:
        fc, dc = nblur(tex, (w * c).astype(np.float32), sg); ok = (dc > 0.02).astype(np.float32) * c; out += fc * ok[..., None]; den += ok
    glob = fillfrom(tex, w.astype(np.float32), (sg, sg * 2, sg * 4)); return np.where(den[..., None] > 0.05, out / np.maximum(den[..., None], 1e-6), glob)
SG = f('sg', 42); F0 = field(clean, SG); LF = lab(F0); d0 = L - LF; C = np.hypot(L[..., 1], L[..., 2]); CF = np.hypot(LF[..., 1], LF[..., 2])
# selective (default): only outliers are replaced, the drawn shading of the side of the face stays (v1 replaced the whole zone: profiles lpips .073/.095 -> .084/.108).
#   hair residue = darker AND less saturated than the clean field (a drawn shadow is darker but as saturated); pale streaks = lighter than the field, flagged only in the
#   neck / behind-the-jaw sub-zone (below the lobe, not further forward than fwd m in front of the ear) so that drawn highlights on the cheek are not touched
sub = (1 - sstep(ear_bot - 0.004, ear_bot + 0.008, Y)) * (1 - sstep(ear_z + f('fwd', 0.03), ear_z + f('fwd', 0.03) + 0.015, Zc))
hairy = (d0[..., 0] < -f('dlo', 3.0)) & ((C - CF) < -f('dc', 2.5)); pale = (d0[..., 0] > f('dhi', 2.5)) & (sub > 0.5); bad = hairy | pale | (dark & (src > 0))
bad = cv2.dilate(bad.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(f('grow', 9)),) * 2)) > 0
F1 = field(clean * (~bad), f('sg2', 26)); m = cv2.GaussianBlur(bad.astype(np.float32), (0, 0), f('feather', 3.0)); m = np.clip(m * 1.6, 0, 1)
if f('all', 0) > 0: m = np.maximum(m, f('all', 0) * sub)          # optional: extra even-out of the whole neck sub-zone
amt = f('amt', 1.0); wz_ = wz * m; out = tex * (1 - wz_[..., None] * amt) + F1 * (wz_[..., None] * amt)
# ---- optional frozen low-frequency tone gain for the neck / behind-the-jaw sub-zone (the drawn profiles shade it darker and browner than the model's albedo x light):
#   solve=TAGR gainout=FILE : gain = blurred drawing / blurred Godot render of TAGR (metric/out/TAGR/head_profile_*.png; linear rgb; skin in both), sampled at the texels the
#   profile cameras face, low-passed in texel space, limited to the sub-zone; saved to FILE. gain=FILE : apply a saved gain (in a build: FROZEN file, never re-solved).
def solve_gain(tagr):
    acc = np.zeros((H, W, 3), np.float32); wacc = np.zeros((H, W), np.float32); P = T(Pi[cov]); SGI = f('gsg', 22)
    for v in ('head_profile_l', 'head_profile_r'):
        cam_, B_, _ = cam_of(v); _, pix, _ = project(P, cam_, 1024); pix = pix.cpu().numpy(); nzv = Ni[cov] @ B_.cpu().numpy()[2]
        d_ = cv2.resize(cv2.imread(f'{R2}/{v}.png'), (1024, 1024), interpolation=cv2.INTER_AREA); r_ = cv2.resize(cv2.imread(f'{W15}/metric/out/{tagr}/{v}.png'), (1024, 1024))
        M = cv2.erode((cmasks(d_)['skin'] & cmasks(r_)['skin']).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32)
        num = cv2.GaussianBlur(lin(d_ / 255.0).astype(np.float32) * M[..., None], (0, 0), SGI); den = cv2.GaussianBlur(lin(r_ / 255.0).astype(np.float32) * M[..., None], (0, 0), SGI); bm = cv2.GaussianBlur(M, (0, 0), SGI)
        x = np.clip(pix[:, 0].round().astype(int), 0, 1023); y = np.clip(pix[:, 1].round().astype(int), 0, 1023); ins = (pix[:, 0] > 2) & (pix[:, 0] < 1021) & (pix[:, 1] > 2) & (pix[:, 1] < 1021)
        g = num[y, x] / np.maximum(den[y, x], 1e-4); wv = sstep(0.3, 0.6, nzv) * (bm[y, x] > 0.3) * ins
        gm = np.zeros((H, W, 3), np.float32); wm = np.zeros((H, W), np.float32); gm[cov] = g * wv[:, None]; wm[cov] = wv; acc += gm; wacc += wm
        print(f'NFILL25 gain {v}: texels {int((wv > 0.5).sum())} median gain bgr {np.median(g[wv > 0.5], 0).round(3)}')
    wg = (wz * sub * np.clip(wacc, 0, 1)).astype(np.float32); G = acc / np.maximum(wacc[..., None], 1e-6)
    Gs, dn = nblur(G, wg, f('gsgt', 24)); wsoft = cv2.GaussianBlur(wg, (0, 0), 10); Gf = 1 + (np.clip(Gs, f('gmin', 0.6), f('gmax', 1.2)) - 1) * (wsoft * (dn > 0.02))[..., None]
    return Gf.astype(np.float32)
Gf = None
if Q.get('solve'): Gf = solve_gain(Q['solve']); np.savez_compressed(Q['gainout'], gain=Gf.astype(np.float16)); print('NFILL25 gain saved', Q['gainout'], 'range', float(Gf.min()), float(Gf.max()))
elif Q.get('gain'): Gf = np.load(Q['gain'])['gain'].astype(np.float32)
if Gf is not None: out = srgb(lin(out) * (1 + (Gf - 1) * f('gamt', 1.0)))
raw2 = raw.copy(); raw2[..., :3] = (out * 255).clip(0, 255).round().astype(np.uint8); cv2.imwrite(pt, raw2)
ch = (np.abs(raw2[..., :3].astype(int) - raw[..., :3].astype(int)).max(2) > 2)
print(f'NFILL25 {TAG} zone texels {int((wz > 0.5).sum())} sources {int(clean.sum())} outliers in zone {int((bad & (wz > 0.5)).sum())} changed {int(ch.sum())} ear_top {ear_top:.3f} ear_bot {ear_bot:.3f} channels {raw.shape[2]}')
if Q.get('dbg'):
    o = f'{W15}/tmp/r25_nfill'; cv2.imwrite(f'{o}/zone_{TAG}.jpg', cv2.resize((np.dstack([wz, bad * wz, cf * 0.3]) * 255).astype(np.uint8), None, fx=0.5, fy=0.5)); cv2.imwrite(f'{o}/texdiff_{TAG}.jpg', cv2.resize(np.hstack([raw[..., :3], raw2[..., :3]]), None, fx=0.5, fy=0.5))
