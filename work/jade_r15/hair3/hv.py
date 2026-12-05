# hv.py OUT.jpg DIR[,DIR..] view[:x0:y0:w] ... : r11 quick sheet = rows of views, columns of render dirs (each DIR has <view>.png or head_<view>.png), optional crop; first column = drawing if DIR 'ref'
import sys, cv2, numpy as np
R2 = '/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'; out = sys.argv[1]; dirs = sys.argv[2].split(','); rows = []
for a in sys.argv[3:]:
    p = a.split(':'); v = p[0]; tiles = []
    for d in dirs:
        im = cv2.imread(f'{R2}/head_{v}.png' if d == 'ref' else f'{d}/head_{v}.png')
        if im is None: im = np.zeros((1024, 1024, 3), np.uint8)
        if len(p) > 1: x0, y0, w = int(p[1]), int(p[2]), int(p[3]); im = im[y0:y0 + w, x0:x0 + w]
        tiles.append(cv2.resize(im, (480, 480), interpolation=cv2.INTER_AREA if im.shape[0] > 480 else cv2.INTER_CUBIC))
    rows.append(np.hstack(tiles))
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
