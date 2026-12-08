# CPU shaded preview of body + fitted garments (Blender-frame npz with V,F) next to the drawing: prev.py OUT.jpg BODY.npz [G.npz:b,g,r ...]
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cam
from jbglb import gl
OUT = sys.argv[1]; B = np.load(sys.argv[2]); parts = [(gl(B['V']), B['F'], (150, 175, 215))]
for a in sys.argv[3:]:
    p, c = a.split(':'); G = np.load(p); parts.append((gl(G['V']), G['F'], tuple(int(x) for x in c.split(','))))
D = cam.drawing(); out = []
for v in ('front', 'q34', 'profile', 'back'):
    x0, x1 = cam.PANEL[v]; im = cam.shade(parts, v)
    out += [D[:, x0:x1], im[:, x0:x1]]
cv2.imwrite(OUT, np.hstack(out)[200:], [cv2.IMWRITE_JPEG_QUALITY, 85]); print('PREV', OUT)
