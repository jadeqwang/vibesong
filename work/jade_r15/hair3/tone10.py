# tone10.py DIR [DIR..] : r10 hair tone stats per view inside the common hair mask (drawing vs render): V percentiles p5/p25/p50/p75/p95, low-frequency contrast (std of V blurred 12 px) and fine contrast (std of V - blur 3 px)
import sys, cv2, numpy as np
R2 = '/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'
def st(im, m):
    v = im.max(2).astype(np.float32); lo = cv2.GaussianBlur(v, (0, 0), 12); hi = v - cv2.GaussianBlur(v, (0, 0), 3)
    return ' '.join('%3.0f' % x for x in np.percentile(v[m], [5, 25, 50, 75, 95])) + ' | lo %.1f fine %.1f' % (lo[m].std(), hi[m].std())
for D in sys.argv[1:]:
    for v in ['head_front', 'head_q34_l', 'head_profile_l']:
        a = cv2.imread(f'{R2}/{v}.png'); b = cv2.imread(f'{D}/{v}.png')
        if b is None: continue
        m = (a.max(2) < 100) & (b.max(2) < 120); m[700:] = False; m = cv2.erode(m.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        print('%-14s %-10s ref %s || ren %s' % (D[-14:], v[5:], st(a, m), st(b, m)))
