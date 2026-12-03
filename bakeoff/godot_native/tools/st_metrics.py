# (st) world dE of stage-window Godot frames vs the MASTER (bakeoff/godot_native/out/st/master/s%04d.png, 1080p -> 960x540; s = round(t*30) -
# 3214) per shot (v2_metrics.py style). Masked: the Godot hero mask (m%04d, dilated 24 px) + the master's burned-in 2D overlays: the lyric
# subtitle bar (rows >= 436), 舞台 type strokes (s79-s99: x < 300 or x > 780, y < 180), the typing box (s123-s141: x < 390, 340 <= y < 410).
# CIEDE2000 mean / p95 over the unmasked pixels.
#   .venv/bin/python tools/st_metrics.py <dir with f%04d.png + m%04d.png (stage index s)> [--frames 1,2,75,..] [--sheet out.jpg] [--nomask-heroes]
import sys, os, collections, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/bakeoff/godot_look/tools'); from imgmetrics import load, de2000, srgb2lab
from scipy.ndimage import binary_dilation
from PIL import Image
a = sys.argv[1:]; D = a[0]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MD = R + '/out/st/master'
fr = [int(x) for x in a[a.index('--frames') + 1].split(',')] if '--frames' in a else sorted(int(f[1:5]) for f in os.listdir(D) if f.startswith('f') and f.endswith('.png'))
SH = [("v2K", 1, 3), ("band", 75, 100), ("t1", 100, 136), ("face", 136, 160)]
_cache = {}
def master(s):
    p = '%s/../st_w_master/s%04d.png' % (MD, s)
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True); Image.open('%s/s%04d.png' % (MD, s)).convert('RGB').resize((960, 540), Image.LANCZOS).save(p)
    return load(p)
rows = []; tiles = []
for s in fr:
    G = load(f'{D}/f{s:04d}.png'); E = master(s)
    m = np.asarray(Image.open(f'{D}/m{s:04d}.png').convert('L')) > 127 if (os.path.exists(f'{D}/m{s:04d}.png') and '--nomask-heroes' not in a) else np.zeros(G.shape[:2], bool)
    m = binary_dilation(m, iterations=24)
    if s >= 75: m[436:] = True
    if 79 <= s <= 99: m[:180, :300] = True; m[:180, 780:] = True
    if 123 <= s <= 141: m[340:410, :390] = True
    d = de2000(srgb2lab(G), srgb2lab(E)); w = ~m
    sh = next(x[0] for x in SH if x[1] <= s < x[2])
    rows.append((s, 107.1333 + s / 30, sh, float(d[w].mean()), float(np.percentile(d[w], 95)), float(d.mean())))
    if '--sheet' in a: tiles.append((np.concatenate([G, E], 1) * 255).clip(0, 255).astype(np.uint8))
for r in rows: print('s %3d t %.3f %-4s world dE %.2f p95 %.1f | full %.2f' % r)
by = collections.defaultdict(list)
for r in rows: by[r[2]].append(r[3])
print('per shot:', ' | '.join('%s %.2f' % (k, np.mean(v)) for k, v in by.items()), '| all %.2f' % np.mean([r[3] for r in rows]))
if tiles:
    n = min(12, len(tiles)); Image.fromarray(np.concatenate(tiles[:n], 0)).resize((960, 270 * n)).save(a[a.index('--sheet') + 1])
