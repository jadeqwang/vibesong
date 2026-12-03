# act3 smooth cast: master-vs-smooth compare sheets (master = engine/out/master/full_v4.8b_1080p.mp4, the only valid hero reference after
# 86.385) for Godot stills of a drop export.
#   .venv/bin/python tools/cast_cmp.py <stills dir (…/show)> <export t0> <k1,k2,..> <out dir> [label]
# Each sheet: master frame (left) | Godot still (right), 960 px wide each, with the song time; plus one contact sheet of all frames.
import sys, os, subprocess
from PIL import Image, ImageDraw
MASTER = '/home/jade/Documents/vibesong/engine/out/master/full_v4.8b_1080p.mp4'
sd, t0, ks, od = sys.argv[1], float(sys.argv[2]), [int(k) for k in sys.argv[3].split(',')], sys.argv[4]; lab = sys.argv[5] if len(sys.argv) > 5 else 'smooth'
os.makedirs(od, exist_ok=True); W = 960; rows = []
for k in ks:
    t = t0 + k / 30; fr = int(round(t * 30)); mp = f'{od}/master_{fr}.png'
    if not os.path.exists(mp):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', MASTER, '-vf', f'select=eq(n\\,{fr})', '-vframes', '1', mp], check=True)
    a = Image.open(mp).convert('RGB'); b = Image.open(f'{sd}/f{k:04d}.png').convert('RGB')
    a = a.resize((W, int(a.height * W / a.width))); b = b.resize((W, int(b.height * W / b.width)))
    im = Image.new('RGB', (2 * W, max(a.height, b.height)), 'black'); im.paste(a, (0, 0)); im.paste(b, (W, 0))
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 2 * W, 22], fill='black')
    d.text((6, 4), f'master v4.8b  t {t:.3f} (frame {fr})', fill='white'); d.text((W + 6, 4), f'godot {lab}  k{k}', fill='white')
    im.save(f'{od}/c{k:04d}.png'); rows.append(im)
sh = Image.new('RGB', (2 * W // 2, sum(r.height // 2 for r in rows)), 'black'); y = 0
for r in rows: sh.paste(r.resize((r.width // 2, r.height // 2)), (0, y)); y += r.height // 2
sh.save(f'{od}/sheet.png'); print('cmp', od, len(rows))
