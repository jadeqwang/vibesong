"""Native-resolution rainbow smear overlay (4 levels) registered to the v2 chase/blink pose, + skid_offset measured on the v2 skid frames."""
import sys, json, random; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lib import *
from scipy import ndimage
V = T + 'v2/'; FW2, FH2 = 264, 248
RAINBOW = [(232, 64, 64), (245, 150, 40), (250, 214, 60), (96, 200, 90), (60, 170, 220), (120, 100, 220), (200, 100, 210)]
def frames(name):
    s = Image.open(V + f'eraser_{name}_hi.png').convert('RGBA'); return [s.crop((k * FW2, 0, k * FW2 + FW2, FH2)) for k in range(s.width // FW2)]
def body(im):
    a = np.array(im)[..., 3] > 0; lab, n = ndimage.label(a); sz = ndimage.sum(a, lab, range(1, n + 1)); return lab == 1 + int(np.argmax(sz))
def pose(m):
    ys, xs = np.nonzero(m); c = np.array([xs.mean(), ys.mean()]); cov = np.cov(np.stack([xs - c[0], ys - c[1]])); w, v = np.linalg.eigh(cov); ax = v[:, 1]
    if ax[1] > 0: ax = -ax          # long axis pointing up
    return c, np.arctan2(ax[0], -ax[1])   # angle from vertical, + = leaning right
def main():
    base = frames('blink')[0]; m = body(base); ys, xs = np.nonzero(m); by = ys.max(); br = xs[ys > by - 8].max()
    P0 = np.array([br - 46 + SX, by - 62 + SY], float)       # smear centre: lower front face, about Jade's reach
    rnd = random.Random(7); strokes = []
    for k in range(11):
        ang = np.radians(rnd.uniform(-38, -22)); L = rnd.randint(10, 26); cx = rnd.gauss(0, 9 + k); cy = rnd.gauss(0, 6 + k * 0.7)
        strokes.append((cx, cy, ang, L, RAINBOW[k % 7], rnd.choice([3, 3, 4])))
    inner = ndimage.binary_erosion(m, iterations=3); outs = []
    for lv, n in enumerate([2, 4, 7, 11]):
        a = np.zeros((FH2, FW2, 4), np.uint8)
        for cx, cy, ang, L, col, th in strokes[:n]:
            for t in np.arange(-L / 2, L / 2, 0.5):
                x = P0[0] + cx + t * np.cos(ang); y = P0[1] + cy + t * np.sin(ang); taper = 1 if abs(t) < L / 2 - 3 else 0
                for d in range(th if taper else max(1, th - 1)):
                    xi, yi = int(round(x)), int(round(y + d))
                    if 0 <= xi < FW2 and 0 <= yi < FH2 and inner[yi, xi]: a[yi, xi] = col + (255,)
        outs.append(Image.fromarray(a))
    s = Image.new('RGBA', (FW2 * 4, FH2), (0, 0, 0, 0))
    for k, o in enumerate(outs): s.alpha_composite(o, (k * FW2, 0))
    s.save(V + 'eraser_smear_hi.png')
    def pivot(mm):
        yy, xx = np.nonzero(mm); b = yy.max(); return np.array([xx[yy > b - 8].max(), b], float)
    _, a0 = pose(m); c0 = pivot(m); offs = []; sk = frames('skid')
    for f in sk:
        _, a1 = pose(body(f)); c1 = pivot(body(f)); d = a1 - a0; R = np.array([[np.cos(d), -np.sin(d)], [np.sin(d), np.cos(d)]]); p1 = c1 + R @ (P0 - c0); offs.append([int(round(p1[0] - P0[0])), int(round(p1[1] - P0[1]))])
    offs = MANUAL or offs   # the moment-based estimate is unreliable on this wide body; offsets set by eye against previews/smear_check.png
    meta = json.load(open(V + 'sprites_hi.json'))
    meta['eraser_smear_hi'] = dict(file='eraser_smear_hi.png', frame_w=FW2, frame_h=FH2, frames=4, anchor=[132, 247], fps=1, loop=False, colors=7, skid_offset=offs,
                                   note='native-res overlay, levels 0-3, registered to eraser_chase_hi/eraser_blink_hi. skid_offset = per skid frame [dx, dy] in HI-FRAME PIXELS, image axes (y down), same sign convention as the old strip (old values were in 132-frame px: halve these if the engine works in old world units).')
    json.dump(meta, open(V + 'sprites_hi.json', 'w'), indent=1); print('P0', P0, 'skid_offset', offs)
    # preview: level 4 on blink pose + on each skid frame with its offset
    pv = []
    for lv in (0, 3):
        b = base.copy(); b.alpha_composite(outs[lv]); pv.append(b)
    for f, o in zip(sk, offs):
        b = f.copy(); t = Image.new('RGBA', b.size, (0, 0, 0, 0)); t.alpha_composite(outs[3], (max(o[0], 0), max(o[1], 0)), (max(-o[0], 0), max(-o[1], 0))); b.alpha_composite(t); pv.append(b)
    sheet(pv, 1, cols=5).save(V + 'previews/smear_check.png')
SX, SY = 14, 30
MANUAL = [[12, -16], [14, -14], [0, -8]]
if __name__ == '__main__': main()
