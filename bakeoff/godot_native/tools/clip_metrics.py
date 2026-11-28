# Clip metrics (same definitions as bakeoff/godot_look/tools/metrics_run.py, l3 table): engine v7 show clip vs a Godot clip,
# both decoded from mp4, 150 frames 81.4-86.367, full frame + world-only (Godot hero mask dilated 24 px).
#   .venv/bin/python tools/clip_metrics.py <tag> [vs_tag]   (vs_tag: compare against another Godot clip instead of the engine)
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/bakeoff/godot_look/tools'); from imgmetrics import load, srgb2lab, de2000, hist
from scipy.ndimage import gaussian_filter, binary_dilation
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TAG = sys.argv[1]; VS = sys.argv[2] if len(sys.argv) > 2 else None
REFD = '/home/jade/Documents/vibesong/bakeoff/godot_look/out/ref/show_all'
def decode(mp4, d):
    if os.path.isdir(d) and len(os.listdir(d)) >= 150: return
    os.makedirs(d, exist_ok=True); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp4, '-frames:v', '150', '-start_number', '0', f'{d}/f%04d.png'], check=True)
def ssim_map(x, y):
    x = x @ [0.299, 0.587, 0.114]; y = y @ [0.299, 0.587, 0.114]; C1 = 0.01 ** 2; C2 = 0.03 ** 2; g = lambda z: gaussian_filter(z, 1.5, truncate=3.5)
    mx, my = g(x), g(y); sx = g(x * x) - mx * mx; sy = g(y * y) - my * my; sxy = g(x * y) - mx * my
    return ((2 * mx * my + C1) * (2 * sxy + C2)) / ((mx * mx + my * my + C1) * (sx + sy + C2))
decode(f'{R}/out/{TAG}/show.mp4', f'{R}/out/{TAG}/show_mp4')
if VS: decode(f'{R}/out/{VS}/show.mp4', f'{R}/out/{VS}/show_mp4'); RD = f'{R}/out/{VS}/show_mp4'
else: RD = REFD
rows = []
for k in range(150):
    A = load(f'{RD}/f{k:04d}.png'); B = load(f'{R}/out/{TAG}/show_mp4/f{k:04d}.png')
    hm = np.asarray(Image.open(f'{R}/out/{TAG}/show/m{k:04d}.png').convert('L')) > 127; w = ~binary_dilation(hm, iterations=24)
    d = de2000(srgb2lab(A), srgb2lab(B)); sm = ssim_map(A, B)
    rows.append({'k': k, 'ssim': float(sm.mean()), 'dE': float(d.mean()), 'w_ssim': float(sm[w].mean()), 'w_dE': float(d[w].mean()), 'w_p2': float((d[w] > 2).mean())})
f = lambda key: np.array([r[key] for r in rows])
s = {'vs': VS or 'engine', 'full_ssim': f('ssim').mean(), 'full_ssim_min': f('ssim').min(), 'full_dE': f('dE').mean(), 'full_dE_p95': float(np.percentile(f('dE'), 95)),
     'world_ssim': f('w_ssim').mean(), 'world_ssim_min': f('w_ssim').min(), 'world_dE': f('w_dE').mean(), 'world_dE_p95': float(np.percentile(f('w_dE'), 95)), 'world_px_dE_gt2': f('w_p2').mean()}
s = {k: (round(float(v), 4) if not isinstance(v, str) else v) for k, v in s.items()}
print(TAG, json.dumps(s))
json.dump({'summary': s, 'rows': rows}, open(f'{R}/out/{TAG}/clip_metrics_{VS or "engine"}.json', 'w'))
