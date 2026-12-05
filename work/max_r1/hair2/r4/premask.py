# r4/premask.py : dilated drawn hair mattes for gen4 (Blender python has no cv2) -> out/r4_hdil.npz keys VIEW_hairDN (N = 0,3,6,10,15 px)
import sys, cv2; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
MK = np.load(HD + '/out/refmask.npz'); out = {}
for v in VALL:
    for n in (0, 3, 6, 10, 15):
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1)); out[f'{v}_hairD{n}'] = cv2.dilate(MK[f'{v}_hair'].astype(np.uint8), k).astype(bool)
np.savez_compressed(HD + '/out/r4_hdil.npz', **out); print('ok', len(out))
