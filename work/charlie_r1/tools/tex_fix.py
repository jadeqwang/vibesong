"""tex_fix.py TAG x,y,w,h [x,y,w,h ...] : Opus interim (2026-12-05). Inpaint dark specks inside the given 4K-atlas rectangles of build/TAG_tex_final.png
(pixels darker than the rectangle's median by > 8 %, grown 3 px). Used for the eyepaint speck under the right eye (atlas 1734,1321,29x40 ->
a dark triangle below the eye in every view). Backup TAG_tex_final_pre_fix.png."""
import sys, shutil, cv2, numpy as np
W = '/home/jade/Documents/vibesong/work/charlie_r1'; TAG = sys.argv[1]
p = f'{W}/build/{TAG}_tex_final.png'; shutil.copy(p, f'{W}/build/{TAG}_tex_final_pre_fix.png'); a = cv2.imread(p); g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
m = np.zeros(g.shape, np.uint8)
for r in sys.argv[2:]:
    x, y, w, h = [int(v) for v in r.split(',')]; x0, y0, x1, y1 = x - 8, y - 8, x + w + 8, y + h + 8
    md = np.median(g[y0 - 20:y1 + 20, x0 - 20:x1 + 20]); m[y0:y1, x0:x1] = (g[y0:y1, x0:x1] < md * 0.92)
m = cv2.dilate(m, np.ones((7, 7), np.uint8)); a = cv2.inpaint(a, m, 6, cv2.INPAINT_TELEA); cv2.imwrite(p, a); print('tex_fix', TAG, int(m.sum()), 'px')
