# r6/s/gutterfill.py TAG [keep=6] : r6 skin fork. Texels of build/TAG_tex_final.png that no Body triangle covers (atlas gutter) still bleed into the
# render through bilinear/mipmap filtering: Max's gutter holds black drawn-hair/collar blobs next to the neck-side triangles (dark spikes on the neck in
# 3/4). Fill every uncovered texel by push-pull from covered texels. Covered = UV raster of the build's own Body triangles (base= a finished build's TAG_base.npz loop UVs, default M4) plus a
# 'keep'-px box around every UV vertex (collapsed swatch UVs such as the eye-bag/parting swatches stay untouched). Edits the png in place.
import sys, numpy as np, cv2
W = '/home/jade/Documents/vibesong/work/max_r1'; TAG = sys.argv[1]; A = dict(a.split('=') for a in sys.argv[2:]); K = int(A.get('keep', 24))
BASE = A.get('base', f'{W}/build/M4_base.npz')   # final UVs incl. the nose-tile / swatch overrides apply_fit makes: a finished build of the same recipe (frozen)
d = np.load(BASE, allow_pickle=True); uv = d['Body/loop_uv'][d['Body/tri_loop']]
pt = f'{W}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt).astype(np.float32); H, Wd = tex.shape[:2]
px = np.stack([uv[..., 0] * Wd - .5, (1 - uv[..., 1]) * H - .5], -1)
cov = np.zeros((H, Wd), np.uint8); S = 4
cv2.fillPoly(cov, [np.rint(t * S).astype(np.int32) for t in px], 1, lineType=cv2.LINE_8, shift=2)
pts = np.zeros((H, Wd), np.uint8); ext = (px.max(1) - px.min(1)).max(1)   # keep boxes around every UV vertex (r6s6 recipe); keepall=0: only collapsed swatch tris (untested in a build)
q = np.rint((px if A.get('keepall', '1') == '1' else px[ext < 1.0]).reshape(-1, 2)).astype(int); ok = (q[:, 0] >= 0) & (q[:, 0] < Wd) & (q[:, 1] >= 0) & (q[:, 1] < H); pts[q[ok, 1], q[ok, 0]] = 1
cov = cv2.dilate(cov, np.ones((5, 5), np.uint8)) | cv2.dilate(pts, np.ones((2 * K + 1, 2 * K + 1), np.uint8))
c = cov.astype(np.float32); fill = np.zeros_like(tex); done = np.zeros((H, Wd), bool)
for sg in (3, 8, 20, 50, 120, 300):
    a_ = cv2.GaussianBlur(tex * c[..., None], (0, 0), sg); d_ = cv2.GaussianBlur(c, (0, 0), sg); use = ~done & (d_ > 0.02); fill[use] = a_[use] / d_[use][:, None]; done |= use
un = (cov == 0) & done; tex[un] = fill[un]
cv2.imwrite(pt, tex.clip(0, 255).astype(np.uint8)); print('GUTTERFILL', TAG, 'covered %.3f filled %d' % (cov.mean(), int(un.sum())), flush=True)
