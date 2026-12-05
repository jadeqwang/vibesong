# lum.py TAG : hair brightness (HSV V mean / p90 and mean BGR) inside the common hair mask, reference vs render, per view
import sys, cv2, numpy as np; sys.path.insert(0, '.'); from lib import *
T = sys.argv[1]
for v in V5:
    a = cv2.imread(f'{R2}/{v}.png'); b = cv2.imread(f'out/{T}_r/{v}.png'); m = (a.max(2) < 92) & (b.max(2) < 110); m[700:] = False
    print(v, 'ref V %.1f p90 %.0f bgr %s | ren V %.1f p90 %.0f bgr %s' % (a.max(2)[m].mean(), np.percentile(a.max(2)[m], 90), a[m].mean(0).round(0), b.max(2)[m].mean(), np.percentile(b.max(2)[m], 90), b[m].mean(0).round(0)))
