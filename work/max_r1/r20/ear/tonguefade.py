# collab_ear/tonguefade.py SRC TAG [k=1] [lo=120] [hi=160] : GLB tail (A4 remainder): fade the profile ear card's darker skin TONGUE behind and
# under the lobe (image 17; R card atlas x 11970+, L card 11290+) so the 3D skin shows instead of a hard-edged strip. Inside a feathered box
# below the concha (card-local y >= 580), alpha *= 1 - k*w with w = 1 - smoothstep(lo, hi, luminance) (tongue lum ~95-110, lobe ~185),
# w blurred 6 px. Alpha only; touches only image 17 texels in the two boxes.
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/r9/m'); from glbio import *
W = '/home/jade/Documents/vibesong/work/max_r1'; src, tag = sys.argv[1:3]; A = dict(a.split('=', 1) for a in sys.argv[3:])
K, LO, HI = float(A.get('k', 1)), float(A.get('lo', 120)), float(A.get('hi', 160)); assert tag.startswith(('xm', 'r20'))
BOX = {'R': (11970 + 100, 11970 + 400, 580, 810), 'L': (11290 + 160, 11290 + 460, 580, 810)}
j, v = read_glb(f'{W}/build/{src}.glb'); T = img(j, v, 17); O = T.copy()
for k, (x0, x1, y0, y1) in BOX.items():
    c = T[y0:y1, x0:x1].astype(np.float32); L = c[..., :3].mean(2)
    t = np.clip((L - LO) / (HI - LO), 0, 1); w = 1 - t * t * (3 - 2 * t); w = cv2.GaussianBlur(w, (0, 0), 6)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    f = np.clip(np.minimum.reduce([(xx - x0) / 20, (x1 - xx) / 20, (yy - y0) / 25, (y1 - yy) / 10 + 1]), 0, 1)
    c[..., 3] *= 1 - K * w * f; T[y0:y1, x0:x1, 3] = np.clip(np.round(c[..., 3]), 0, 255).astype(np.uint8)
setimg(j, v, 17, T); print(tag, 'alpha texels changed', int((T[..., 3] != O[..., 3]).sum()))
write_glb(f'{W}/build/{tag}.glb', j, v); copy_side(src, tag)
