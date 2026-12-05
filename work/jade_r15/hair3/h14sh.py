# h13sh.py OUT.jpg REGLIST NAME [NAME ...] : sheet rows = REG__VIEW (REGLIST = comma list of prefixes, e.g. crown,sideR or head_ for full views), columns = drawing | NAME ... (SC scale, default .4)
import sys, os, glob, cv2, numpy as np
H = '/home/jade/Documents/vibesong/work/jade_r15/hair3/out'; out, regs, names = sys.argv[1], sys.argv[2].split(','), sys.argv[3:]; sc = float(os.environ.get('SC', .4)); rows = []
for r in regs:
    for f in sorted(glob.glob(f'{H}/h13ref/{r}*.png')):
        b = os.path.basename(f); ims = [cv2.imread(f)] + [cv2.imread(f'{H}/h14x_{n}/{b}') for n in names]
        if any(i is None for i in ims): continue
        rows.append(np.hstack(ims))
cv2.imwrite(out, cv2.resize(np.vstack(rows), None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(out, len(rows))
