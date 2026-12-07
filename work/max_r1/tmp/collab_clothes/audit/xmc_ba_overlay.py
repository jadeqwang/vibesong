# Before/after body outline on the turnaround at the solved cameras (4 views) + 3D stack table. usage: xmc_ba_overlay.py BEFORE_masks.npz AFTER_masks.npz OUT.jpg "before label" "after label" [table lines...]
import sys, numpy as np, cv2
B, A, OUT, lb, la = sys.argv[1:6]; extra = sys.argv[6:]
im = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/max_turn_r1/body_turn.png')
mb, ma = np.load(B), np.load(A)
WIN = dict(front=(40, 440), q34=(425, 770), side=(770, 1060), back=(1060, 1480))
tiles = []
for v, (x0, x1) in WIN.items():
    ov = (im.astype(float) * 0.55 + 255 * 0.45).astype(np.uint8)
    for M, col, th in ((mb[v], (40, 40, 230), 2), (ma[v], (230, 90, 0), 2)):
        body = ((M == 1) | (M == 2)).astype(np.uint8)          # skin + hair silhouette (bare body)
        cnt, _ = cv2.findContours(body, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov, cnt, -1, col, th)
    t = ov[:, x0:x1].copy(); cv2.putText(t, v, (8, 24), 0, 0.7, (0, 0, 0), 2); tiles.append(t)
sheet = np.hstack(tiles)
hdr = np.full((70 + 22 * len(extra), sheet.shape[1], 3), 255, np.uint8)
cv2.putText(hdr, 'Max body vs body_turn.png at the solved cameras (same arm pose for both; drawing is clothed, outlines are the bare body)', (8, 22), 0, 0.55, (0, 0, 0), 1)
cv2.putText(hdr, 'RED = ' + lb, (8, 48), 0, 0.6, (40, 40, 230), 2); cv2.putText(hdr, 'BLUE = ' + la, (520, 48), 0, 0.6, (230, 90, 0), 2)
for i, l in enumerate(extra): cv2.putText(hdr, l, (8, 72 + 22 * i), 0, 0.5, (0, 0, 0), 1)
cv2.imwrite(OUT, np.vstack([hdr, sheet]), [cv2.IMWRITE_JPEG_QUALITY, 90]); print('BA', OUT)
