"""skin_smooth.py TAG [sc=14] [ss=10] [passes=2] [dark=0.12] : Opus interim (2026-12-05). The full-res texture-only fit (c3) left scan-line
speckle / moire in the skin (horizontal streaks on nose, cheeks, neck: judges' "speckle trail" and "neck stipple"). Edge-preserving smoothing
of build/TAG_tex_final.png: bilateral filter at 2K, dark features (brows, lashes, lip line, nostril shadows: darker than the local median by
> dark) kept from the original, the colour swatches in the bottom rows and the eye-socket ring untouched. Backup TAG_tex_final_pre_smooth.png."""
import sys, shutil, cv2, numpy as np
W = '/home/jade/Documents/vibesong/work/charlie_r1'; TAG = sys.argv[1]
o = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a)
sc, ss, passes, dk = float(o.get('sc', 14)), float(o.get('ss', 10)), int(o.get('passes', 2)), float(o.get('dark', 0.12))
p = f'{W}/build/{TAG}_tex_final.png'; shutil.copy(p, f'{W}/build/{TAG}_tex_final_pre_smooth.png')
a0 = cv2.imread(p); H, Wd = a0.shape[:2]
a = cv2.medianBlur(cv2.medianBlur(a0, 5), 5)   # kills the 1-2 texel checker/dither of the full-res fit first
s = cv2.resize(a, (Wd // 2, H // 2), interpolation=cv2.INTER_AREA)
for _ in range(passes): s = cv2.bilateralFilter(s, 0, sc, ss)
s = cv2.resize(s, (Wd, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
med = cv2.resize(cv2.medianBlur(cv2.resize(a, (Wd // 4, H // 4), interpolation=cv2.INTER_AREA), 15), (Wd, H)); gm = cv2.cvtColor(med, cv2.COLOR_BGR2GRAY).astype(np.float32)
feat = ((gm - g) / (gm + 1) > dk).astype(np.uint8)
feat = cv2.morphologyEx(feat, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))   # isolated dark speckle is noise, not a feature
feat = cv2.GaussianBlur(cv2.dilate(feat, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 3)
keep = np.maximum(feat, 0); keep[int(H * 0.85):] = 1.0   # swatches + lower atlas untouched
ymin = float(o.get('ymin', 0)); keep[:int(H * ymin)] = 1.0   # ymin=0.6: only the neck / under-jaw rows of the atlas
keep[int(H * 0.85):] = 1.0; base = np.where((np.arange(H)[:, None, None] >= int(H * 0.85)) | (np.arange(H)[:, None, None] < int(H * ymin)), a0, a).astype(np.float32)
out = base * keep[..., None] + s * (1 - keep[..., None])
cv2.imwrite(p, np.rint(out).clip(0, 255).astype(np.uint8)); print('smoothed', TAG, 'feature share', float((feat > 0.5).mean()))
