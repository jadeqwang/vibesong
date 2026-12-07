# Position-balanced judge packs (bare neck close-ups, 4 views): pack_AB = [A | B] per view, pack_BA = [B | A]; labels LEFT / RIGHT only. usage: judge_pack.py A:dir B:dir OUTDIR
import sys, json, os, cv2, numpy as np
(A, da), (B, db) = [a.split(':') for a in sys.argv[1:3]]; OD = sys.argv[3]; os.makedirs(OD, exist_ok=True)
names = ['neck_front', 'neck_q34_l', 'neck_profile_l', 'neck_back']
def cell(d, n): im = cv2.imread(os.path.join(d, n + '.png')); return cv2.resize(im[90:570, 104:664], None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
for k, (dl, dr) in dict(AB=(da, db), BA=(db, da)).items():
    for half, ns in (('1', names[:2]), ('2', names[2:])):
        rows = []
        for n in ns:
            l, r = cell(dl, n), cell(dr, n); cv2.putText(l, 'LEFT  ' + n[5:], (10, 30), 0, 0.9, (0, 0, 160), 2); cv2.putText(r, 'RIGHT  ' + n[5:], (10, 30), 0, 0.9, (0, 0, 160), 2)
            rows.append(np.hstack([l, np.full((l.shape[0], 10, 3), 255, np.uint8), r]))
        cv2.imwrite('%s/pack_%s_%s.jpg' % (OD, k, half), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 93])
json.dump({'AB': {'LEFT': A, 'RIGHT': B}, 'BA': {'LEFT': B, 'RIGHT': A}}, open(OD + '/key.json', 'w'), indent=1); print('PACK', OD)
