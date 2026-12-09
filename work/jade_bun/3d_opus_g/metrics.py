"""CPU proxy of measure.py's protrusion numbers (exact hair raster vs dilated skull), no render needed.
usage: metrics.py HAIR.npz [views...]"""
import sys, json, numpy as np, cv2
from lib3d import *
from scipy import ndimage
g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); keep = BV[BF][:, :, 1].min(1) > 1.25
_cache = {}
def prot(V, F, v):
    c = cams.cam(v); k = c.res / c.S * c.s; L = LM[v]; H = L['chin'] - L['top']
    if v not in _cache:
        head = raster([(BV, BF[keep], 1)], v) > 0
        _cache[v] = cv2.dilate(head.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(0.033 * k) + 1,) * 2)) > 0
    shell = _cache[v]
    lab3 = raster([(BV, BF[keep], 1), (V, F, 2)], v); m = lab3 == 2; m[L['chin']:] = False
    ys, xs = np.nonzero(m); pr = m & ~shell; lab, n = ndimage.label(pr)
    s = ndimage.sum(pr, lab, range(1, n + 1)); big = lab == (np.argmax(s) + 1); yy, xx = np.nonzero(big)
    return dict(area=round(float(big.sum()) / H / H, 4), c=round((L['chin'] - yy.mean()) / H, 3), top=int(ys.min()), mask=m)
if __name__ == '__main__':
    h = np.load(sys.argv[1]); views = sys.argv[2:] or ['head_front', 'head_profile_l', 'head_profile_r']
    for v in views:
        r = prot(h['V'], h['F'], v); r.pop('mask'); print(v, r)
