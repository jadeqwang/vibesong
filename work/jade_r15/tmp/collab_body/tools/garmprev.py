# CPU preview of library garments (rig npz c{i}_*) placed like the body: garmprev.py RIG.npz RIGBODY.json OUT.jpg i,j,...  (colours per garment)
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cam
from jbglb import gl
R = np.load(sys.argv[1]); rb = json.load(open(sys.argv[2])); s = rb['scale']; sh = np.array(rb['shift'])
sel = [int(x) for x in sys.argv[4].split(',')]
D = cam.drawing(); cols = [(255, 80, 80), (80, 255, 80), (80, 80, 255), (255, 255, 0), (255, 0, 255), (0, 255, 255)]
out = []
for v in ('front', 'q34', 'profile', 'back'):
    o = D.copy(); x0, x1 = cam.PANEL[v]
    for k, i in enumerate(sel):
        P = gl(R[f'c{i}_V'] * s + sh); m = cam.raster(P, R[f'c{i}_F'], v)
        o[m] = (0.5 * o[m] + 0.5 * np.array(cols[k % 6])).astype(np.uint8)
    out.append(o[:, x0:x1])
cv2.imwrite(sys.argv[3], np.hstack(out)); print([str(R[f'c{i}_name']).split('/')[-1] for i in sel])
