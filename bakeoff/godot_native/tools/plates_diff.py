# HUD-shatter plate parity (native builders/act3/plates_ui.gd vs engine turn_ui.js).
#   state:  plates_diff.py state <native_state.json>            tile matrices / opacity / crack / visible vs data/turn_plates/engine_shards.json
#   pixels: plates_diff.py px <native_dir> <frames 0,6,12> [--bg <frame dir with f%04d.png>] [--sheet out.jpg]
#     overlay rgba p%04d.png vs oracle world/ui/u%04d.png (engine make3D overlay, same premultiplied format); both composited
#     over the same background frame (col = ui.rgb + bg*(1-a)) -> dE2000 + SSIM over the plate region (union coverage bbox).
import sys, os, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/bakeoff/godot_look/tools'); from imgmetrics import srgb2lab, de2000, ssim
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); a = sys.argv[1:]
UI = '/home/jade/Documents/vibesong/bakeoff/godot_look/world/ui'
if a[0] == 'state':
    E = json.load(open(f'{R}/data/turn_plates/engine_shards.json'))['frames']; N = {f['k']: f for f in json.load(open(a[1]))['frames']}
    worst = 0
    for e in E:
        if e.get('none'): print(e['k'], 'engine: no shards'); continue
        n = N[e['k']]; me = np.array(e['m']).reshape(-1, 16); mn = np.array(n['m']).reshape(-1, 16)
        err = np.abs(me - mn).max(); worst = max(worst, err)
        print(f"k{e['k']:2d} t {e['t']:.3f} vis {e['visible']}/{n['visible']} op {e['uOpacity']:.6f}/{n['uOpacity']:.6f} crack {e['uCrack']:.3f}/{n['uCrack']:.3f} tiles {len(me)}/{len(mn)} max m err {err:.2e}")
    print('WORST matrix err (design px)', worst); sys.exit()
nd, ks = a[1], [int(x) for x in a[2].split(',')]; bg = a[a.index('--bg') + 1] if '--bg' in a else None
ld = lambda p: np.asarray(Image.open(p).convert('RGBA')).astype(np.float64) / 255
rows = []; tiles = []
for k in ks:
    U = ld(f'{UI}/u{k:04d}.png') if os.path.exists(f'{UI}/u{k:04d}.png') else np.zeros((540, 960, 4)); P = ld(f'{nd}/p{k:04d}.png')
    B = np.asarray(Image.open(f'{bg}/f{k:04d}.png').convert('RGB')).astype(np.float64) / 255 if bg else np.full((540, 960, 3), 0.5)
    cu = U[..., :3] + B * (1 - U[..., 3:]); cn = P[..., :3] + B * (1 - P[..., 3:])
    cov = (U[..., 3] > 2 / 255) | (P[..., 3] > 2 / 255)
    if not cov.any(): print(f'k{k}: no plate coverage in either'); continue
    ys, xs = np.where(cov); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    d = de2000(srgb2lab(cu), srgb2lab(cn)); s = ssim(cu[y0:y1, x0:x1], cn[y0:y1, x0:x1])
    r = {'k': k, 't': round(81.4 + k / 30, 4), 'bbox': [int(x0), int(y0), int(x1), int(y1)], 'cov_px_engine': int((U[..., 3] > 2 / 255).sum()), 'cov_px_native': int((P[..., 3] > 2 / 255).sum()),
         'dE_cov': float(d[cov].mean()), 'dE_cov_p95': float(np.percentile(d[cov], 95)), 'dE_bbox': float(d[y0:y1, x0:x1].mean()), 'ssim_bbox': float(s),
         'px_dE_gt2': float((d[cov] > 2).mean()), 'rgba_mae': float(np.abs(U - P).mean() * 255), 'rgba_max': float(np.abs(U - P).max() * 255)}
    rows.append(r); print(json.dumps(r)); tiles.append((k, cu, cn, d))
if rows:
    print('MEAN', json.dumps({f: float(np.mean([r[f] for r in rows])) for f in ['dE_cov', 'dE_cov_p95', 'dE_bbox', 'ssim_bbox', 'px_dE_gt2', 'rgba_mae']}))
    json.dump(rows, open(f'{nd}/plates_metrics.json', 'w'), indent=1)
    sh = a[a.index('--sheet') + 1] if '--sheet' in a else f'{nd}/plates_sheet.jpg'
    S = Image.new('RGB', (1440, 288 * len(tiles)))
    for i, (k, cu, cn, d) in enumerate(tiles):
        for j, im in enumerate([cu, cn, np.repeat(np.clip(d / 10, 0, 1)[..., None], 3, 2)]):
            S.paste(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).resize((480, 270)), (480 * j, i * 288 + 18))
        ImageDraw.Draw(S).text((4, i * 288 + 3), f'k{k} t {81.4 + k / 30:.3f}  engine plates | native plates | dE (white = 10)', fill=(255, 255, 0))
    S.save(sh, quality=88); print('sheet', sh)
