# Local review page: engine | oracle Godot (tj1 join, engine-export world) | NATIVE Godot world, 79.8-86.367 s in context, 540p, with
# the decided join (engine to 81.3667, 4-frame crossfade, 100 % Godot from 81.500). Also stills sheets + metrics table.
#   .venv/bin/python tools/make_page.py <native_tag> <native_tj_tag> <oracle_tag> <version>
import sys, os, json, shutil, subprocess, numpy as np
from PIL import Image, ImageDraw
NT, NTJ, OT, VER = sys.argv[1:5]
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PG = '/home/jade/Documents/vibesong/docs/pages/godot_world_port_local'; MED = PG + '/media'
os.makedirs(MED, exist_ok=True)
SONG = '/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3'
TJ = '/home/jade/Documents/vibesong/bakeoff/turn_join/out'; REF = '/home/jade/Documents/vibesong/bakeoff/godot_look/out/ref/show_all'
F0, F1, J, L = 2394, 2591, 2441, 4          # 79.8 .. 86.3667; join 81.3667, 4 crossfade frames
ld = lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def eng(f): return ld(f'{REF}/f{f - 2442:04d}.png') if f >= 2442 else ld(f'{TJ}/eng/fr/f_{f:05d}.png')
def god(kind, f):
    if f == 2441: return ld(f'{TJ}/j2/show/f0002.png') if kind == 'oracle' else ld(f'{R}/out/{NTJ}/show/f0002.png')
    return ld(f'{R}/out/{OT if kind == "oracle" else NT}/show/f{f - 2442:04d}.png')
def frame(kind, f):
    if kind == 'engine' or f < J: return eng(f)
    a = 1.0 if f >= J + L else (f - J + 1) / (L + 1)
    return god(kind, f) if a >= 1 else eng(f) * (1 - a) + god(kind, f) * a
tmp = f'{R}/out/pagefr'
for kind in ['engine', 'oracle', 'native']:
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    for i, f in enumerate(range(F0, F1)): Image.fromarray(np.clip(frame(kind, f) + 0.5, 0, 255).astype(np.uint8)).save(f'{tmp}/f{i:04d}.png')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{tmp}/f%04d.png', '-ss', '79.8', '-t', f'{(F1 - F0) / 30}', '-i', SONG, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', f'{MED}/{kind}_{VER}.mp4'], check=True)
    print('clip', kind)
shutil.rmtree(tmp, ignore_errors=True)
# stills sheet: engine | oracle Godot | native Godot at 6 times
KS = [6, 30, 54, 78, 102, 126]; S = Image.new('RGB', (1440, len(KS) * 288), (20, 20, 20)); d = ImageDraw.Draw(S)
for r, k in enumerate(KS):
    for c, im in enumerate([ld(f'{REF}/f{k:04d}.png'), ld(f'{R}/out/{OT}/show/f{k:04d}.png'), ld(f'{R}/out/{NT}/show/f{k:04d}.png')]):
        S.paste(Image.fromarray(im.astype(np.uint8)).resize((480, 270)), (c * 480, r * 288 + 18))
    d.text((4, r * 288 + 3), f'{81.4 + k / 30:.2f} s   engine | Godot, engine-export world (oracle) | Godot, NATIVE world', fill=(255, 220, 60))
S.save(f'{MED}/stills_{VER}.jpg', quality=86)
M = {k: json.load(open(f'{R}/out/{t}/clip_metrics_{v}.json'))['summary'] for k, t, v in [('oracle_vs_engine', OT, 'engine'), ('native_vs_engine', NT, 'engine'), ('native_vs_oracle', NT, OT)]}
json.dump(M, open(f'{MED}/metrics_{VER}.json', 'w'), indent=1)
rows = ''.join(f"<tr><td>{k.replace('_', ' ')}</td><td>{m['world_dE']:.2f}</td><td>{m['world_dE_p95']:.2f}</td><td>{m['world_ssim']:.3f}</td><td>{m['full_dE']:.2f}</td><td>{m['full_ssim']:.3f}</td><td>{100 * m['world_px_dE_gt2']:.1f}%</td></tr>" for k, m in M.items())
html = open(f'{R}/tools/page_tmpl.html').read().replace('@VER@', VER).replace('@ROWS@', rows)
open(f'{PG}/index.html', 'w').write(html); print('page', PG + '/index.html')
