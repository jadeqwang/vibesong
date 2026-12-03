# Still parity for the act3.drop port (engine/checkpoints/native_drop_a1.md): Godot stills out/<tag>/show/f%04d.png (k = frame index in
# bakeoff/drop_oracle/world, t = 86.4 + k/30) vs the engine refs bakeoff/drop_oracle/out/eng_a1/t%.3f.png (--mblur 8), and optionally vs
# another Godot tag. World-only = hero mask (m%04d, r10 voxel heroes + Godot cast) dilated 24 px, union of both sides' masks.
#   .venv/bin/python tools/drop_metrics.py <tag> [vs_tag] [--frames 0,6,12] [--sheet out.jpg]
import sys, os, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/bakeoff/godot_look/tools'); from imgmetrics import load, srgb2lab, de2000, ssim
from scipy.ndimage import binary_dilation
from PIL import Image
a = sys.argv[1:]; TAG = a[0]; VS = a[1] if len(a) > 1 and not a[1].startswith('--') else None
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REF = a[a.index('--ref') + 1] if '--ref' in a else '/home/jade/Documents/vibesong/bakeoff/drop_oracle/out/eng_a1'   # (a2) --ref dir --t0 88.0667 for world_a2 stills
T0 = float(a[a.index('--t0') + 1]) if '--t0' in a else 86.4
fr = [int(x) for x in a[a.index('--frames') + 1].split(',')] if '--frames' in a else sorted(int(f[1:5]) for f in os.listdir(f'{R}/out/{TAG}/show') if f.startswith('f'))
def mask(tag, k):
    p = f'{R}/out/{tag}/show/m{k:04d}.png'; return np.asarray(Image.open(p).convert('L')) > 127 if os.path.exists(p) else None
rows = []; tiles = []
for k in fr:
    t = T0 + k / 30; G = load(f'{R}/out/{TAG}/show/f{k:04d}.png')
    E = load(f'{R}/out/{VS}/show/f{k:04d}.png') if VS else load(f'{REF}/t{t:.3f}.png')
    hm = mask(TAG, k); hm2 = mask(VS, k) if VS else None
    if hm2 is not None: hm = hm | hm2
    w = ~binary_dilation(hm, iterations=24) if hm is not None else np.ones(G.shape[:2], bool)
    d = de2000(srgb2lab(G), srgb2lab(E))
    r = {'k': k, 't': round(t, 3), 'w_dE': float(d[w].mean()), 'w_dE_p95': float(np.percentile(d[w], 95)), 'dE': float(d.mean()), 'ssim': float(ssim(G, E)), 'w_px_gt2': float((d[w] > 2).mean()), 'world_frac': float(w.mean())}
    rows.append(r); tiles.append((G, E, d))
    print(f"k{k:3d} t {r['t']}: world dE {r['w_dE']:.3f} (p95 {r['w_dE_p95']:.2f}, px>2 {100*r['w_px_gt2']:.1f}%, world {100*r['world_frac']:.0f}% of frame) | full dE {r['dE']:.3f} SSIM {r['ssim']:.3f}")
mean = {k: float(np.mean([r[k] for r in rows])) for k in ['w_dE', 'w_dE_p95', 'dE', 'ssim', 'w_px_gt2']}
print(TAG, 'vs', VS or 'engine', 'MEAN', json.dumps({k: round(v, 4) for k, v in mean.items()}))
json.dump({'rows': rows, 'mean': mean}, open(f'{R}/out/{TAG}/drop_metrics_{VS or "engine"}.json', 'w'), indent=1)
if '--sheet' in a:
    S = Image.new('RGB', (1440, 270 * len(tiles)))
    for i, (G, E, d) in enumerate(tiles):
        for j, X in enumerate([E, G]): S.paste(Image.fromarray((X * 255).astype(np.uint8)).resize((480, 270)), (j * 480, i * 270))
        S.paste(Image.fromarray((np.clip(d / 10, 0, 1) * 255).astype(np.uint8)).convert('RGB').resize((480, 270)), (960, i * 270))
    S.save(a[a.index('--sheet') + 1])
