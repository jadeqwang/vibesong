"""Fast CPU metrics for a hair npz: protrusion area / centroid per view (same rule as measure.py, 3D raster only),
profile top curves, and a dark-hair preview strip with the v5 painting above."""
import sys, json; sys.path.insert(0, '.'); from lib3d import *
from scipy import ndimage
hp = sys.argv[1]; img = sys.argv[2] if len(sys.argv) > 2 else None
h = np.load(hp); g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); keep = BV[BF][:, :, 1].min(1) > 1.25
res = {}; tiles = []
for v in VIEWS + ['head_profile_r']:
    if v in res: continue
    c = cams.cam(v); k = c.res / c.S * c.s; L = LM[v]; H = L['chin'] - L['top']
    head = raster([(BV, BF[keep], 1)], v) > 0
    shell = cv2.dilate(head.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(.033 * k) + 1,) * 2)) > 0
    lab3 = raster([(BV, BF[keep], 1), (h['V'], h['F'], 2)], v); hm = lab3 == 2; hm[L['chin']:] = False
    pr = hm & ~shell; lab, n = ndimage.label(pr)
    s = ndimage.sum(pr, lab, range(1, n + 1)); big = lab == (np.argmax(s) + 1); yy, xx = np.nonzero(big)
    res[v] = dict(area=round(float(big.sum()) / H / H, 4), c=round((L['chin'] - yy.mean()) / H, 3), top=round((L['chin'] - np.nonzero(hm)[0].min()) / H, 3))
print(json.dumps(res))
if img:
    tl = []
    for v in ['head_front', 'head_high_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r', 'head_back']:
        hc = np.tile([40, 38, 36.], (len(h['F']), 1))
        parts = [(BV, BF[keep], np.tile([150, 175, 215.], (keep.sum(), 1))), (h['V'], h['F'], hc)]
        im = raster_col(parts, v)
        a = cv2.resize(cv2.imread(f'{V5}/{v}.png'), (1024, 1280))
        tl.append(np.vstack([cv2.resize(a[60:900, 100:924], (330, 336)), cv2.resize(im[60:900, 100:924], (330, 336))]))
    cv2.imwrite(img, np.hstack(tl))
