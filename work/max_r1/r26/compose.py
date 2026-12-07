# r26/compose.py : r26x1 (far+arc+skin) vs additive composition of r26f, r26a, r26k over r26b on every frame of the identical w/b/t lists
import glob, os, numpy as np, cv2
B = 'tmp/r26/o_r26b'; n = ex = near = 0; worst = 0
for f in sorted(glob.glob(f'{B}/*.png')):
    k = os.path.basename(f); b = cv2.imread(f).astype(int); x = cv2.imread(f'tmp/r26/o_r26x1/{k}').astype(int)
    s = b + sum(cv2.imread(f'tmp/r26/o_{t}/{k}').astype(int) - b for t in ('r26f', 'r26a', 'r26k')); d = int(np.abs(np.clip(s, 0, 255) - x).max()); n += 1
    ex += d == 0; near += d <= 6; worst = max(worst, d)
print('frames', n, 'exact sum', ex, 'within 6', near, 'worst', worst)
