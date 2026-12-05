# rimclean23.py TAG [k=v] : r22 open mouths, texture step (after lippaint21; keeps the alpha channel, so it may also run after neckalpha21).
# The lip rim grid island (fitlib M21_RIMUV: u = column, v = ring H..Z; lower band cols 13..25, upper band cols 25..13) is painted by projection from the CLOSED mouth:
# the columns next to the mouth corners are folded away there and hold junk (dark smears, tan patches, stamps). In x_sing / x_surprised those columns unroll into
# the visible side walls of the opening = the 'crumpled glassy corner shards'. Fix: in the corner columns the texels become mix * (ring profile of the nearest clean
# column) + (1 - mix) * (heavy low-pass of what was there), ramped in over `ramp` columns.
# k=v: lo=16.5,21.5 (lower band clean range) up=31.5,6.5 (upper band clean range, wraps) ramp=1.5 mix=0.6 sig=1.2 (low-pass sigma, columns)
import sys, cv2, numpy as np
W15 = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; A = dict(a.split('=') for a in sys.argv[2:] if '=' in a)
LO = [float(x) for x in A.get('lo', '16.5,21.5').split(',')]; UP = [float(x) for x in A.get('up', '31.5,6.5').split(',')]; RAMP = float(A.get('ramp', 1.5)); MIX = float(A.get('mix', 0.6)); SIG = float(A.get('sig', 1.2))
tp = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(tp, cv2.IMREAD_UNCHANGED); H, W = tex.shape[:2]; rgb = tex[:, :, :3].astype(np.float32); n = 0
def band(v0, ncol, c_first, clean):
    global n
    x0 = int(round(0.197 * W)) - 3; x1 = int(round(0.338 * W)) + 4; y0 = int(round((1 - (v0 + 0.066)) * H)) - 3; y1 = int(round((1 - v0) * H)) + 4
    blk = rgb[y0:y1, x0:x1].copy(); xs = np.arange(x0, x1); col = c_first + (xs / W - 0.197) / 0.141 * ncol   # column coordinate (unwrapped) per texel column
    a, b = clean; pc = W * 0.141 / ncol   # px per column
    wl = np.clip((a - col) / RAMP, 0, 1); wr = np.clip((col - b) / RAMP, 0, 1); w = np.maximum(wl, wr); w = w * w * (3 - 2 * w)
    ia = int(np.argmin(np.abs(col - a))); ib = int(np.argmin(np.abs(col - b))); k = max(int(pc * 0.5), 2)
    pa = np.median(blk[:, ia:ia + k], axis=1); pb = np.median(blk[:, ib - k:ib], axis=1); prof = np.where((col < (a + b) / 2)[None, :, None], pa[:, None, :], pb[:, None, :])
    low = cv2.GaussianBlur(blk, (0, 0), sigmaX=SIG * pc, sigmaY=2.0, borderType=cv2.BORDER_REPLICATE)
    ring = 7.0 * (y1 - 4 - np.arange(y0, y1)) / max(y1 - y0 - 7, 1); wv = np.clip((ring - float(A.get('rv0', 1.2))) / float(A.get('rvw', 1.0)), 0, 1); wv = wv * wv * (3 - 2 * wv)   # rings H, G keep their texels: they are the closed-mouth corner (a transplanted dark parting profile gave a dark speck at the neutral 3/4 corners) and are tucked away in the open keys anyway
    new = MIX * prof + (1 - MIX) * low; out = blk + (w[None, :] * wv[:, None])[:, :, None] * (new - blk); rgb[y0:y1, x0:x1] = out; n += int((w > 0.01).sum()) * (y1 - y0)
band(0.027, 12, 13.0, LO)                                   # lower band: columns 13..25
band(0.107, 26, 25.0, (UP[0], UP[1] + 38.0))                # upper band: columns 25..51 (= 13)
PAD = int(A.get('pad', 4))   # gutter (lesson from Charlie's atlas): the band borders are replicated outwards so bilinear / mip sampling at the H row and the band ends never mixes in the tan surround
for v0 in (0.027, 0.107):
    x0 = int(round(0.197 * W)); x1 = int(round(0.338 * W)); y0 = int(round((1 - (v0 + 0.066)) * H)); y1 = int(round((1 - v0) * H))
    for k in range(1, PAD + 1): rgb[y0 - k, x0:x1 + 1] = rgb[y0, x0:x1 + 1]; rgb[y1 + k, x0:x1 + 1] = rgb[y1, x0:x1 + 1]
    for k in range(1, PAD + 1): rgb[y0 - PAD:y1 + PAD + 1, x0 - k] = rgb[y0 - PAD:y1 + PAD + 1, x0]; rgb[y0 - PAD:y1 + PAD + 1, x1 + k] = rgb[y0 - PAD:y1 + PAD + 1, x1]
tex[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8); cv2.imwrite(tp, tex); print(f'RIMCLEAN23 {TAG} corner-column texels cleaned {n} | channels {tex.shape[2]}')
