# collab_ear/uvgrid.py NAME OUT [step=32] : ear crop of r_aw4w/NAME with Body-UV iso-lines (every step texels; x red, y blue; label every 4th)
import sys; sys.path.insert(0, '.'); from earlib import *
n, out = sys.argv[1:3]; st = int(sys.argv[3]) if len(sys.argv) > 3 else 32
x0, y0 = box(n); u = np.load(f'uv/uv_{n}.npz'); sl = np.s_[y0:y0 + 2 * H, x0:x0 + 2 * H]
im = cv2.imread(f'r_aw4w/{n}.png')[sl].copy(); tx, ty, pu = u['tx'][sl], u['ty'][sl], u['pure'][sl]
big = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
for a, col in ((tx, (0, 0, 255)), (ty, (255, 0, 0))):
    q = np.floor(a / st); e = pu & ((q != np.roll(q, 1, 0)) | (q != np.roll(q, 1, 1))) & np.roll(pu, 1, 0) & np.roll(pu, 1, 1)
    e2 = cv2.resize(e.astype(np.uint8), None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST) > 0
    big[e2] = (0.5 * big[e2] + 0.5 * np.array(col)).astype(np.uint8)
for yy in range(8, 2 * H, 40):
    for xx in range(8, 2 * H, 48):
        if pu[yy, xx]: cv2.putText(big, f'{int(tx[yy,xx])},{int(ty[yy,xx])}', (2 * xx, 2 * yy), cv2.FONT_HERSHEY_SIMPLEX, .33, (255, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(out, big[int(sys.argv[4]) if len(sys.argv) > 4 else 0:][:, :], [cv2.IMWRITE_JPEG_QUALITY, 90])
