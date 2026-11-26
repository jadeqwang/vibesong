import numpy as np
from PIL import Image
COLS = np.array([[200,200,200],[230,80,80],[80,160,230],[240,200,60],[120,200,90],[200,110,220],[90,220,200],[250,140,40],[140,90,40],[60,60,200],[200,60,140],[30,120,60],[160,160,40],[100,40,160],[250,250,250],[0,0,0],[255,0,255],[0,255,255],[128,0,0],[0,128,128]], np.uint8)
def first(lab, occ, axis, high):
    o = np.flip(occ, axis) if high else occ; L = np.flip(lab, axis) if high else lab
    hit = o.any(axis); f = o.argmax(axis); v = np.take_along_axis(L, np.expand_dims(f, axis), axis).squeeze(axis); v[~hit] = 0; return v
def sheet(lab, occ, rgb, out, mix=0.55):
    views = []
    for axis, high, tr in [(0, True, lambda a: a[::-1, ::-1]), (2, True, lambda a: a.T[::-1]), (0, False, lambda a: a[::-1]), (2, False, lambda a: a.T[::-1, ::-1])]:
        L = first(lab, occ, axis, high)
        o = np.flip(occ, axis) if high else occ; c = np.flip(rgb, axis) if high else rgb
        f = o.argmax(axis); C = np.take_along_axis(c, np.expand_dims(np.expand_dims(f, axis), -1), axis).squeeze(axis)
        img = (C * (1 - mix) + COLS[L % len(COLS)] * mix).astype(np.uint8); img[~o.any(axis)] = 255
        views.append(tr(img) if img.ndim == 3 and False else (tr(img.transpose(0, 1, 2)) if axis == 0 else np.transpose(img, (1, 0, 2))[::-1] if high else np.transpose(img, (1, 0, 2))[::-1, ::-1]))
    H = max(v.shape[0] for v in views); W = sum(v.shape[1] for v in views) + 10 * len(views)
    o = np.full((H, W, 3), 255, np.uint8); x = 0
    for v in views: o[:v.shape[0], x:x + v.shape[1]] = v; x += v.shape[1] + 10
    Image.fromarray(o).save(out)
