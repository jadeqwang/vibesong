"""Position-balanced judge sheets (xcc). usage: judgesheet.py RDIR_A RDIR_B OUTDIR
Drawing ALWAYS in the middle. Two orders per sheet (A|D|B and B|D|A) -> OUTDIR/{panels,turn}_{1,2}.jpg + key.json."""
import sys, os, json, numpy as np, cv2
A, B, od = sys.argv[1:4]; os.makedirs(od, exist_ok=True)
cam = json.load(open('xcc_cam2.json')); ref = cv2.imread('../../../../assets/concepts/charlie_turn_r1/body_turn.png')
H = 900
def fit(im, h=H): return cv2.resize(im, (int(im.shape[1]*h/im.shape[0]), h), interpolation=cv2.INTER_AREA)
def lab(im, t):
    im = im.copy(); cv2.putText(im, t, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3); return im
def gap(h, w=24): return np.full((h, w, 3), 255, np.uint8)
key = {}
for order, (L, R) in ((1, (A, B)), (2, (B, A))):
    # panels: one row per panel: left | drawing | right
    rows = []
    for r in cam:
        x0, x1 = r['crop']; n = r['shot']['name']
        D = fit(ref[:, x0:x1], 600); l = fit(cv2.imread(f'{L}/{n}.png'), 600); rr = fit(cv2.imread(f'{R}/{n}.png'), 600)
        rows.append(np.concatenate([lab(l, 'LEFT'), gap(600), lab(D, 'DRAWING'), gap(600), lab(rr, 'RIGHT')], 1))
    w = max(x.shape[1] for x in rows); rows = [np.pad(x, ((0, 20), (0, w-x.shape[1]), (0, 0)), constant_values=255) for x in rows]
    p = np.concatenate(rows, 0); cv2.imwrite(f'{od}/panels_{order}.jpg', p, [cv2.IMWRITE_JPEG_QUALITY, 88])
    # turntable: left strip / drawing turnaround / right strip
    strip = lambda d: np.concatenate([fit(cv2.imread(f'{d}/xcc_tt_{y:03d}.png'), 520) for y in range(0, 360, 45)], 1)
    sl, sr = strip(L), strip(R); Dt = fit(ref, 520)
    w = max(sl.shape[1], sr.shape[1], Dt.shape[1])
    pad = lambda x: np.pad(x, ((0, 20), (0, w-x.shape[1]), (0, 0)), constant_values=255)
    t = np.concatenate([pad(lab(sl, 'TOP')), pad(lab(Dt, 'DRAWING')), pad(lab(sr, 'BOTTOM'))], 0)
    cv2.imwrite(f'{od}/turn_{order}.jpg', t, [cv2.IMWRITE_JPEG_QUALITY, 88])
    key[order] = {'left_or_top': L, 'right_or_bottom': R}
json.dump(key, open(f'{od}/key.json', 'w'), indent=1); print(key)
