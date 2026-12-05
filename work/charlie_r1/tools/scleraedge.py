# Opus cover 3 2026-12-05: the eyeball texture's sclera ellipse fades to the skin band through a pale orange rim; where the eyeball
# shows beyond the outer lid corner (q34_r far eye) that rim reads as a pale streak (blind-judge 'pale patch at the eye corner').
# Pixels whose colour lies on the band->sclera segment below t < tcut are set to the band colour (sharper, slightly smaller sclera).
# python tools/scleraedge.py IN OUT [tcut=.55] [band=91,132,204] [sclera=171,186,208]
import sys, cv2, numpy as np
src, dst = sys.argv[1:3]; o = dict(a.split('=') for a in sys.argv[3:]); tc = float(o.get('tcut', .55))
cb = np.array(list(map(float, o.get('band', '91,132,204').split(',')))); cs = np.array(list(map(float, o.get('sclera', '171,186,208').split(','))))
a = cv2.imread(src).astype(np.float32); d = cs - cb
t = ((a - cb) @ d) / (d @ d); off = np.linalg.norm(a - (cb + t[..., None] * d), axis=2)
m = (t > 0.02) & (t < tc) & (off < 25)
a[m] = cb; cv2.imwrite(dst, a.astype(np.uint8)); print('scleraedge px', int(m.sum()))
