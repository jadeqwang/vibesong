"""browcrop.py TAG [out] : Opus interim 2. Side-by-side crops (drawing | render) around the brows + eyes for front / q34_l / q34_r / profiles -> log/TAG_browcrop.jpg"""
import sys, cv2, numpy as np
R2 = '/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1'; W = '/home/jade/Documents/vibesong/work/charlie_r1'
tag = sys.argv[1]; rows = []
for v in ['head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r']:
    lm = np.load(f'{W}/metric/ref/{v}_mp.npy'); ids = [70, 63, 105, 66, 107, 300, 293, 334, 296, 336, 33, 263, 133, 362]
    p = lm[ids, :2]; x0, y0 = p.min(0) - [40, 70]; x1, y1 = p.max(0) + [40, 50]; x0, y0, x1, y1 = [int(max(0, a)) for a in (x0, y0, x1, y1)]
    a = cv2.imread(f'{R2}/{v}.png'); b = cv2.imread(f'{W}/metric/out/{tag}/{v}.png'); b = cv2.resize(b, a.shape[1::-1])
    c = np.hstack([a[y0:y1, x0:x1], b[y0:y1, x0:x1]]); s = 700 / c.shape[1]; rows.append(cv2.resize(c, None, fx=s, fy=s))
cv2.imwrite(sys.argv[2] if len(sys.argv) > 2 else f'{W}/log/{tag}_browcrop.jpg', np.vstack(rows))
