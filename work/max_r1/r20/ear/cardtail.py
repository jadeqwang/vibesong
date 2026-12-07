# collab_ear/cardtail.py SRC TAG [sig=14] : GLB tail softening the hard BACK edge of the skin tongue under the lobe in the two profile
# EAR cards (Lash prim 1 kind 1, image 17 'lash_gated', atlas L x 11290-11850, R x 11970-12520). Alpha only, horizontal Gaussian blur
# inside a feathered box around that edge. Touches ONLY image 17 alpha texels in the two boxes.
import sys, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/r9/m'); from glbio import *
W = '/home/jade/Documents/vibesong/work/max_r1'; src, tag = sys.argv[1:3]; A = dict(a.split('=', 1) for a in sys.argv[3:])
SG = float(A.get('sig', 14)); assert tag.startswith(('xm', 'r20'))
j, v = read_glb(f'{W}/build/{src}.glb'); T = img(j, v, 17); O = T.copy(); a = T[..., 3].astype(np.float32)
# boxes (atlas px): (x0, x1, y0, y1) around the tongue's back edge (L edge x~11645, y 640-740; R edge x~12110, y 575-735)
BOX = {'L': (11600, 11700, 600, 790), 'R': (12060, 12160, 545, 790)}
for k, (x0, x1, y0, y1) in BOX.items():
    sub = a[y0:y1, x0 - 60:x1 + 60]; bl = cv2.GaussianBlur(sub, (0, 0), sigmaX=SG, sigmaY=1.0)[:, 60:-60]
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    w = np.clip(np.minimum.reduce([(xx - x0) / 25, (x1 - xx) / 25, (yy - y0) / 30, (y1 - yy) / 30]), 0, 1)
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - w) + bl * w
T[..., 3] = np.clip(np.round(a), 0, 255).astype(np.uint8); setimg(j, v, 17, T)
print(tag, 'alpha texels changed', int((T[..., 3] != O[..., 3]).sum()))
write_glb(f'{W}/build/{tag}.glb', j, v); copy_side(src, tag)
