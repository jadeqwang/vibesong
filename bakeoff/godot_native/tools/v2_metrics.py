# (v2) world dE of verse-2 Godot frames vs the MASTER (engine/out/master/full_v4.8b, out/w_v2_master/t%.3f.png = 960x540 of
# out/v2/master f(k+1), t = 94.2 + k/30) per shot. Masked: the Godot hero mask (m%04d, dilated 24 px) + the burned-in overlays of the
# master (lyric subtitle bar: rows >= 436; the 绽 type overlay until 100.6: x 540-800, y 20-290). CIEDE2000 mean / p95, SSIM (world).
#   .venv/bin/python tools/v2_metrics.py <dir with f%04d.png + m%04d.png (verse-2 index k)> [--frames 3,30,..] [--sheet out.jpg]
import sys, os, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/bakeoff/godot_look/tools'); from imgmetrics import load, de2000, srgb2lab
from scipy.ndimage import binary_dilation
from PIL import Image
a = sys.argv[1:]; D = a[0]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REF = R + '/out/w_v2_master'
OFF = int(a[a.index('--off') + 1]) if '--off' in a else 0   # export frame index -> verse-2 index (world_v2a 1, world_v2b 204)
fr = [int(x) for x in a[a.index('--frames') + 1].split(',')] if '--frames' in a else sorted(int(f[1:5]) for f in os.listdir(D) if f.startswith('f'))
SH = [("C1", 94.2, 96.659), ("C2", 96.659, 98.292), ("C3", 98.292, 100.735), ("C4", 100.735, 101.0), ("F", 101.0, 101.9667), ("B1", 101.9667, 102.768), ("B2", 102.768, 103.581), ("FP", 103.581, 104.803), ("K", 104.803, 107.3)]
rows = []; tiles = []
for k in fr:
    t = 94.2 + (k + OFF) / 30; G = load(f'{D}/f{k:04d}.png'); E = load(f'{REF}/t{t:.3f}.png')
    m = np.asarray(Image.open(f'{D}/m{k:04d}.png').convert('L')) > 127 if os.path.exists(f'{D}/m{k:04d}.png') else np.zeros(G.shape[:2], bool)
    m = binary_dilation(m, iterations=24); m[436:] = True
    if t < 100.6: m[20:290, 540:800] = True
    d = de2000(srgb2lab(G), srgb2lab(E)); w = ~m
    sh = next(x[0] for x in SH if x[1] - 1e-6 <= t < x[2] - 1e-6)
    rows.append((k, t, sh, float(d[w].mean()), float(np.percentile(d[w], 95)), float(d.mean())))
    if '--sheet' in a: tiles.append((np.concatenate([G, E], 1) * 255).clip(0, 255).astype(np.uint8))
for r in rows: print('k %3d t %.3f %-3s world dE %.2f p95 %.1f | full %.2f' % r)
import collections; by = collections.defaultdict(list)
for r in rows: by[r[2]].append(r[3])
print('per shot:', ' | '.join('%s %.2f' % (k, np.mean(v)) for k, v in by.items()), '| all %.2f' % np.mean([r[3] for r in rows]))
if tiles: Image.fromarray(np.concatenate(tiles[:12], 0)).resize((960, 270 * min(12, len(tiles)))).save(a[a.index('--sheet') + 1])
