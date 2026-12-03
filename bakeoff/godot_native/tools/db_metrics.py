# (db) world dE of dance-battle Godot frames (out/<tag>/db, s index) vs the MASTER per db shot. NOTE the master here is the OLD menu battle (other
# shots from s148 on): only shot A (s100-s147, same T1 camera) is a like-for-like world comparison; B-D numbers are informational (layout / look
# drift only). Masks: Godot hero mask (dilated 24 px) + the subtitle bar (rows >= 436). Masters: out/st/master (s <= 160), out/bt/master (s >= 160).
#   .venv/bin/python tools/db_metrics.py <dir> [--frames a,b,..]
import sys, os, collections, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/bakeoff/godot_look/tools'); from imgmetrics import load, de2000, srgb2lab
from scipy.ndimage import binary_dilation
from PIL import Image
a = sys.argv[1:]; D = a[0]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fr = [int(x) for x in a[a.index('--frames') + 1].split(',')] if '--frames' in a else sorted(int(f[1:5]) for f in os.listdir(D) if f.startswith('f') and f.endswith('.png'))
SH = [("A", 100, 148), ("B", 148, 196), ("C1", 196, 245), ("C2", 245, 293), ("D", 293, 357)]
def master(s):
    p = '%s/out/db_w/master540/s%04d.png' % (R, s)
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True); src = '%s/out/%s/master/s%04d.png' % (R, 'st' if s < 160 else 'bt', s)
        Image.open(src).convert('RGB').resize((960, 540), Image.LANCZOS).save(p)
    return load(p)
rows = []
for s in fr:
    G = load(f'{D}/f{s:04d}.png'); E = master(s)
    m = np.asarray(Image.open(f'{D}/m{s:04d}.png').convert('L')) > 127 if os.path.exists(f'{D}/m{s:04d}.png') else np.zeros(G.shape[:2], bool)
    m = binary_dilation(m, iterations=24); m[436:] = True
    d = de2000(srgb2lab(G), srgb2lab(E)); w = ~m
    rows.append((s, next(x[0] for x in SH if x[1] <= s < x[2]), float(d[w].mean())))
by = collections.defaultdict(list)
for r in rows: by[r[1]].append(r[2])
print('world dE vs master per shot (B-D: master = old menu battle, informational):', ' | '.join('%s %.2f' % (k, np.mean(v)) for k, v in by.items()))
