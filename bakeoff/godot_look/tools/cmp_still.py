# side-by-side debug sheet: engine (left) | godot (right) | ΔE map, one row per mode, with metrics
# python cmp_still.py <out.jpg> <engine_png> <godot_png> [<engine_png> <godot_png> ...]
import sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from imgmetrics import load, metrics, demap
from PIL import Image, ImageDraw
out = sys.argv[1]; pairs = list(zip(sys.argv[2::2], sys.argv[3::2])); rows = []
for a, b in pairs:
    A, B = load(a), load(b); m = metrics(A, B); d = demap(A, B)
    dm = Image.fromarray((np.clip(d / 20, 0, 1) * 255).astype(np.uint8)).convert('RGB')
    row = Image.new('RGB', (1440, 270 + 18)); row.paste(Image.open(a).convert('RGB').resize((480, 270)), (0, 18)); row.paste(Image.open(b).convert('RGB').resize((480, 270)), (480, 18)); row.paste(dm.resize((480, 270)), (960, 18))
    ImageDraw.Draw(row).text((4, 3), f"{b.split('/')[-1]}  SSIM {m['ssim']:.3f}  dE {m['dE']:.2f} (p95 {m['dE_p95']:.1f})  hist {m['hist_int']:.3f}  dL {m['dL']:+.1f} da {m['da']:+.1f} db {m['db']:+.1f}  Lstd {m['Lstd_A']:.1f}/{m['Lstd_B']:.1f}", fill=(255, 255, 0))
    rows.append(row); print(b.split('/')[-1], {k: round(v, 3) for k, v in m.items()})
S = Image.new('RGB', (1440, sum(r.height for r in rows))); y = 0
for r in rows: S.paste(r, (0, y)); y += r.height
S.save(out, quality=90)
