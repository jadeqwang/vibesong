"""Segment a turnaround sheet into classes (xcc). usage: seg.py SRC OUTSTEM
classes: 0 bg 1 skin 2 shirt 3 jeans 4 boots 5 cap 6 hair 7 guitar/strap(other warm, only for guitar sheet)"""
import numpy as np, cv2, sys
from scipy import ndimage as ndi
src = sys.argv[1]; out = sys.argv[2]
im = cv2.imread(src)[:, :, ::-1].astype(np.float32)
H, W, _ = im.shape
border = np.r_[im[:15].reshape(-1, 3), im[:, :15].reshape(-1, 3), im[:, -15:].reshape(-1, 3)]
bg = np.median(border, 0)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
V = im.max(2)/255; mn = im.min(2)/255
S = (V-mn)/np.maximum(V, 1e-3)
d = np.linalg.norm(im - bg, axis=2)
neutral_light = (S < 0.10) & (V > 0.62)          # background + soft floor shadow
fg = (d > 18) & ~neutral_light
fg = ndi.binary_opening(fg, iterations=1)
lab, n = ndi.label(fg); sz = ndi.sum(fg, lab, range(1, n+1))
fg = np.isin(lab, 1 + np.where(sz > 1500)[0])
fg = ndi.binary_closing(fg, iterations=2)
# fill only small holes (keep the gap between the legs)
holes = ndi.binary_fill_holes(fg) & ~fg
hl, hn = ndi.label(holes); hs = ndi.sum(holes, hl, range(1, hn+1))
fg |= np.isin(hl, 1 + np.where(hs < 400)[0])
cls = np.zeros((H, W), np.uint8)
blue = fg & (b > r + 10)
darkn = fg & ~blue & (V < 0.42) & (r - b < 12)
darkw = fg & ~blue & (V < 0.36) & (r - b >= 12)
light = fg & ~blue & ~darkn & ~darkw
cls[blue] = 3; cls[darkn] = 2; cls[darkw] = 6
capc = light & (b/np.maximum(r, 1) > 0.62) & (S < 0.40)
cls[light] = 1; cls[capc] = 5
colsum = fg.sum(0); runs = []; inrun = False
for x in range(W):
    if colsum[x] >= 3 and not inrun: s = x; inrun = True
    if colsum[x] < 3 and inrun: runs.append((s, x)); inrun = False
if inrun: runs.append((s, W))
runs = [q for q in runs if q[1]-q[0] > 60]
info = []
for (x0, x1) in runs:
    sub = cls[:, x0:x1]; f = fg[:, x0:x1]
    ys = np.where(f.any(1))[0]; ytop, ybot = ys.min(), ys.max()
    jy = np.where((sub == 3).sum(1) > 3)[0]
    jtop, jbot = jy.min(), jy.max()
    sy = np.where((sub == 2).sum(1) > 0.25*(x1-x0))[0]
    stop = sy.min() if len(sy) else jtop
    # shirt = the dark-neutral component containing the torso centre; other dark-neutral bits above it = hair
    dl, _ = ndi.label(ndi.binary_closing(sub == 2, iterations=1) & (sub == 2))
    yc = (stop + jtop)//2; row = np.where(sub[yc] == 2)[0]; xc = row[len(row)//2]
    shirt = dl == dl[yc, xc]
    ys2 = np.where(shirt.any(1))[0]; stop = ys2.min()
    head = np.arange(H)[:, None] < stop
    sub[(sub == 5) & ~head] = 1            # pale skin highlights on arms
    sub[(sub == 2) & ~shirt & (np.arange(H)[:, None] < jtop)] = 6
    sub[(sub == 6) & ~head & (np.arange(H)[:, None] < jtop)] = 2   # warm-dark shirt shadows
    low = np.arange(H)[:, None] > jbot - 0.02*(ybot-ytop)
    bootlike = low & np.isin(sub, [1, 2, 5, 6])
    # hands never reach below the knee in A-pose: everything warm/dark under the jeans end is boot
    sub[bootlike & (np.arange(H)[:, None] > jbot - 0.07*(ybot-ytop))] = 4
    cls[:, x0:x1] = sub
    info.append(dict(x0=int(x0), x1=int(x1), ytop=int(ytop), ybot=int(ybot), jeans_top=int(jtop), jeans_bot=int(jbot), shirt_top=int(stop)))
cls[~fg] = 0
pal = np.array([[230, 230, 230], [240, 180, 140], [60, 60, 60], [50, 90, 200], [120, 70, 30], [220, 200, 150], [0, 0, 0]], np.uint8)
cv2.imwrite(out + '.png', np.concatenate([im.astype(np.uint8), pal[cls]], 0)[:, :, ::-1])
np.savez_compressed(out + '.npz', cls=cls, fg=fg, panels=np.array(runs))
import json; json.dump(info, open(out + '.json', 'w'), indent=1); print(json.dumps(info))
