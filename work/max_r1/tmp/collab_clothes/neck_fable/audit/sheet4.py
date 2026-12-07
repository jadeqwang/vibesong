# contact sheet of neck shots for one or more tags. usage: sheet4.py OUT.jpg TAG[:dir] ...  (dir default neck_fable/audit/out/TAG/neck4)
import sys, os, cv2, numpy as np
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/'; names = ['neck_front', 'neck_q34_l', 'neck_profile_l', 'neck_back']
rows = []
for t in sys.argv[2:]:
    tag, _, d = t.partition(':'); d = d or D + 'neck_fable/audit/out/%s/neck4' % tag; r = []
    for n in names:
        p = os.path.join(d, n + '.png'); im = cv2.imread(p) if os.path.exists(p) else np.full((768, 768, 3), 80, np.uint8)
        cv2.putText(im, '%s %s' % (tag, n), (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2); r.append(im)
    rows.append(np.hstack(r))
cv2.imwrite(sys.argv[1], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])
