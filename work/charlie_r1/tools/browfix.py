"""browfix.py TAG [mirror=1] [fore=1] : Opus interim (2026-12-05). Eye-region blind judge on c22 picked the render 36/36; tells "blocky brow
patch / doubled brow" (character's right brow, atlas LEFT half: a hair-strand ghost brow above the real one with a skin rectangle between)
and "torn texture" above the brows (photo-fit hair ghosts on the forehead; the hair/cap thread will cover most of it, but the face build is
judged bald). The MakeHuman face atlas is mirror-symmetric about u=0.5 (checked: eye holes, brows, lids line up), so:
 mirror: atlas-left brow band (x<2048, y 700..1090) := mirrored atlas-right band (clean brow), feathered.
 fore  : forehead above the brows (+ glabella) inpainted to smooth skin (TELEA at 1/4 res), brows protected.
Edits build/TAG_tex_final.png (backup TAG_tex_final_pre_brow.png). Run as POSTPAINT (after export_fit/eyepaint, before apply_fit)."""
import sys, shutil, numpy as np, cv2
W15 = '/home/jade/Documents/vibesong/work/charlie_r1'
TAG = sys.argv[1]; o = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a)
p = f'{W15}/build/{TAG}_tex_final.png'; shutil.copy(p, f'{W15}/build/{TAG}_tex_final_pre_brow.png')
a = cv2.imread(p).astype(np.float32); H, Wd = a.shape[:2]; assert (H, Wd) == (4096, 4096)
fe = lambda m, s: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
if o.get('mirror', '1') == '1':
    f = cv2.flip(a, 1); m = np.zeros((H, Wd), np.float32); m[700:1090, 1300:2040] = 1; m = fe(m, 12)[..., None]
    a = a * (1 - m) + f * m
lum = cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
brow = np.zeros((H, Wd), np.uint8); band = (slice(960, 1140), slice(1600, 2500)); brow[band] = (lum[band] < 95).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(brow); keep = np.zeros_like(brow)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 3000: keep[lab == i] = 1
brow = cv2.dilate(keep, np.ones((25, 25), np.uint8))
print('brow comps kept', int(sum(st[i, cv2.CC_STAT_AREA] > 3000 for i in range(1, n))), 'px', int(keep.sum()))
if o.get('fore', '1') == '1':
    M = np.zeros((H, Wd), np.uint8); M[640:1010, 1330:2770] = 1; M[640:1060, 1985:2111] = 1
    # brow tops: everything above each brow column's top edge minus 14 px
    cols = np.nonzero(keep.any(0))[0]
    for x in cols:
        ys = np.nonzero(keep[:, x])[0]; M[640:max(640, ys.min() - 14), x] = 1
    M[brow > 0] = 0
    s = 4; small = cv2.resize(np.clip(a, 0, 255).astype(np.uint8), (Wd // s, H // s), interpolation=cv2.INTER_AREA)
    hole = cv2.resize(((M > 0) | (brow > 0)).astype(np.uint8), (Wd // s, H // s), interpolation=cv2.INTER_NEAREST)
    hole = cv2.dilate(hole, np.ones((5, 5), np.uint8))
    fill = cv2.inpaint(small, hole, 12, cv2.INPAINT_TELEA); fill = cv2.GaussianBlur(fill, (0, 0), float(o.get("blur", 12)))
    fill = cv2.resize(fill, (Wd, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    w = fe(M, 6) * (1 - fe(brow, 4)); w = np.clip(w, 0, 1)[..., None]
    a = a * (1 - w) + fill * w; print('forehead texels', int(M.sum()))
cv2.imwrite(p, np.rint(a).clip(0, 255).astype(np.uint8)); print('browfix', TAG, 'done')
