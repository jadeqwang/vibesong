# Body comparison sheet: rows = r24x1 | xmc5 | NEW | Charlie (reference); columns = body front / 3-4 / side / back + torso front / side
import sys, cv2, numpy as np
tags = sys.argv[1].split(','); labels = sys.argv[2].split(','); out = sys.argv[3]
cols = [('body', 0), ('body', 45), ('body', 90), ('body', 180), ('torso', 0), ('torso', 90)]
rows = []
for t, lb in zip(tags, labels):
    r = []
    for kind, y in cols:
        im = cv2.imread(f'audit/out/{t}/body/{kind}_y{y:+04d}.png')
        im = cv2.resize(im, (240, 320) if kind == 'body' else (320, 320)); r.append(im)
    row = np.hstack(r); cv2.putText(row, lb, (6, 24), 0, 0.7, (0, 0, 200), 2); rows.append(row)
cv2.imwrite(out, np.vstack(rows)); print('SHEET', out)
