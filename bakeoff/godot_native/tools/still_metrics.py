# Still-frame parity: native-world Godot stills vs the oracle-world Godot stills (same look code: isolates the world port) and
# both vs the engine reference frames (bakeoff/godot_look/out/ref/<cam>_all = engine v7 clip decoded). World-only = heroes
# masked (Godot hero mask dilated 24 px, as metrics_run.py).
#   .venv/bin/python tools/still_metrics.py <native_tag> <oracle_tag> [frames 6,30,..] [--cam show] [--sheet out.jpg]
import sys, os, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/bakeoff/godot_look/tools'); from imgmetrics import load, srgb2lab, de2000, ssim
from scipy.ndimage import binary_dilation, gaussian_filter
from PIL import Image, ImageDraw
a = sys.argv[1:]; NT, OT = a[0], a[1]; cam = a[a.index('--cam') + 1] if '--cam' in a else 'show'
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REF = '/home/jade/Documents/vibesong/bakeoff/godot_look/out/ref/%s_all' % cam
frames = [int(x) for x in a[2].split(',')] if len(a) > 2 and not a[2].startswith('--') else sorted(int(f[1:5]) for f in os.listdir(f'{R}/out/{NT}/{cam}') if f.startswith('f'))
def m(A, B, w):
    d = de2000(srgb2lab(A), srgb2lab(B)); return {'dE': float(d.mean()), 'w_dE': float(d[w].mean()), 'w_dE_p95': float(np.percentile(d[w], 95)), 'ssim': ssim(A, B), 'diff_px': float((d[w] > 2).mean())}
rows = []; tiles = []
for k in frames:
    N = load(f'{R}/out/{NT}/{cam}/f{k:04d}.png'); O = load(f'{R}/out/{OT}/{cam}/f{k:04d}.png'); E = load(f'{REF}/f{k:04d}.png')
    mp = f'{R}/out/{NT}/{cam}/m{k:04d}.png'; hm = np.asarray(Image.open(mp).convert('L')) > 127 if os.path.exists(mp) else np.zeros(N.shape[:2], bool)
    w = ~binary_dilation(hm, iterations=24)
    r = {'k': k, 't': round(81.4 + k / 30, 3), 'native_vs_oracle': m(N, O, w), 'native_vs_engine': m(N, E, w), 'oracle_vs_engine': m(O, E, w)}; rows.append(r)
    print(f"k{k:3d} t {r['t']}: native-oracle wdE {r['native_vs_oracle']['w_dE']:.3f} (px>2: {100*r['native_vs_oracle']['diff_px']:.2f}%) | native-engine wdE {r['native_vs_engine']['w_dE']:.3f} | oracle-engine wdE {r['oracle_vs_engine']['w_dE']:.3f}")
    d = de2000(srgb2lab(N), srgb2lab(O)); tiles.append((k, N, O, d))
mean = lambda key, f: float(np.mean([r[key][f] for r in rows]))
summ = {kk: {f: mean(kk, f) for f in ['dE', 'w_dE', 'w_dE_p95', 'ssim', 'diff_px']} for kk in ['native_vs_oracle', 'native_vs_engine', 'oracle_vs_engine']}
print('MEAN', json.dumps(summ))
json.dump({'rows': rows, 'mean': summ}, open(f'{R}/out/{NT}/still_metrics_{cam}.json', 'w'), indent=1)
if '--sheet' in a or True:
    S = Image.new('RGB', (1440, 288 * len(tiles)))
    for i, (k, N, O, d) in enumerate(tiles):
        S.paste(Image.fromarray((O * 255).astype(np.uint8)).resize((480, 270)), (0, i * 288 + 18)); S.paste(Image.fromarray((N * 255).astype(np.uint8)).resize((480, 270)), (480, i * 288 + 18))
        S.paste(Image.fromarray((np.clip(d / 10, 0, 1) * 255).astype(np.uint8)).convert('RGB').resize((480, 270)), (960, i * 288 + 18))
        ImageDraw.Draw(S).text((4, i * 288 + 3), f'k{k} oracle | native | dE (white = 10)', fill=(255, 255, 0))
    S.save(f'{R}/out/{NT}/sheet_{cam}.jpg', quality=85)
