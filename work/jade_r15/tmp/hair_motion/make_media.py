# Videos (beauty frames + per-frame dot-visibility label) and the contact sheet.
# usage: make_media.py videos RUN_DIR [...]   |   make_media.py sheet OUT.jpg
import sys, os, glob, json, subprocess, shutil, numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT = None
for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']:
    if os.path.exists(f): FONT = f
def font(s): return ImageFont.truetype(FONT, s) if FONT else ImageFont.load_default()
def label(im, txt, s=20, xy=(10, 8)):
    d = ImageDraw.Draw(im); f = font(s); x, y = xy
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): d.text((x + dx, y + dy), txt, font=f, fill=(255, 255, 255))
    d.text(xy, txt, font=f, fill=(20, 20, 20))
def vis(d, cam):
    v = json.load(open(os.path.join(d, 'visibility.json')))[cam]
    return {r[0]: r for r in v['per_frame']}
def videos(dirs):
    os.makedirs('clips', exist_ok=True)
    for d in dirs:
        tag = os.path.basename(d.rstrip('/'))
        for cam in ('back', 'q34'):
            V = vis(d, cam); tmp = f'/tmp/claude-1000/s/277803574728/scratchpad/v_{tag}_{cam}'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
            for i, f in enumerate(sorted(glob.glob(f'{d}/{cam}/beauty/f*.png'))):
                im = Image.open(f).convert('RGB'); n = int(os.path.basename(f)[1:5]); r = V.get(n)
                t = f"{tag.replace('_on', ' springs ON').replace('_off', ' springs OFF')} | {'behind' if cam == 'back' else '3/4 back'} | aj12"
                label(im, t, 20)
                label(im, ('blue circle visible: --' if r is None or r[1] is None else f'blue circle visible: {r[1]:.0f}%'), 20, (10, 34))
                im.save(f'{tmp}/{i:04d}.png')
            out = f'clips/{tag}_{cam}.mp4'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{tmp}/%04d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', out], check=True)
            shutil.rmtree(tmp); print(out)
def tile(d, cam, n, w=300, h=420):
    im = Image.open(f'{d}/{cam}/beauty/f{n:04d}.png').convert('RGB'); W, H = im.size
    # crop around the figure (non-background columns)
    a = np.asarray(im).astype(int); fg = (np.abs(a - a[5, 5]).sum(-1) > 30); cols = np.nonzero(fg.any(0))[0]
    cx = int(np.median(cols)) if len(cols) else W // 2; x0 = max(0, min(W - 380, cx - 190))
    return im.crop((x0, 0, x0 + 380, 540)).resize((w, h))
def sheet(out, clips=('run', 'spin', 'dance'), extra=()):
    rows = []
    for c in list(clips) + list(extra):
        for cam in ('back', 'q34'):
            d = f'out/{c}_on'
            if not os.path.isdir(f'{d}/{cam}'): continue
            V = vis(d, cam); fr = sorted(V); ok = [k for k in fr if V[k][1] is not None]
            best = max(ok, key=lambda k: V[k][1]); med = sorted(ok, key=lambda k: V[k][1])[len(ok) // 2]
            picks = sorted(set([fr[len(fr) // 6], med, best, fr[len(fr) // 2], fr[5 * len(fr) // 6]]))[:5]
            while len(picks) < 5: picks.append(fr[-1])
            ts = []
            for k in picks:
                t = tile(d, cam, k); r = V[k][1]; label(t, f"t={k/30:.1f}s  {'--' if r is None else f'{r:.0f}%'}" + ('  MAX' if k == best else ''), 17)
                ts.append(t)
            off = f'out/{c}_off'
            if os.path.isdir(f'{off}/{cam}') and not c.endswith(('j1b', 'j1c')):
                Vo = vis(off, cam); t = tile(off, cam, best); r = Vo.get(best, [0, None])[1]; label(t, f"OFF t={best/30:.1f}s {'--' if r is None else f'{r:.0f}%'}", 17); ts.append(t)
            rows.append((f"{c} {'behind' if cam == 'back' else '3/4 back'}", ts))
    W = 300; H = 420; LW = 150
    S = Image.new('RGB', (LW + 6 * W, H * len(rows)), (255, 255, 255))
    for i, (lab, ts) in enumerate(rows):
        for j, t in enumerate(ts): S.paste(t, (LW + j * W, i * H))
        label(S, lab, 18, (8, i * H + H // 2 - 10))
    S.save(out, quality=88); print(out, S.size)
if sys.argv[1] == 'videos': videos(sys.argv[2:])
else: sheet(sys.argv[2], extra=[a for a in sys.argv[3:]])
