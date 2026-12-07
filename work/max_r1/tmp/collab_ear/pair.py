# collab_ear/pair.py OUT.jpg DIR_A DIR_B name1 name2 ... : 2x ear-root crops, A row over B row
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from earlib import crop, H
out, A, B = sys.argv[1:4]; ns = sys.argv[4:]; rows = []
for d in (A, B):
    r = np.hstack([crop(d, n) for n in ns]); lab = np.full((24, r.shape[1], 3), 255, np.uint8)
    for i, n in enumerate(ns): cv2.putText(lab, f'{os.path.basename(d.rstrip("/"))} {n}', (i * 2 * H + 4, 17), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 0, 0), 1, cv2.LINE_AA)
    rows += [lab, r]
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
