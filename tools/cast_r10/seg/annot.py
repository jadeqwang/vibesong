# annotation views of the body (optional mask removed): front / side / top crops with a 10-voxel grid, labels every 50
import numpy as np, sys
from PIL import Image, ImageDraw
def first(occ, rgb, axis, high):
    o = np.flip(occ, axis) if high else occ; c = np.flip(rgb, axis) if high else rgb
    f = o.argmax(axis); C = np.take_along_axis(c, np.expand_dims(np.expand_dims(f, axis), -1), axis).squeeze(axis).copy(); C[~o.any(axis)] = 230; return C
def gridimg(A, hv, vv, S, title, marks=()):
    # A[r, c]; hv(c) -> data value for column, vv(r) -> data value for row
    im = Image.fromarray(A.astype(np.uint8)).resize((A.shape[1] * S, A.shape[0] * S), Image.NEAREST); d = ImageDraw.Draw(im)
    for c in range(A.shape[1]):
        v = hv(c)
        if v % 10 == 0: d.line([(c * S, 0), (c * S, im.height)], fill=(255, 0, 0) if v % 50 == 0 else (160, 160, 255)); 
        if v % 50 == 0: d.text((c * S + 2, 2), str(v), fill=(255, 0, 0))
    for r in range(A.shape[0]):
        v = vv(r)
        if v % 10 == 0: d.line([(0, r * S), (im.width, r * S)], fill=(255, 0, 0) if v % 50 == 0 else (160, 160, 255))
        if v % 50 == 0: d.text((2, r * S + 2), str(v), fill=(255, 0, 0))
    for (c, r, col) in marks: d.ellipse([c * S - 4, r * S - 4, c * S + 4, r * S + 4], outline=col, width=2)
    d.text((40, 2), title, fill=(0, 0, 0)); return im
def views(occ, rgb, j0, j1, S, out, joints=None):
    NI, NJ, NK = occ.shape; o = occ[:, j0:j1]; c = rgb[:, j0:j1]
    F = first(o, c, 0, True)[::-1, ::-1]   # row = j1-1-j, col = NK-1-k
    Sd = first(o, c, 2, True).transpose(1, 0, 2)[::-1]   # row = j1-1-j, col = i
    J = joints or {}
    mf = [(NK - 1 - p[2], j1 - 1 - p[1], (0, 160, 0)) for p in J.values() if j0 <= p[1] < j1]
    ms = [(p[0], j1 - 1 - p[1], (0, 160, 0)) for p in J.values() if j0 <= p[1] < j1]
    a = gridimg(F, lambda cc: NK - 1 - cc, lambda r: j1 - 1 - r, S, 'FRONT col=k (right=+k on screen left), row=j', mf)
    b = gridimg(Sd, lambda cc: cc, lambda r: j1 - 1 - r, S, 'SIDE col=i (fwd right), row=j', ms)
    W = a.width + b.width + 10; im = Image.new('RGB', (W, max(a.height, b.height)), (255, 255, 255)); im.paste(a, (0, 0)); im.paste(b, (a.width + 10, 0)); im.save(out)
def topslab(occ, rgb, j0, j1, S, out, joints=None):
    o = occ[:, j0:j1]; c = rgb[:, j0:j1]
    T = first(o, c, 1, True)   # [i, k] seen from above
    NI, _, NK = occ.shape
    A = T.transpose(1, 0, 2)    # row = k, col = i
    J = joints or {}
    m = [(p[0], p[2], (0, 160, 0)) for p in J.values() if j0 <= p[1] < j1]
    gridimg(A, lambda cc: cc, lambda r: r, S, f'TOP slab j{j0}-{j1}: col=i (fwd right), row=k (down=+k hero right)', m).save(out)
