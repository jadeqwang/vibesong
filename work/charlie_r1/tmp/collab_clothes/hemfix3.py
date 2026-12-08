"""Tee texture: flatten the INPAINTED texels (projtex had no drawing there: island & ~have) to the tee median luminance, keeping
fine grain (lum / blur(lum, 2 px)); the painted texels keep their drawing detail; 4 px feather. Removes Telea streaks/zigzag teeth
at hems/underarms (xcc_mb*).  usage: hemfix3.py IN.png HAVE.npy OUT.png"""
import sys, numpy as np, cv2
im = cv2.imread(sys.argv[1]).astype(np.float32); have = np.load(sys.argv[2]) > 0
lum = im.mean(2); isl = lum > 4; med = np.median(lum[isl & have])
fill = (isl & ~have).astype(np.float32)
w = np.clip(cv2.GaussianBlur(cv2.dilate(fill, np.ones((5, 5), np.uint8)), (0, 0), 2), 0, 1)
hp = np.clip(lum/np.maximum(cv2.GaussianBlur(lum, (0, 0), 2), 1e-3), 0.9, 1.1)
r = np.where(isl, (1-w)+w*(med*hp)/np.maximum(lum, 1e-3), 1.0)
cv2.imwrite(sys.argv[3], np.clip(im*r[..., None], 0, 255).astype(np.uint8)); print('HEMFIX3 filled texels', int(fill.sum()), 'median', round(float(med), 1))
