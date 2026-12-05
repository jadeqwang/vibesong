# eartone_o4.py SRC DST PROBE_DIR RENDER_TAG [views=head_front,head_q34_l,head_q34_r] [sig=6] [gmin=.75] [gmax=1.3] [npz=ear_uv] (Opus cover 4)
# Low-frequency tone gain (drawing / render) for a texel region (default: ear faces, build/ear_uv.npz from chinseam_o4.py dump xmin=.074), the Jade r21 'ear
# tone gain' idea done through a UV-CODED PROBE render (tex R=u, G=v, flat look; PROBE_DIR/VIEW.png from the same geometry): every Body pixel of the region
# knows its texel, so the screen-space gain blur(ref)/blur(render) is splatted into UV space, averaged over views, normalised-conv filled and applied to the
# region's texels only (feathered). Hair pixels (dark in the drawing or non-Body in the probe) are skipped.
import sys, cv2, numpy as np
from pathlib import Path
root = Path(__file__).resolve().parents[1]; src, dst, PD, RT = sys.argv[1:5]; o = dict(a.split('=') for a in sys.argv[5:])
views = o.get('views', 'head_front,head_q34_l,head_q34_r').split(','); sig = float(o.get('sig', 6)); gmin, gmax = float(o.get('gmin', .75)), float(o.get('gmax', 1.3))
REF = Path('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1')
tex = cv2.imread(str(root / f'build/{src}_tex_final.png')); H, W = tex.shape[:2]
z = np.load(root / f"build/{o.get('npz', 'ear_uv')}.npz"); reg = np.zeros((H, W), np.uint8)
for k in z.files:
    q = z[k]; cv2.fillPoly(reg, [np.c_[q[:, 0] * W, (1 - q[:, 1]) * H].astype(np.int32)], 1)
reg = cv2.morphologyEx(reg, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
S = 512; num = np.zeros((S, S, 3), np.float32); den = np.zeros((S, S), np.float32)   # gain accumulated on a 512 UV grid (probe precision is 1/255)
for v in views:
    p = cv2.imread(f'{PD}/{v}.png').astype(np.float32); ren = cv2.imread(str(root / f'metric/out/{RT}/{v}.png')).astype(np.float32); ref = cv2.imread(str(REF / f'{v}.png')).astype(np.float32)
    u = p[..., 2] / 255; vv = p[..., 1] / 255; body = p[..., 0] < 3
    ui = np.clip((u * W).astype(int), 0, W - 1); vi = np.clip(((1 - vv) * H).astype(int), 0, H - 1); inr = body & (reg[vi, ui] > 0)
    ok = inr & (ref.mean(2) > 90) & (ren.mean(2) > 60); okf = ok.astype(np.float32)
    br = cv2.GaussianBlur(ref * okf[..., None], (0, 0), sig) / np.maximum(cv2.GaussianBlur(okf, (0, 0), sig), 1e-3)[..., None]
    bn = cv2.GaussianBlur(ren * okf[..., None], (0, 0), sig) / np.maximum(cv2.GaussianBlur(okf, (0, 0), sig), 1e-3)[..., None]
    g = np.clip(br / np.maximum(bn, 1), gmin, gmax); ys, xs = np.nonzero(ok)
    gu = (u[ys, xs] * S).astype(int).clip(0, S - 1); gv = ((1 - vv[ys, xs]) * S).astype(int).clip(0, S - 1)
    np.add.at(num, (gv, gu), g[ys, xs]); np.add.at(den, (gv, gu), 1); print('EARTONE', v, 'px', len(ys), 'median gain', np.median(g[ys, xs], 0).round(3), flush=True)
nb = cv2.GaussianBlur(num, (0, 0), 4); db = cv2.GaussianBlur(den, (0, 0), 4)[..., None]; G = np.where(db > 1e-3, nb / np.maximum(db, 1e-6), 1.0)
G = cv2.resize(G.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); cov = cv2.resize((db[..., 0] > .05).astype(np.float32), (W, H))
w = cv2.GaussianBlur(cv2.erode(reg.astype(np.float32), np.ones((9, 9))), (0, 0), 4) * reg * cov
out = tex.astype(np.float32) * (1 + (G - 1) * w[..., None]); cv2.imwrite(str(root / f'build/{dst}_tex_final.png'), out.clip(0, 255).astype(np.uint8)); print('EARTONE done', dst, 'texels', int((w > .05).sum()), flush=True)
