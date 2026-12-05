# Opus cover 3 2026-12-05: forehead-centre scab fill. The fit projected hair-edge ghosts onto the forehead strip between the
# flat inpainted skin (above) and the brows: front-visible ragged brown/pale streaks (hat on, between the bangs, and hat off).
# UV box (4096 atlas) round the centre strip only (profiles never see it); texels darker/brighter than a smooth skin estimate
# are replaced by an inpaint from the surrounding skin; drawn brows (gray < bdark, grown) are never touched.
# python tools/forefill.py SRC_TAG DST_TAG [box=x0,y0,x1,y1] [bdark=75] [bmin=800] [bymin=280 (box rows)] [grow=14]
import sys, cv2, numpy as np
from pathlib import Path
root = Path(__file__).resolve().parents[1]
src, dst = sys.argv[1:3]
opt = dict(a.split('=') for a in sys.argv[3:])
x0, y0, x1, y1 = map(int, opt.get('box', '1900,640,2310,1035').split(','))
tex = cv2.imread(str(root / f'build/{src}_tex_final.png'))
sub = tex[y0:y1, x0:x1].copy()
g = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY)
dark = (g < int(opt.get('bdark', 75))).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(dark)
brow = np.zeros_like(dark)
for i in range(1, n):
    if st[i, 4] > int(opt.get('bmin', 800)) and st[i, 1] > int(opt.get('bymin', 280)): brow[lab == i] = 1       # the real brows: large dark components (ghost flecks are small)
gr = int(opt.get('grow', 14)); brow = cv2.dilate(brow, np.ones((2 * gr + 1,) * 2, np.uint8))
# the brows sit at the bottom of the box: protect everything below the brows' top edge in each column the brows occupy
cols = brow.any(0); top = np.where(cols, brow.argmax(0), sub.shape[0])
below = np.arange(sub.shape[0])[:, None] >= top[None, :]
fill = (~below) & (brow == 0)
# keep a 6 px skin ring at the box edge as inpaint source
fill[:6] = fill[-6:] = False; fill[:, :6] = fill[:, -6:] = False
m = fill.astype(np.uint8)
if opt.get('mode', 'smooth') == 'inpaint':
    out = cv2.inpaint(sub, m, 12, cv2.INPAINT_TELEA)
    out = np.where(m[..., None] > 0, cv2.GaussianBlur(out, (0, 0), 6), sub)
else:   # smooth: normalised-convolution blur of the non-brow texels (keeps the lit/flat tone gradient, drops ragged edges + flecks)
    sg = float(opt.get('sigma', 18)); ok = ((brow == 0) & (g >= int(opt.get('srcmin', 95)))).astype(np.float32)
    num = cv2.GaussianBlur(sub.astype(np.float32) * ok[..., None], (0, 0), sg); den = cv2.GaussianBlur(ok, (0, 0), sg)[..., None]
    out = (num / np.maximum(den, 1e-3)).clip(0, 255)
a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 4)[..., None]
sub2 = (sub * (1 - a) + out * a).astype(np.uint8)
tex[y0:y1, x0:x1] = sub2
cv2.imwrite(str(root / f'build/{dst}_tex_final.png'), tex)
print('forefill texels', int(m.sum()), 'box', (x0, y0, x1, y1))
cv2.imwrite(str(root / f'log/{dst}_forefill.jpg'), np.hstack([sub, sub2]))
