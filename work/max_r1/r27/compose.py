# r27/compose.py : r27e (occ+sliver) vs additive composition of r27o, r27v over r27b on every frame of the identical w/b/t lists
import glob, os, numpy as np, cv2
B = 'tmp/r27/o_r27b'; n = ex = near = 0; worst = 0
for f in sorted(glob.glob(f'{B}/*.png')):
    k = os.path.basename(f); b = cv2.imread(f).astype(int); x = cv2.imread(f'tmp/r27/o_r27e/{k}').astype(int)
    s = b + sum(cv2.imread(f'tmp/r27/o_{t}/{k}').astype(int) - b for t in ('r27o', 'r27v')); d = int(np.abs(np.clip(s, 0, 255) - x).max()); n += 1
    ex += d == 0; near += d <= 6; worst = max(worst, d)
print('frames', n, 'exact sum', ex, 'within 6', near, 'worst', worst)
