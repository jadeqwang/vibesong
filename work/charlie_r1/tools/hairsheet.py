# Opus cover 3 2026-12-05: whole-head (hair + cap) score of Godot renders vs the turnaround drawings.
# python tools/hairsheet.py OUTDIR [OUTDIR2 ...]   (OUTDIR = metric/out/<tag>, rendered with hair/qc_shots.json)
# Per view: whole-head silhouette IoU above the shoulders (y < 650, Astra's hair/score.py convention), cap IoU (drawn cap
# mask from Astra's reference() colour rule vs rendered beige-pixel mask), hair-region LPIPS on a zoomed crop of the
# top 60 % of the head. Writes OUTDIR/hair_scores.json and OUTDIR/hair_sheet.jpg (ref | render[s]).
import sys, json
from pathlib import Path
import numpy as np, cv2
from scipy import ndimage
W = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(W / 'hair'))
REF = W.parents[1] / 'assets/concepts/charlie_turn_r1'
VIEWS = ['head_front', 'head_front_nocap', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r', 'head_high_front']

def ref_masks(name):
    a = cv2.imread(str(REF / f'{name}.png'))[:, :, ::-1].astype(float)
    a = cv2.resize(a, (1024, 1024)) if a.shape[0] != 1024 else a
    r, g, b = a.transpose(2, 0, 1)
    sil = (r - b > 19) | (r < 135); sil = ndimage.binary_fill_holes(sil); sil = ndimage.binary_closing(sil, iterations=1)
    cap = ((r - b > 27) & (r - g > 11) & (r > 80) & ((r - g) / np.maximum(g - b, 1) < 1.35)) & (np.indices(r.shape)[0] < 490)
    return a.astype(np.uint8), sil, cap

def ren_masks(img):
    a = img[:, :, ::-1].astype(float)
    bg = np.median(np.concatenate([a[:8].reshape(-1, 3), a[:, :8].reshape(-1, 3)]), 0)
    sil = np.abs(a - bg).max(2) > 12; sil = ndimage.binary_fill_holes(ndimage.binary_opening(sil, iterations=1))
    r, g, b = a.transpose(2, 0, 1)
    cap = (r - b > 27) & (r - g > 6) & (r > 80) & (np.indices(r.shape)[0] < 490) & (r + g + b > 330)
    return sil, cap

def lp():
    import lpips, torch
    m = lpips.LPIPS(net='alex', verbose=False)
    def f(x, y):
        t = lambda im: torch.tensor(im).permute(2, 0, 1)[None].float() / 127.5 - 1
        with torch.no_grad(): return float(m(t(x), t(y)))
    return f

def main(dirs):
    L = lp(); rows = []; allres = {}
    for d in dirs:
        d = Path(d); res = {}
        for v in VIEWS:
            p = d / f'{v}.png'
            if not p.exists(): continue
            img = cv2.imread(str(p)); a, rs, rc = ref_masks(v); s, c = ren_masks(img)
            iou = float((s & rs)[:650].sum() / max((s | rs)[:650].sum(), 1))
            ys = np.where(rs.any(1))[0]; xs = np.where(rs[:650].any(0))[0]
            y0, y1 = ys[0], ys[0] + int(.55 * (650 - ys[0])); x0, x1 = xs[0], xs[-1]
            crop = lambda im: cv2.resize(np.ascontiguousarray(im[y0:y1, x0:x1]), (384, 256))
            res[v] = dict(head_iou=iou, hair_lpips=L(crop(a), crop(img[:, :, ::-1])))
            if 'nocap' not in v: res[v]['cap_iou'] = float((c & rc).sum() / max((c | rc).sum(), 1))
        json.dump(res, open(d / 'hair_scores.json', 'w'), indent=1); allres[d.name] = res
    for v in VIEWS:
        ims = [];
        if not (REF / f'{v}.png').exists(): continue
        a = ref_masks(v)[0]; ims.append(cv2.resize(a[:700, 100:924, ::-1], (412, 350)))
        for d in dirs:
            p = Path(d) / f'{v}.png'
            ims.append(cv2.resize(cv2.imread(str(p))[:700, 100:924], (412, 350)) if p.exists() else np.zeros((350, 412, 3), np.uint8))
        rows.append(np.hstack(ims))
    cv2.imwrite(str(Path(dirs[-1]) / 'hair_sheet.jpg'), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    for k, res in allres.items():
        print(k, ' '.join(f"{v.replace('head_', '')}: iou {r['head_iou']:.3f} cap {r.get('cap_iou', float('nan')):.2f} lp {r['hair_lpips']:.3f}" for v, r in res.items()))

if __name__ == '__main__':
    main(sys.argv[1:])
