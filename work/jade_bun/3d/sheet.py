"""Sheet: per view v5 painting | 3D render (same camera/frame). usage: sheet.py RENDER_DIR OUT.jpg [scale]"""
import sys; sys.path.insert(0, '.'); from lib3d import *
rd, out = sys.argv[1], sys.argv[2]; sc = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
W, H = int(1024 * sc), int(1280 * sc); rows = []
for v in VIEWS:
    a = cv2.resize(cv2.imread(f'{V5}/{v}.png'), (W, H), interpolation=cv2.INTER_AREA); b = cv2.resize(cv2.imread(f'{rd}/{v}.png'), (W, H), interpolation=cv2.INTER_AREA)
    lab = np.full((int(34 * sc * 2), 2 * W, 3), 255, np.uint8)
    cv2.putText(lab, f'{v[5:]}: v5 painting | 3D', (8, int(24 * sc * 2)), cv2.FONT_HERSHEY_SIMPLEX, 0.8 * sc * 2, (0, 0, 0), 2)
    rows.append(np.vstack([lab, np.hstack([a, b])]))
cols = 2; pad = np.full_like(rows[0], 255)
while len(rows) % cols: rows.append(pad)
grid = np.vstack([np.hstack(rows[i:i + cols]) for i in range(0, len(rows), cols)])
cv2.imwrite(out, grid, [cv2.IMWRITE_JPEG_QUALITY, 90]); print(out, grid.shape)
