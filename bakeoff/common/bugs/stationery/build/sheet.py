"""Contact sheet of the final renders: .venv/bin/python sheet.py [render_dir] -> <render_dir>/../stationery_sheet.jpg"""
import os, sys, subprocess
from PIL import Image, ImageDraw
ST = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ST, 'out', 'render')
W = 960; H = 540
def im(n, w=W, h=H):
    p = os.path.join(R, n)
    return Image.open(p).convert('RGB').resize((w, h)) if os.path.exists(p) else Image.new('RGB', (w, h), (60, 60, 60))
rows = []
rows.append([im('lineup_friend_front.png'), im('lineup_friend_34.png')])
rows.append([im('lineup_drawer_front.png'), im('lineup_drawer_34.png')])
rows.append([im('close_%s.png' % n, W, H) for n in ('pin', 'clip')])
rows.append([im('close_%s.png' % n, W, H) for n in ('nib', 'link')])
rows.append([im('close_bulb.png'), Image.new('RGB', (W, H), (235, 230, 220))])
# turntable frames
tt = os.path.join(R, 'turntable_lineup.mp4')
if os.path.exists(tt):
    for k, t in enumerate((0.0, 1.0, 2.0, 3.0)):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(t), '-i', tt, '-frames:v', '1', os.path.join(R, '_tt%d.png' % k)])
    rows.append([Image.open(os.path.join(R, '_tt%d.png' % k)).convert('RGB').resize((W // 2, H // 2)) for k in range(4)])
for n in ('clip', 'nib'):
    rows.append([im('dance_%s_%02d.png' % (n, k), W // 2, H // 2) for k in range(0, 10, 2)][:4])
sw = 2 * W; sh = sum(max(i.size[1] for i in r) for r in rows)
S = Image.new('RGB', (sw, sh), (245, 240, 230)); y = 0
for r in rows:
    x = 0
    for i in r: S.paste(i, (x, y)); x += i.size[0]
    y += max(i.size[1] for i in r)
out = os.path.join(os.path.dirname(R), 'stationery_sheet.jpg'); S.save(out, quality=85); print(out, S.size)
