# floor9.py : r9 drawing-vs-itself floor of the edge probe (Astra's lesson): each drawing against itself shifted 2 px and saved as JPEG 85, through the same skin|hair edge measure as cpu8.py / probe8.py. A probe number below this floor is noise.
import sys, cv2, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *
import cpu8
from refprep import masks
tot = {}
for v in V7:
    a = cv2.imread(f'{R2}/{v}.png'); b = np.roll(np.roll(a, 2, 1), 2, 0); b = cv2.imdecode(cv2.imencode('.jpg', b, [cv2.IMWRITE_JPEG_QUALITY, 85])[1], 1)
    (La, Ra), dark = cpu8.ref(v); Lb, Rb = cpu8.edges_m(masks(b)['face']); c = cam(v); mm = c['S'] / 1024 * 1000; e = []
    for A_, B_, sg in ((La, Lb, -1), (Ra, Rb, 1)):
        rows = {}
        for y in range(150, 620):
            if A_[y] < 0 or B_[y + 2] < 0: continue
            if dark[y, np.clip(A_[y] + sg * np.arange(3, 9), 0, 1023)].mean() < 0.6: continue
            rows.setdefault(round(float(c['t'][1] + (512 - y) * c['S'] / 1024), 2), []).append(sg * (B_[y + 2] - 2 - A_[y]) * mm)   # shift removed: what is left is mask noise; with the shift kept it is 2 px
        e += [abs(np.mean(x)) for x in rows.values() if len(x) > 8]
    tot[v] = (float(np.mean(e)), 2 * mm)
    print('FLOOR9 %-16s mask noise %.2f mm | 2 px shift = %.2f mm' % (v[5:], *tot[v]))
W_ = cpu8.WV; print('FLOOR9 weighted: noise %.2f mm, 2 px shift %.2f mm' % tuple(sum(W_[v] * tot[v][k] for v in tot) / sum(W_.values()) for k in (0, 1)))
