# Local review page, version 2+: keeps the earlier versions' clips on the page and adds a new native-world clip next to them.
# Reuses make_page.py's join / crossfade (engine to 81.3667, 4-frame crossfade, 100 % Godot from 81.500).
#   .venv/bin/python tools/make_page_v2.py <native_tag> <native_tj_tag> <ver> <prev_ver> <prev_native_tag> <oracle_tag>
# e.g. make_page_v2.py nat2 nat2tj gw2 gw1 nat1 o1   -> media/native_gw2.mp4, stills_gw2.jpg, metrics_gw2.json, index.html
# (engine_<prev>.mp4 / oracle_<prev>.mp4 / native_<prev>.mp4 stay as they are). Metrics: clip_metrics.py <tag> [vs] jsons +
# a PNG-level full-frame dE of the new native clip vs the previous native clip (no encoder noise).
import sys, os, json, shutil, subprocess, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/jade/Documents/vibesong/bakeoff/godot_look/tools'); from imgmetrics import srgb2lab, de2000
NT, NTJ, VER, PV, PNT, OT = sys.argv[1:7]
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PG = '/home/jade/Documents/vibesong/docs/pages/godot_world_port_local'; MED = PG + '/media'
SONG = '/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3'
TJ = '/home/jade/Documents/vibesong/bakeoff/turn_join/out'; REF = '/home/jade/Documents/vibesong/bakeoff/godot_look/out/ref/show_all'
F0, F1, J, L = 2394, 2591, 2441, 4
ld = lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def eng(f): return ld(f'{REF}/f{f - 2442:04d}.png') if f >= 2442 else ld(f'{TJ}/eng/fr/f_{f:05d}.png')
def god(f): return ld(f'{R}/out/{NTJ}/show/f0002.png') if f == 2441 else ld(f'{R}/out/{NT}/show/f{f - 2442:04d}.png')
def frame(f):
    if f < J: return eng(f)
    a = 1.0 if f >= J + L else (f - J + 1) / (L + 1)
    return god(f) if a >= 1 else eng(f) * (1 - a) + god(f) * a
tmp = f'{R}/out/pagefr_{VER}'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
for i, f in enumerate(range(F0, F1)): Image.fromarray(np.clip(frame(f) + 0.5, 0, 255).astype(np.uint8)).save(f'{tmp}/f{i:04d}.png')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{tmp}/f%04d.png', '-ss', '79.8', '-t', f'{(F1 - F0) / 30}', '-i', SONG, '-map', '0:v', '-map', '1:a',
                '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', f'{MED}/native_{VER}.mp4'], check=True)
shutil.rmtree(tmp, ignore_errors=True); print('clip native', VER)
# PNG-level: new native vs previous native, every frame (full frame; chute visible k 0-11) + the join frame
pd = []
for k in range(150):
    d = de2000(srgb2lab(ld(f'{R}/out/{PNT}/show/f{k:04d}.png') / 255), srgb2lab(ld(f'{R}/out/{NT}/show/f{k:04d}.png') / 255)); pd.append((float(d.mean()), float(d.max()), float((d > 2).mean())))
pd = np.array(pd)
jd = de2000(srgb2lab(ld(f'{R}/out/{PNT}tj/show/f0002.png') / 255), srgb2lab(ld(f'{R}/out/{NTJ}/show/f0002.png') / 255)) if os.path.exists(f'{R}/out/{PNT}tj/show/f0002.png') else None
png = {'frames': 150, 'dE_mean': float(pd[:, 0].mean()), 'dE_max_frame_mean': float(pd[:, 0].max()), 'dE_max_px': float(pd[:, 1].max()), 'px_dE_gt2': float(pd[:, 2].mean()),
       'chute_frames_0_11_dE_mean': float(pd[:12, 0].mean()), 'join_frame_dE_mean': None if jd is None else float(jd.mean()), 'join_frame_dE_max': None if jd is None else float(jd.max())}
# stills sheet: engine | oracle | native prev | native new at the chute frames + 3 later ones
KS = [2, 6, 9, 30, 78, 126]; S = Image.new('RGB', (1440, len(KS) * 288), (20, 20, 20)); d = ImageDraw.Draw(S)
for r, k in enumerate(KS):
    for c, im in enumerate([ld(f'{REF}/f{k:04d}.png'), ld(f'{R}/out/{OT}/show/f{k:04d}.png'), ld(f'{R}/out/{NT}/show/f{k:04d}.png')]):
        S.paste(Image.fromarray(im.astype(np.uint8)).resize((480, 270)), (c * 480, r * 288 + 18))
    d.text((4, r * 288 + 3), f'{81.4 + k / 30:.2f} s   engine | Godot, engine-export world (oracle) | Godot, NATIVE world {VER}', fill=(255, 220, 60))
S.save(f'{MED}/stills_{VER}.jpg', quality=86)
M = {k: json.load(open(f'{R}/out/{t}/clip_metrics_{v}.json'))['summary'] for k, t, v in
     [('oracle_vs_engine', OT, 'engine'), (f'native_{PV}_vs_engine', PNT, 'engine'), (f'native_{VER}_vs_engine', NT, 'engine'), (f'native_{VER}_vs_oracle', NT, OT), (f'native_{VER}_vs_native_{PV}', NT, PNT)]}
M[f'png_native_{VER}_vs_native_{PV}'] = png
json.dump(M, open(f'{MED}/metrics_{VER}.json', 'w'), indent=1)
rows = ''.join(f"<tr><td>{k.replace('_', ' ')}</td><td>{m['world_dE']:.2f}</td><td>{m['world_dE_p95']:.2f}</td><td>{m['world_ssim']:.3f}</td><td>{m['full_dE']:.2f}</td><td>{m['full_ssim']:.3f}</td><td>{100 * m['world_px_dE_gt2']:.1f}%</td></tr>" for k, m in M.items() if 'world_dE' in k or 'world_dE' in m)
html = open(f'{R}/tools/page_tmpl_v2.html').read().replace('@VER@', VER).replace('@PV@', PV).replace('@ROWS@', rows)
for k, v in png.items(): html = html.replace('@' + k + '@', 'n/a' if v is None else f'{v:.4f}' if isinstance(v, float) else str(v))
open(f'{PG}/index.html', 'w').write(html); print('page', PG + '/index.html'); print(json.dumps(png))
