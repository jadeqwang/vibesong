# r5/fc/sil.py TAG [TAG...] : profile nose/lip/chin front-edge probe (from tools/jawprobe.py). Per profile: drawn (cyan) vs model hairless skin (magenta)
# front edge per row over nose tip .. chin; prints IoU of the face masks, mean |offset| px, roughness = mean |2nd diff| of the front edge (model vs drawing).
# -> r5/fc/sil_TAG.jpg (zooms)
import sys, os, json
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/metric')
from r15lib import *
Model.PARTS = ['Body', 'Eyes', 'JadeHair', 'JadeJacket', 'JadeTop', 'Teeth', 'Tongue']
for TAG in sys.argv[1:]:
    D = load(f'{W15}/build/{TAG}_base.npz'); D['Body']['mats'] = np.array(['MH_Skin', 'MH_Face', 'MH_Inner', 'MH_EyeBag']); D['Body']['tri_mat'] = np.zeros(len(D['Body']['tri']), np.int32)
    p = f'{W15}/tmp/_fcsil.npz'; np.savez(p, **{f'{o}/{k}': v for o, d in D.items() for k, v in d.items()}); M = Model(p)
    shots = {s['name']: s for s in json.load(open(f'{W15}/build/{TAG}_shots.json'))}; tiles = []; out = []
    for v in ['head_profile_l', 'head_profile_r']:
        c = shot_to_cam(shots[v]); ref = cv2.imread(f'{R2}/{v}.png'); mr = np.load(f'{W15}/metric/ref/{v}_masks.npz')
        idn, _, _ = M.ids(c, 1024, nohair=True); A = mr['face']; B = np.isin(idn, [1, 2, 6]); sgn = 1 if v.endswith('_l') else -1
        def fe(m):
            e = np.full(1024, np.nan)
            for y in range(1024):
                r = np.nonzero(m[y])[0]
                if len(r): e[y] = r.min() if sgn > 0 else -r.max()
            return e
        ea, eb = fe(A), fe(B); yt = int(np.nanargmin(ea[200:800])) + 200; ys = np.arange(yt - 20, min(1023, yt + 260))
        a_, b_ = ea[ys], eb[ys]; ok = ~np.isnan(a_) & ~np.isnan(b_)
        r2 = lambda e: np.nanmean(np.abs(np.diff(e, 2)))
        iou = (A & B).sum() / max((A | B).sum(), 1)
        s = f'{v} IoU {iou:.4f} | rows {ys[0]}..{ys[-1]} mean|off| {np.abs(a_ - b_)[ok].mean():.2f}px | rough model {r2(b_):.3f} drawing {r2(a_):.3f} | rough nose-lip rows (tip..+120) model {r2(eb[yt:yt+120]):.3f} drawing {r2(ea[yt:yt+120]):.3f}'
        print('FCSIL', TAG, s); out.append(s)
        im = (ref * 0.6).astype(np.uint8)
        for m, col in ((A, (255, 255, 0)), (B, (255, 0, 255))):
            cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(im, cs, -1, col, 1)
        xc = int(abs(ea[yt])); y0 = max(0, yt - 40); x0 = max(0, min(1024 - 260, xc - (40 if sgn > 0 else 220)))
        z = cv2.resize(im[y0:y0 + 260, x0:x0 + 260], (780, 780), interpolation=cv2.INTER_NEAREST); cv2.putText(z, f'{TAG} {v}', (8, 24), 0, 0.7, (255, 255, 255), 2); tiles.append(z)
    cv2.imwrite(f'{W15}/r5/fc/sil_{TAG}.jpg', np.hstack(tiles))
