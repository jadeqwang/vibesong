"""clean_eye.py TAG [r=58] : Opus interim (2026-12-05). Replace the photo-fitted eyeball texture build/TAG_etex.png with a clean one.
The fit painted a second iris arc (from the 3/4 drawings), lid/skin colour and lash bits into the eyeball: a double iris and skin patches
whenever the gaze differs from the fit. Builds ONE clean eye from the left atlas half (model's left eye; its fitted iris is the cleaner one):
the fitted iris disc round its own centre (radius r px of the 1024x512 atlas, feathered) on even warm-ivory sclera taken from fitted sclera
pixels just outside the iris; the same clean eye goes into the right half at the same pole-relative position (the eye UVs are not mirrored:
both catchlights sit up-left). Fitted colour outside the eye zone is kept (it hides eyeball poke-through at the lid corners).
Backup TAG_etex_prefit.png. Writes TAG_etex.png and TAG_etex_final.png."""
import sys, shutil, cv2, numpy as np
W = '/home/jade/Documents/vibesong/work/charlie_r1'; TAG = sys.argv[1]
opt = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); R = float(opt.get('r', '58'))
p = f'{W}/build/{TAG}_etex.png'; shutil.copy(p, f'{W}/build/{TAG}_etex_prefit.png')
a = cv2.imread(p).astype(np.float32); H, Wd = a.shape[:2]; hw = Wd // 2; yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
hsv = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2HSV)
dark = (a.sum(2) < 200) & (xx < hw); ys, xs = np.nonzero(dark); cx, cy = float(np.median(xs)), float(np.median(ys))
for _ in range(4):
    m = dark & (((xx - cx) ** 2 + (yy - cy) ** 2) < (0.8 * R) ** 2); ys2, xs2 = np.nonzero(m); cx, cy = xs2.mean(), ys2.mean()
d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
scl = (hsv[..., 2] > 190) & (hsv[..., 1] < 60) & (d > R + 4) & (d < R + 40) & (xx < hw)
sc = np.percentile(a[scl], 75, axis=0) if scl.sum() > 50 else np.array([200, 214, 226], np.float32)
sclera = sc[None, None] * (1 - 0.10 * np.clip((d - R) / (1.5 * R), 0, 1))[..., None]
ia = np.clip((R + 1 - d) / 3, 0, 1)[..., None]
clean = a * ia + sclera * (1 - ia)
zone = ((np.abs(xx - cx) < 2.5 * R) & (np.abs(yy - cy) < 1.8 * R)).astype(np.float32)
zone = cv2.GaussianBlur(zone, (0, 0), 6) * (xx < hw)
clean_r = np.roll(clean, hw, axis=1); zone_r = np.roll(zone, hw, axis=1)
out = a * (1 - zone[..., None]) + clean * zone[..., None]
out = out * (1 - zone_r[..., None]) + clean_r * zone_r[..., None]
SK = opt.get('skin')   # skin=B,G,R : eyeball texels beyond ~75 deg from the iris (ellipse srx*R x sry*R, default 2.3 x 1.6) become this unlit skin colour, hiding poke-through at the outer lid corner in 3/4
if SK:
    skc = np.array([float(v) for v in SK.split(',')], np.float32); srx, sry = float(opt.get('srx', 2.3)), float(opt.get('sry', 1.6))
    for ox in (0, hw):
        e_ = np.sqrt(((xx - cx - ox) / (srx * R)) ** 2 + ((yy - cy) / (sry * R)) ** 2); w_ = (np.clip((e_ - 1) / 0.15, 0, 1) * ((xx >= ox) & (xx < ox + hw)))[..., None]
        out = out * (1 - w_) + skc[None, None] * w_
print('clean eye: iris centre', round(cx, 1), round(cy, 1), 'radius', R, 'sclera bgr', sc.round(1), 'sclera px', int(scl.sum()))
o8 = np.rint(out).clip(0, 255).astype(np.uint8); cv2.imwrite(p, o8); cv2.imwrite(f'{W}/build/{TAG}_etex_final.png', o8)
