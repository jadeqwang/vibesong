# Garment silhouette check at the solved body cameras: per view IoU of projected shirt / jeans vs the drawing's class masks
# (pixels the drawing calls skin/hair ignored), plus an overlay sheet.  usage: xmc_fitcheck.py BODY.glb SUIT.npz OUT.jpg [OUT.json]
import sys, json, numpy as np, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/garm'); import xmc_posed as xp
BODY, SUIT, OUT = sys.argv[1:4]
G, GF = xp.body_from_glb(BODY); WB = xp.body_weights_glb(BODY); GP = xp.pose_points(G, WB)
S = np.load(SUIT, allow_pickle=True); X = S['X']; lab = S['lab']; SF = list(S['SF'])
tris = []
for f in SF:
    for k in range(1, len(f) - 1): tris.append((f[0], f[k], f[k + 1]))
T = np.array(tris); WS = xp.garment_weights_anchor(S, WB); XP = xp.pose_points(X, WS)
shirt_c = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)]))
TS = T[lab[T[:, 0]] == shirt_c]; TJ = T[lab[T[:, 0]] != shirt_c]
im, cl = xp.drawing_classes(); res = {}; tiles = []
for v, (x0, x1) in dict(front=(40, 420), q34=(425, 760), side=(770, 1040), back=(1080, 1460)).items():
    gp = xp.proj(GP, v); sp = xp.proj(XP, v)
    mb = xp.raster(gp, GF, im.shape[:2]); ms = xp.raster(sp, TS, im.shape[:2]); mj = xp.raster(sp, TJ, im.shape[:2])
    win = np.zeros(im.shape[:2], bool); win[:, x0:x1] = True
    ign = (cl['skin'] | cl['hair']) & ~(ms | mj)
    r = {}
    for nm, m_, d_ in (('shirt', ms, cl['shirt']), ('jeans', mj, cl['jeans'])):
        a = m_ & win & ~ign; b = d_ & win & ~ign
        r[nm] = dict(iou=round(float((a & b).sum() / max(1, (a | b).sum())), 3), model_px=int(a.sum()), drawn_px=int(b.sum()))
        # width profile difference per 20 px band (model - drawn), signed
        rows = []
        for y in range(0, im.shape[0], 20):
            wa = a[y:y + 20].any(0).sum(); wb = b[y:y + 20].any(0).sum()
            if wa or wb: rows.append((y, int(wa) - int(wb)))
        r[nm]['width_diff_px_by_row'] = rows
    res[v] = r
    ov = im.copy()
    for m_, c in ((mb & ~ms & ~mj, (80, 80, 220)), (ms, (0, 200, 255)), (mj, (200, 60, 0))):
        ov[m_] = (0.5 * ov[m_] + 0.5 * np.array(c)).astype(np.uint8)
    for d_, c in ((cl['shirt'], (0, 120, 0)), (cl['jeans'], (120, 0, 120))):
        cnt, _ = cv2.findContours(d_.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov, cnt, -1, c, 1)
    cv2.putText(ov, f"{v} shirt {r['shirt']['iou']} jeans {r['jeans']['iou']}", (x0 + 5, 20), 0, 0.5, (0, 0, 0), 1)
    tiles.append(ov[:, x0:x1])
cv2.imwrite(OUT, np.hstack(tiles))
if len(sys.argv) > 4: json.dump(res, open(sys.argv[4], 'w'), indent=0)
print('FIT', {v: (r['shirt']['iou'], r['jeans']['iou']) for v, r in res.items()})
