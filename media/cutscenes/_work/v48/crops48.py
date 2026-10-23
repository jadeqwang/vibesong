import sys, cv2, numpy as np
# crops48.py OUT.jpg T x0,y0,x1,y1 take... : one crop (fractions) per take at clip time T, scaled to 420 px tall, side by side
out, T, box, takes = sys.argv[1], float(sys.argv[2]), [float(v) for v in sys.argv[3].split(",")], sys.argv[4:]
cells = []
for t in takes:
    cap = cv2.VideoCapture(t); cap.set(cv2.CAP_PROP_POS_FRAMES, int(T * cap.get(cv2.CAP_PROP_FPS))); ok, f = cap.read(); h, w = f.shape[:2]
    c = f[int(box[1] * h):int(box[3] * h), int(box[0] * w):int(box[2] * w)]; c = cv2.resize(c, (round(c.shape[1] * 420 / c.shape[0]), 420), interpolation=cv2.INTER_CUBIC)
    cells.append(c)
cv2.imwrite(out, np.hstack(cells), [cv2.IMWRITE_JPEG_QUALITY, 85])
