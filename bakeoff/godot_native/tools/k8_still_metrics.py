# (k8) A1 stills vs the engine references (bakeoff/drop_oracle/out/eng_a1/t%.3f.png, mblur 8): world dE2000 / SSIM with the Godot hero
# mask (m%04d, dilated 24 px) left out, as still_metrics.py. Optional --excl x0,y0,x1,y1[;...] (960x540 px boxes, e.g. the voxel cypress
# pillars drop_r5 culls per frame and the oracle path still draws) also left out of the "world-x" numbers. --sheet out.jpg: engine | each tag | dE.
#   .venv/bin/python tools/k8_still_metrics.py <tag>[,<tag2>..] [frames 0,6,12] [--excl ...] [--sheet out.jpg]
import sys, os, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/bakeoff/godot_look/tools'); from imgmetrics import load, srgb2lab, de2000, ssim
from scipy.ndimage import binary_dilation
from PIL import Image, ImageDraw
a = sys.argv[1:]; tags = a[0].split(','); frames = [int(x) for x in a[1].split(',')] if len(a) > 1 and not a[1].startswith('--') else [0, 6, 12]
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REF = '/home/jade/Documents/vibesong/bakeoff/drop_oracle/out/eng_a1'
ex = np.zeros((540, 960), bool)
if '--excl' in a:
    for b in a[a.index('--excl') + 1].split(';'):
        x0, y0, x1, y1 = [int(v) for v in b.split(',')]; ex[y0:y1, x0:x1] = True
def tagdir(tag): return tag if os.path.isabs(tag) else f'{R}/out/{tag}/show'
rows = {t: [] for t in tags}; tiles = []
for k in frames:
    E = load(f'{REF}/t{86.4 + k / 30:.3f}.png'); row = [E]
    for tag in tags:
        D = tagdir(tag); G = load(f'{D}/f{k:04d}.png'); mp = f'{D}/m{k:04d}.png'
        hm = np.asarray(Image.open(mp).convert('L')) > 127 if os.path.exists(mp) else np.zeros(G.shape[:2], bool)
        w = ~binary_dilation(hm, iterations=24); wx = w & ~ex
        d = de2000(srgb2lab(G), srgb2lab(E))
        r = {'k': k, 'w_dE': float(d[w].mean()), 'w_dE_p95': float(np.percentile(d[w], 95)), 'wx_dE': float(d[wx].mean()), 'ssim': float(ssim(G, E)), 'dE': float(d.mean())}
        rows[tag].append(r); row += [G, d]
        print(f"{tag:12s} k{k:2d} t {86.4 + k / 30:.3f}: world dE {r['w_dE']:.3f} (p95 {r['w_dE_p95']:.2f}) | world-x dE {r['wx_dE']:.3f} | full dE {r['dE']:.3f} | SSIM {r['ssim']:.3f}")
    tiles.append((k, row))
for tag in tags:
    m = {f: float(np.mean([r[f] for r in rows[tag]])) for f in ['w_dE', 'w_dE_p95', 'wx_dE', 'dE', 'ssim']}
    print(f'MEAN {tag:12s}', json.dumps({k: round(v, 3) for k, v in m.items()}))
if '--sheet' in a:
    n = 1 + 2 * len(tags); S = Image.new('RGB', (480 * n, 288 * len(tiles)))
    for i, (k, row) in enumerate(tiles):
        for j, im in enumerate(row):
            arr = (np.clip(im / 10, 0, 1) * 255).astype(np.uint8) if im.ndim == 2 else (np.clip(im, 0, 1) * 255).astype(np.uint8)
            S.paste(Image.fromarray(arr).convert('RGB').resize((480, 270)), (480 * j, i * 288 + 18))
        ImageDraw.Draw(S).text((4, i * 288 + 3), f'k{k}  engine | ' + ' | '.join(f'{t} | dE(white=10)' for t in tags), fill=(255, 255, 0))
    S.save(a[a.index('--sheet') + 1], quality=85)
