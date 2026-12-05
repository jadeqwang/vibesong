# temple27.py TAG [k=v ..] [dbg=1] : r24 temple fork. Texture step (after nfill25, BEFORE iriswarp23 / neckalpha21; alpha kept if present): edits build/TAG_tex_final.png in place
# (backup build/TAG_tex_final_pretemple27.png; a present backup is the start state, so the step can be repeated).
# Jade 12-05: "the lowest hanging fruit that looks obvious to my eyeball is on her temples right outside of her eyes".
# CAUSE (tmp/r27_temple/probe_u1b_*.jpg): the skin albedo beside the outer eye corner carries the drawings' wispy temple strands as short fat dark strokes ('second brow tail'),
# stair-stepped patch borders between the view projections, and brown hair-shadow under the hairline; the game hair does not cover them ("hair is hair, skin is skin").
# Zone (texel space, from the fit geometry, both sides): lateral of the outer canthus, from below the eye to above the brow tail, back to in front of the ear; the brow itself
# (dark component connected to the brow over the eye) and the lid / lash band next to the eye are protected. In the zone the albedo becomes a smooth robust field of the zone's
# own clean skin (dark / desaturated hair residue and pale patch outliers rejected, two passes), so strokes and stair-steps go and the drawn low-frequency tone stays.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
import nfill25_common as common; TAG = sys.argv[1]; Q = dict(a.split('=') for a in sys.argv[2:] if '=' in a); f = lambda k, d: float(Q.get(k, d))
import numpy as _np, cv2 as _cv
_pt = f'/home/jade/Documents/vibesong/work/jade_r15/build/{TAG}_tex_final.png'; _bk = _pt.replace('.png', '_pretemple27.png')
if os.path.exists(_bk): _cv.imwrite(_pt, _cv.imread(_bk, _cv.IMREAD_UNCHANGED))
else: _cv.imwrite(_bk, _cv.imread(_pt, _cv.IMREAD_UNCHANGED))
common.setup(TAG, globals())
raw = cv2.imread(pt, cv2.IMREAD_UNCHANGED); tex = raw[..., :3].astype(np.float32) / 255.0; ec = st['ec']
e = S.cls['ear']; ev = np.unique(tri.cpu().numpy()[e].ravel()); ear_zf = float(Vn[ev][:, 2].max())      # front-most ear vertex
L = lab(tex); C = np.hypot(L[..., 1], L[..., 2]); X = Pi[..., 0]; Y = Pi[..., 1]; Z = Pi[..., 2]
wz = np.zeros((H, W), np.float32); brow = np.zeros((H, W), bool); dark = ((L[..., 0] < f('lmin', 50)) | (C < f('cmin', 16))) & cov
scalp = cv2.morphologyEx(((L[..., 0] < f('lscalp', 22)) & cov).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))          # black scalp under the hair cap: kept
_n, _cc, _st, _ = cv2.connectedComponentsWithStats(scalp, connectivity=8); scalp = np.isin(_cc, [j for j in range(1, _n) if _st[j, cv2.CC_STAT_AREA] > 20000]).astype(np.uint8)   # only the big scalp sheets (small black blobs are strand residue)
scalpd = cv2.GaussianBlur(cv2.dilate(scalp, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(f('sgrow', 3)),) * 2)).astype(np.float32), (0, 0), 1.5)
vdark = (L[..., 0] < f('lbrow', 40)) & cov & (scalp == 0)
for i in (0, 1):
    s = 1.0 if ec[i][0] > 0 else -1.0; xo = s * (X - ec[i][0]); dy = Y - ec[i][1]; d3 = np.sqrt((X - ec[i][0]) ** 2 + dy ** 2 + (Z - ec[i][2]) ** 2)
    xs_ = f('xup', 0.014) * sstep(0.042, 0.052, dy)                                                                 # above the brow tail the zone reaches further medially (strand residue over the brow end)
    w = sstep(f('x0', 0.012) - xs_, f('x1', 0.017) - xs_, xo) * sstep(f('d0', 0.0175), f('d1', 0.022), d3)                      # lateral of the outer canthus, clear of the lid rim
    w = w * sstep(-f('ylo', 0.050), -f('ylo', 0.050) + 0.015, dy) * (1 - sstep(f('yhi', 0.085), f('yhi', 0.085) + 0.012, dy))
    w = w * sstep(ear_zf + f('back', 0.004), ear_zf + f('back', 0.004) + 0.010, Z) * cf; wz = np.maximum(wz, w.astype(np.float32))
    band = vdark & (xo > -0.012) & (xo < f('btail', 0.026)) & (dy > f('by0', 0.020)) & (dy < 0.062)                # brow band incl. its tail (up to btail m lateral of the eye centre)
    ncc, cc = cv2.connectedComponents(band.astype(np.uint8), connectivity=8); seed = band & (xo < f('bseed', 0.010))
    ids = np.unique(cc[seed]); ids = ids[ids > 0]; brow |= np.isin(cc, ids)
brow = cv2.morphologyEx(brow.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(f('bopen', 7)),) * 2)) > 0   # spurs hanging off the brow end are strand residue, not brow
browp = cv2.dilate(brow.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(f('bgrow', 7)),) * 2)).astype(np.float32); browp = cv2.GaussianBlur(browp, (0, 0), 2.5)
wz = cv2.GaussianBlur(wz, (0, 0), 3) * cf * (1 - np.clip(browp, 0, 1)) * (1 - np.clip(scalpd, 0, 1))
src = cf * (cv2.GaussianBlur(wz, (0, 0), 50) > 0.02) * (1 - cv2.dilate(brow.astype(np.uint8), np.ones((11, 11), np.uint8)))
clean = (src * (~dark)).astype(np.float32); clean = cv2.erode(clean, np.ones((int(f('cer', 7)),) * 2, np.uint8))
SG = f('sg', 48); F0, _ = nblur(tex, clean, SG); F0 = np.where((cv2.GaussianBlur(clean, (0, 0), SG) > 0.02)[..., None], F0, fillfrom(tex, clean, (SG, SG * 2, SG * 4)))
LF = lab(F0); d0 = L - LF; CF = np.hypot(LF[..., 1], LF[..., 2])
bad = (d0[..., 0] < -f('dlo', 2.0)) | (d0[..., 0] > f('dhi', 2.5)) | ((C - CF) < -f('dc', 3.0)) | dark
bad = cv2.dilate((bad & (src > 0)).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(f('grow', 9)),) * 2)) > 0
c2 = (clean * (~bad)).astype(np.float32); SG2 = f('sg2', 30); F1, d1 = nblur(tex, c2, SG2); F1 = np.where((d1 > 0.03)[..., None], F1, fillfrom(tex, c2, (SG2, SG2 * 2, SG2 * 4, SG2 * 8)))
np.savez_compressed(f'{W15}/build/{TAG}_temple27.npz', browP=Pi[brow].astype(np.float32), wz=(wz * 255).astype(np.uint8))   # for strand27.py (brow positions, zone)
amt = f('amt', 1.0); out = tex * (1 - wz[..., None] * amt) + F1 * (wz[..., None] * amt)
raw2 = raw.copy(); raw2[..., :3] = (out * 255).clip(0, 255).round().astype(np.uint8); cv2.imwrite(pt, raw2)
ch = (np.abs(raw2[..., :3].astype(int) - raw[..., :3].astype(int)).max(2) > 2)
print(f'TEMPLE27 {TAG} zone texels {int((wz > 0.5).sum())} sources {int(c2.sum())} outliers in zone {int((bad & (wz > 0.5)).sum())} brow texels {int(brow.sum())} changed {int(ch.sum())} tex {W}x{H} channels {raw.shape[2]}')
if Q.get('dbg'):
    o = f'{W15}/tmp/r27_temple'; ys, xs = np.where(wz > 0.02); rows = []
    for s_ in (0, 1):
        m = (xs < W // 2) if s_ == 0 else (xs >= W // 2)
        if not m.any(): continue
        x0, x1, y0, y1 = xs[m].min() - 60, xs[m].max() + 60, ys[m].min() - 60, ys[m].max() + 60; x0, y0 = max(x0, 0), max(y0, 0)
        ov = raw[y0:y1, x0:x1, :3].copy(); zc = (wz[y0:y1, x0:x1] > 0.5).astype(np.uint8); cs, _ = cv2.findContours(zc, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov, cs, -1, (0, 255, 0), 1)
        ov[brow[y0:y1, x0:x1]] = (255, 0, 255); bb = (bad & (wz > 0.5))[y0:y1, x0:x1]; ov2 = raw[y0:y1, x0:x1, :3].copy(); ov2[bb] = (0, 0, 255)
        rows.append(cv2.resize(np.hstack([raw[y0:y1, x0:x1, :3], ov, ov2, raw2[y0:y1, x0:x1, :3]]), None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA))
    wm = max(r.shape[1] for r in rows); rows = [cv2.copyMakeBorder(r, 0, 0, 0, wm - r.shape[1], cv2.BORDER_CONSTANT) for r in rows]
    cv2.imwrite(f'{o}/tex_{TAG}.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('TEMPLE27 dbg', f'{o}/tex_{TAG}.jpg', np.vstack(rows).shape)
