# Joined clips in context 79.8-83.0 s (engine before the join, Godot after) + quarter-speed close-ups of the join window + frame strips.
# usage: make_clips.py <tag> <ver> <spec> [<spec> ...]     spec: eng | god | x:<t_join>:<L>  (L = crossfade frames; 0 = hard cut)
#   x:81.5:4 = frames 81.500..81.600 are blends (1/5..4/5 Godot), pure Godot from 81.6333.
#   -> docs/pages/turn_join_local/media/<name>_<ver>.mp4 (with the song) + slow_<name>_<ver>.mp4 (81.20-81.90 at 1/4 speed, no audio)
#      + strip_<name>_<ver>.jpg (engine | joined | Godot per frame around the join)
import sys, os, subprocess, shutil, numpy as np
from PIL import Image, ImageDraw
TAG, VER = sys.argv[1], sys.argv[2]; SPECS = sys.argv[3:]
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = f'{R}/out/{TAG}'
MED = '/home/jade/Documents/vibesong/docs/pages/turn_join_local/media'; os.makedirs(MED, exist_ok=True)
SONG = '/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3'
F_A, F_B, G0 = 2394, 2490, 2439   # 79.8 .. 82.9667 (96 frames); Godot k = f - 2439
def E(f): return np.asarray(Image.open(f'{R}/out/eng/fr/f_{f:05d}.png').convert('RGB')).astype(np.float32)
def G(f): return np.asarray(Image.open(f'{O}/show/f{f - G0:04d}.png').convert('RGB')).astype(np.float32)
def alpha(spec, f):
    if spec == 'eng': return 0.0
    if spec == 'god': return 1.0 if f >= G0 else 0.0
    _, tj, L = spec.split(':'); j = round(float(tj) * 30); L = int(L)
    return 0.0 if f < j else (1.0 if f >= j + L else (f - j + 1) / (L + 1))
def name(spec): return spec if ':' not in spec else ('cut' if spec.split(':')[2] == '0' else 'x') + spec.split(':')[1].replace('.', '') + ('' if spec.split(':')[2] == '0' else 'L' + spec.split(':')[2])
def frame(spec, f):
    a = alpha(spec, f)
    if a <= 0: return E(f), a
    if a >= 1: return G(f), a
    return E(f) * (1 - a) + G(f) * a, a
tmp = f'{O}/clipfr';
for spec in SPECS:
    nm = name(spec); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    for i, f in enumerate(range(F_A, F_B)):
        im, a = frame(spec, f); Image.fromarray(np.clip(im + 0.5, 0, 255).astype(np.uint8)).save(f'{tmp}/f{i:04d}.png')
    out = f'{MED}/{nm}_{VER}.mp4'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{tmp}/f%04d.png', '-ss', '79.8', '-t', '3.2', '-i', SONG, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', out], check=True)
    # quarter speed 81.20-81.90 (frames 2436..2457), each frame held 4x, with a burnt-in time + mix label
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    for i, f in enumerate(range(2436, 2458)):
        im, a = frame(spec, f); img = Image.fromarray(np.clip(im + 0.5, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
        lab = f'{f / 30:.3f} s  ' + ('ENGINE' if a <= 0 else 'GODOT' if a >= 1 else f'MIX {round(a * 100)}% Godot')
        d.rectangle([0, 518, 300, 540], fill=(0, 0, 0)); d.text((6, 522), lab, fill=(255, 220, 60) if 0 < a < 1 else (255, 255, 255))
        img.save(f'{tmp}/f{i:04d}.png')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '7.5', '-i', f'{tmp}/f%04d.png', '-r', '30', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', f'{MED}/slow_{nm}_{VER}.mp4'], check=True)
    if spec not in ('eng', 'god'):
        # strip: rows = frames join-3 .. join+L+2; cols engine | joined | Godot (480x270 each)
        _, tj, L = spec.split(':'); j = round(float(tj) * 30); L = int(L); fs_ = [f for f in range(j - 3, j + L + 3) if G0 <= f < F_B]
        S = Image.new('RGB', (1440, len(fs_) * 288), (20, 20, 20)); dr = ImageDraw.Draw(S)
        for r, f in enumerate(fs_):
            im, a = frame(spec, f)
            for c, x in enumerate([E(f), im, G(f)]): S.paste(Image.fromarray(np.clip(x + 0.5, 0, 255).astype(np.uint8)).resize((480, 270)), (c * 480, r * 288 + 18))
            dr.text((4, r * 288 + 3), f"{f / 30:.3f} s   engine | joined ({'engine' if a <= 0 else 'Godot' if a >= 1 else f'mix {round(a * 100)}% Godot'}) | Godot", fill=(255, 220, 60) if 0 < a < 1 else (255, 255, 255))
        S.save(f'{MED}/strip_{nm}_{VER}.jpg', quality=86)
    print('done', nm)
shutil.rmtree(tmp, ignore_errors=True)
