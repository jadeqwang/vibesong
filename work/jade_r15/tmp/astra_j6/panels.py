from pathlib import Path
import sys
import cv2
import numpy as np
HERE = Path(__file__).resolve().parent
OPUS = HERE.parent / 'opus_j5'
sys.path[:0] = [str(OPUS), str(OPUS / 'tools')]
import comparison as C

def grid(names, boxes, scale, outfile):
    rows = []
    for v, (x, y, w, h) in boxes.items():
        row = []
        for name in names:
            im = C.drawing(v)[0] if name == 'drawing' else C.render(str(name), v)
            row.append(cv2.resize(im[y:y+h, x:x+w], (w*scale, h*scale), interpolation=cv2.INTER_NEAREST))
        rows.append(np.hstack(row))
    cv2.imwrite(str(outfile), np.vstack(rows))
