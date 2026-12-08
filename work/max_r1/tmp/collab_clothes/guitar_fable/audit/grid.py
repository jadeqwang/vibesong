# contact sheet of a render dir. usage: grid.py DIR OUT.jpg [cols=6] [h=420]
import sys, glob, cv2, numpy as np
fs = sorted(glob.glob(sys.argv[1] + '/*.png')); c = int(sys.argv[3]) if len(sys.argv) > 3 else 6; h = int(sys.argv[4]) if len(sys.argv) > 4 else 420
ims = [cv2.resize(cv2.imread(f), (h, h), interpolation=cv2.INTER_AREA) for f in fs]
while len(ims) % c: ims.append(np.full_like(ims[0], 255))
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(ims[i:i + c]) for i in range(0, len(ims), c)])); print('GRID', len(fs))
