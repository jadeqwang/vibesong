"""v48_dance: rewrite the tiny garbled sleeve label in a full-body shot (pb_label48's rule: keep the take's own drawn label and ring, write only on
label-white >= MARGIN px from any dark or orange pixel, text clipped to that interior). pb_label48/pb_sewn48 assume a slow close-up; here the label
is ~25 px and the figure spins, so the label is found per frame by find_label.py (media/cutscenes/_work/v48/dance/) and frames without a confident
detection are left exactly as drawn.
    $OSPY tools/cutscenes/pb_smalllabel48.py IN.mp4 LABELS.json OUT.mp4 [--margin=3] [--minring=0.6] [--proof=OUT.jpg]"""
import cv2, numpy as np, sys, json, subprocess
FF = "/home/jade/Documents/vibesong/.venv/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v7.0.2"
R0 = "/home/jade/Documents/vibesong/"
a_ = [x for x in sys.argv[1:] if not x.startswith('--')]; o = dict((x[2:].split('=', 1) + [''])[:2] for x in sys.argv[1:] if x.startswith('--'))
src, lj, out = a_; MARGIN = int(o.get('margin', 3)); MINRING = float(o.get('minring', 0.6)); proof = o.get('proof')
L = {r['k']: r for r in json.load(open(lj))}
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
pp = cv2.imread(R0 + "inputs/sleeve_patch_1420MHz.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
PS = 400; pp = cv2.resize(pp, (PS, PS), interpolation=cv2.INTER_AREA); lum = pp[..., :3].mean(2)
yy, xx = np.mgrid[:PS, :PS]; rr = np.hypot(xx - PS / 2, yy - PS / 2) / (PS / 2)
TXT = (np.clip((0.6 - lum) / 0.4, 0, 1) * (rr < 0.76)).astype(np.float32)
OUT = []; changed = []; stats = []
for k, f in enumerate(F):
    g = f.copy(); r = L.get(k)
    if not r or r.get('x') is None or r.get('ring', 0) < MINRING: OUT.append(g); changed.append(None); continue
    cx, cy, MA, ma, ang = r['x'], r['y'], r['MA'], r['ma'], r['ang']
    S = 70; x0, y0 = int(cx) - S, int(cy) - S; reg = g[y0:y0 + 2 * S, x0:x0 + 2 * S].astype(np.float32)
    hsv = cv2.cvtColor(reg.astype(np.uint8), cv2.COLOR_BGR2HSV); gray = cv2.cvtColor(reg.astype(np.uint8), cv2.COLOR_BGR2GRAY)
    white = ((hsv[..., 1] < 50) & (hsv[..., 2] > 185)).astype(np.uint8)
    orange = ((hsv[..., 0] >= 4) & (hsv[..., 0] <= 22) & (hsv[..., 1] >= 110)).astype(np.uint8)
    # the visible interior = the detected ellipse (fitted to the label's white inside its ring) unioned with the white component at the centre,
    # closed over its old text; comp = the label-white px inside it (dense old text can split the white into pieces)
    ell = np.zeros(white.shape, np.uint8); cv2.ellipse(ell, ((S + cx - int(cx), S + cy - int(cy)), (MA * 1.02, ma * 1.02), ang), 1, -1)
    n, lab, st, cen = cv2.connectedComponentsWithStats(white, 8)
    if n < 2: OUT.append(g); changed.append(None); continue
    i = 1 + int(np.argmin([np.hypot(cen[j][0] - S, cen[j][1] - S) for j in range(1, n)]))
    c1 = (lab == i).astype(np.uint8)
    cnts, _ = cv2.findContours(cv2.morphologyEx(np.maximum(c1, ell * white), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    interior = np.zeros_like(c1); cv2.drawContours(interior, [cv2.convexHull(max(cnts, key=cv2.contourArea))], -1, 1, -1)
    interior = np.maximum(interior, ell); comp = (white & interior).astype(np.uint8)
    # never near the drawn ring (dark px reaching outside the interior) or the orange band
    ring = ((gray < 95).astype(np.uint8) & (1 - cv2.erode(interior, np.ones((3, 3), np.uint8))))
    keep_away = cv2.dilate(np.maximum(ring, orange), np.ones((2 * MARGIN + 1, 2 * MARGIN + 1), np.uint8))
    core = interior * (1 - keep_away)
    if core.sum() < 25: OUT.append(g); changed.append(None); stats.append((k, 0)); continue
    soft = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 0.8) * core
    wpx = (comp * core).astype(bool); base = np.median(reg[wpx], axis=0) if wpx.sum() > 5 else np.float32([235, 238, 240])
    blur_w = cv2.GaussianBlur(reg * comp[..., None], (0, 0), 4) / np.maximum(cv2.GaussianBlur(comp.astype(np.float32), (0, 0), 4), 1e-3)[..., None]
    fill = np.where((comp > 0)[..., None] | (blur_w.sum(2) < 30)[..., None], base, blur_w)
    # text: upright (the drawn label's own text runs upright), the asset disc scaled to the label interior's extent (foreshortening = narrower x)
    ys, xs = np.nonzero(interior); hx = (xs.max() - xs.min() + 1) * 0.5 * float(o.get('tfill', 0.95)); hy = (ys.max() - ys.min() + 1) * 0.5 * float(o.get('tfill', 0.95))
    mx, my = (xs.max() + xs.min()) * 0.5, (ys.max() + ys.min()) * 0.5
    A = np.float32([[hx, 0], [0, hy]]) / (PS / 2); M = np.hstack([A, np.float32([[mx], [my]]) - A @ np.float32([[PS / 2], [PS / 2]])])
    t = cv2.warpAffine(TXT, M, (2 * S, 2 * S), flags=cv2.INTER_AREA) * soft
    t = cv2.GaussianBlur(t, (0, 0), 0.5); ink = np.float32([38, 36, 40])
    new = fill * (1 - t[..., None]) + ink * t[..., None]
    m3 = soft[..., None]; reg2 = reg * (1 - m3) + new * m3
    g[y0:y0 + 2 * S, x0:x0 + 2 * S] = np.clip(reg2, 0, 255).astype(np.uint8)
    d = np.abs(g.astype(int) - f.astype(int)).sum(2) > 6
    # proof stats: changed px on ring/orange (must be 0)
    full_ro = np.zeros(d.shape, bool); full_ro[y0:y0 + 2 * S, x0:x0 + 2 * S] = (np.maximum(ring, orange) > 0)
    stats.append((k, int((d & full_ro).sum()))); OUT.append(g); changed.append((d, x0, y0, S))
h, w = F[0].shape[:2]
p = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for fr in OUT: p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait()
print('frames', len(F), 'rewritten', sum(c is not None for c in changed), 'changed px on ring/orange per frame:', stats)
if proof:
    tiles = []
    for k in [i for i, c in enumerate(changed) if c is not None][::max(1, sum(c is not None for c in changed) // 4)][:4]:
        d, x0, y0, S = changed[k]; o_ = F[k][y0:y0 + 2 * S, x0:x0 + 2 * S]; n_ = OUT[k][y0:y0 + 2 * S, x0:x0 + 2 * S]
        red = o_.copy(); red[d[y0:y0 + 2 * S, x0:x0 + 2 * S]] = (40, 40, 230)
        row = np.hstack([cv2.resize(x, (280, 280), interpolation=cv2.INTER_NEAREST) for x in (o_, n_, red)]); cv2.putText(row, f'frame {k}', (6, 20), 0, 0.6, (0, 0, 200), 2); tiles.append(row)
    cv2.imwrite(proof, np.vstack(tiles))
