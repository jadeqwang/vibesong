# contact sheet of a render folder. usage: sheet.py DIR OUT.jpg [cols] [names,comma]
import sys, cv2, numpy as np, glob, os
fs = sorted(glob.glob(sys.argv[1] + '/*.png')); cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
if len(sys.argv) > 4: fs = [f'{sys.argv[1]}/{n}.png' for n in sys.argv[4].split(',')]
ims = []
for f in fs:
    im = cv2.imread(f); cv2.putText(im, os.path.basename(f)[:-4], (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 160), 2); ims.append(im)
h = max(i.shape[0] for i in ims); w = max(i.shape[1] for i in ims)
ims = [cv2.copyMakeBorder(i, 0, h - i.shape[0], 0, w - i.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for i in ims]
while len(ims) % cols: ims.append(np.full_like(ims[0], 255))
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]))
