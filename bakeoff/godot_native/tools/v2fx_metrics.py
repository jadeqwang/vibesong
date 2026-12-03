"""(v2fx) FX-region still parity for verse 2 (adapted from tools/dropfx_metrics.py): Godot stills WITH the FX (tag) vs the SAME render
with --fx_src off (tag_off), both vs the master frames out/v2/master/f%04d.png (f(n) = 94.2 + (n - 1) / 30); export frame i <-> t = T0 + i / 30
(--t0 94.2333 world_v2a, 101.0 world_v2b).
FX region = pixels where tag and tag_off differ (> 6/255 in any channel), dilated 4 px. dE2000 there: with FX vs master and without
FX vs master (how much of the master's FX the port reproduces) + the master's own FX-like energy is not separable, so read both.
usage: .venv/bin/python tools/v2fx_metrics.py <tag> <tag_off> --t0 94.2333 [--frames 4,13] [--sheet out.jpg]"""
import sys, os, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/bakeoff/godot_look/tools'); from imgmetrics import load, srgb2lab, de2000
from scipy.ndimage import binary_dilation
from PIL import Image, ImageDraw
a = sys.argv[1:]; TAG, OFF = a[0], a[1]
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = a[a.index('--ref') + 1] if '--ref' in a else f'{R}/out/v2/master'
T0 = float(a[a.index('--t0') + 1])
fr = [int(x) for x in a[a.index('--frames') + 1].split(',')] if '--frames' in a else sorted(int(f[1:5]) for f in os.listdir(f'{R}/out/{TAG}/show') if f.startswith('f'))
rows, tiles = [], []
for k in fr:
    t = T0 + k / 30; n = round((t - 94.2) * 30) + 1; G = load(f'{R}/out/{TAG}/show/f{k:04d}.png'); O = load(f'{R}/out/{OFF}/show/f{k:04d}.png'); E = load(f'{REF}/f{n:04d}.png')
    if E.shape != G.shape: from PIL import Image as _I; E = np.asarray(_I.open(f'{REF}/f{n:04d}.png').convert('RGB').resize((G.shape[1], G.shape[0]), _I.LANCZOS), dtype=np.float64) / 255.0
    fx = binary_dilation(np.abs(G - O).max(axis=2) > 6 / 255, iterations=4)
    mg, mo = f'{R}/out/{TAG}/show/m{k:04d}.png', f'{R}/out/{OFF}/show/m{k:04d}.png'
    if '--hero_excl' in a and os.path.exists(mg) and os.path.exists(mo):   # the two renders' heroes differ (cast rebuilt between runs): drop pixels where the hero masks differ
        fx &= ~binary_dilation(np.abs(load(mg) - load(mo)).max(axis=2) > 0.25, iterations=6)
    dG = de2000(srgb2lab(G), srgb2lab(E)); dO = de2000(srgb2lab(O), srgb2lab(E))
    r = {'k': k, 't': round(t, 3), 'fx_frac': float(fx.mean()), 'fx_dE': float(dG[fx].mean()) if fx.any() else None, 'nofx_dE': float(dO[fx].mean()) if fx.any() else None,
         'full_dE': float(dG.mean()), 'full_dE_nofx': float(dO.mean())}
    rows.append(r); tiles.append((E, G, fx))
    print(f"k{k:3d} t {r['t']:.3f}: FX {100 * r['fx_frac']:.2f}% of frame | FX-region dE with FX {r['fx_dE'] if r['fx_dE'] is None else round(r['fx_dE'], 2)} vs without {r['nofx_dE'] if r['nofx_dE'] is None else round(r['nofx_dE'], 2)} | full dE {r['full_dE']:.2f} (no FX {r['full_dE_nofx']:.2f})")
json.dump(rows, open(f'{R}/out/{TAG}/v2fx_metrics.json', 'w'), indent=1)
if '--sheet' in a:
    W = 640; H = 360; S = Image.new('RGB', (W * 3, H * len(tiles)), 'black'); d = ImageDraw.Draw(S)
    for i, (E, G, fx) in enumerate(tiles):
        im = lambda x: Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).resize((W, H))
        ov = G.copy(); ov[fx] = ov[fx] * 0.4 + np.array([1.0, 0.1, 0.8]) * 0.6
        for j, x in enumerate([E, G, ov]): S.paste(im(x), (j * W, i * H))
        d.text((6, i * H + 4), f"k{rows[i]['k']} t {rows[i]['t']:.3f}  master | godot | FX region", fill='white')
    S.save(a[a.index('--sheet') + 1], quality=88)
