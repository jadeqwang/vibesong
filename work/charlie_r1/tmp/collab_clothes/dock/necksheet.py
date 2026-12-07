"""Neck close-up for Jade (drawing | newest only): rows = drawing, TAG bare-skin review render, TAG as built (proxy paint).
usage: necksheet.py TAG OUT.jpg "header line" """
import sys, json, numpy as np, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes'); import camlib as cl
T, OUT, HDR = sys.argv[1:4]
im = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/body_turn.png'); cams = json.load(open('xcc_cam2.json'))
Y0, Y1, HW, H = 1.47, 1.20, 0.17, 330; k = 768/0.36
cols = []
for r, v in zip(cams, ['front', 'q34', 'side', 'back']):
    cam = (r['yaw'], r['pitch'], r['roll'], r['px_per_m'], r['cx'], r['cy'])
    c = cl.project(np.array([[0, Y0, 0], [0, Y1, 0]]), *cam); s = r['px_per_m']; xc = c[0][0]
    d = im[int(c[0][1]):int(c[1][1]), int(xc-HW*s):int(xc+HW*s)]; Wd = int(H*2*HW/(Y0-Y1)); d = cv2.resize(d, (Wd, H))
    tiles = [d]
    for rd in (f'r_{T}_skin', f'r_{T}'):
        g = cv2.imread(f'{rd}/xcc_neck_{v}.png')
        t = g[int(384-(Y0-1.33)*k):int(384-(Y1-1.33)*k), int(384-HW*k):int(384+HW*k)]; tiles.append(cv2.resize(t, (Wd, H)))
    col = np.vstack([np.pad(t, ((0, 4), (0, 4), (0, 0)), constant_values=255) for t in tiles]); cv2.putText(col, v, (6, 22), 0, 0.65, (0, 0, 0), 2); cols.append(col)
sheet = np.hstack(cols); hdr = np.full((56, sheet.shape[1], 3), 255, np.uint8)
cv2.putText(hdr, f'Neck join, same world box (y 1.20-1.47 m): rows = drawing | {T} bare skin (flat review colour below the head paint) | {T} as built (proxy paint)', (6, 20), 0, 0.48, (0, 0, 0), 1)
cv2.putText(hdr, HDR, (6, 44), 0, 0.44, (230, 90, 0), 1)
cv2.imwrite(OUT, np.vstack([hdr, sheet]), [cv2.IMWRITE_JPEG_QUALITY, 90]); print('SHEET', OUT)
