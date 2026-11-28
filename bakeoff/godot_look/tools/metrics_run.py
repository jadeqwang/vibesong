# Per-frame look metrics, engine reference clip vs Godot clip (both decoded from their mp4s: same encode path), full frame and
# WORLD-ONLY (heroes masked out: Godot's hero mask, dilated 24 px so the engine heroes' slightly different poses are covered too).
# usage: metrics_run.py <tag>   -> out/<tag>/metrics.json, metrics.csv, summary.md ; stills sheets out/<tag>/stills_<cam>.jpg
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); from imgmetrics import load, srgb2lab, de2000, hist
from scipy.ndimage import gaussian_filter, binary_dilation
from PIL import Image, ImageDraw
TAG = sys.argv[1]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = f'{ROOT}/out/{TAG}'
# baseline mode: metrics_run.py <outtag> engine:<cliptag> <masktag>  (engine clip vs engine clip, hero masks from a Godot run)
VS = sys.argv[2] if len(sys.argv) > 2 else None; MASKTAG = sys.argv[3] if len(sys.argv) > 3 else TAG
REF = '/home/jade/Documents/vibesong/engine/out/dev/engine_gltf/clips/{}_v7.mp4'
STILL_FRAMES = [6, 30, 54, 78, 102, 126]   # 81.6 82.4 83.2 84.0 84.8 85.6 s
def decode(mp4, d):
    if os.path.isdir(d) and len(os.listdir(d)) >= 150: return
    os.makedirs(d, exist_ok=True); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp4, '-frames:v', '150', '-start_number', '0', f'{d}/f%04d.png'], check=True)
def ssim_map(x, y):
    x = x @ [0.299, 0.587, 0.114]; y = y @ [0.299, 0.587, 0.114]; C1 = 0.01 ** 2; C2 = 0.03 ** 2; g = lambda z: gaussian_filter(z, 1.5, truncate=3.5)
    mx, my = g(x), g(y); sx = g(x * x) - mx * mx; sy = g(y * y) - my * my; sxy = g(x * y) - mx * my
    return ((2 * mx * my + C1) * (2 * sxy + C2)) / ((mx * mx + my * my + C1) * (sx + sy + C2))
def hist_m(a, m, n=16):
    q = np.clip((a[m] * n).astype(int), 0, n - 1); h = np.bincount((q[:, 0] * n + q[:, 1]) * n + q[:, 2], minlength=n ** 3).astype(float); return h / max(h.sum(), 1)
res = {}
for cam in ['show', 'trio']:
    if VS and VS.startswith('path:'): os.makedirs(O, exist_ok=True); src = f"{VS[5:]}/{cam}.mp4"
    elif VS: os.makedirs(O, exist_ok=True); src = f"/home/jade/Documents/vibesong/engine/out/dev/engine_gltf/clips/{cam}_{VS.split(':')[1]}.mp4"
    else: src = f'{O}/{cam}.mp4'
    if not os.path.exists(src): continue
    decode(REF.format(cam), f'{ROOT}/out/ref/{cam}_all'); decode(src, f'{O}/{cam}_mp4')
    rows = []
    for k in range(150):
        A = load(f'{ROOT}/out/ref/{cam}_all/f{k:04d}.png'); B = load(f'{O}/{cam}_mp4/f{k:04d}.png')
        mp = f'{ROOT}/out/{MASKTAG}/{cam}/m{k:04d}.png'
        hm = np.asarray(Image.open(mp).convert('L')) > 127 if os.path.exists(mp) else np.zeros(A.shape[:2], bool)
        hm = binary_dilation(hm, iterations=24); w = ~hm
        La, Lb = srgb2lab(A), srgb2lab(B); d = de2000(La, Lb); sm = ssim_map(A, B)
        ha, hb = hist(A), hist(B); hwa, hwb = hist_m(A, w), hist_m(B, w)
        rows.append({'k': k, 't': round(81.4 + k / 30, 4), 'ssim': float(sm.mean()), 'dE': float(d.mean()), 'dE_p95': float(np.percentile(d, 95)), 'hist': float(np.minimum(ha, hb).sum()),
                     'dL': float((Lb[..., 0] - La[..., 0]).mean()), 'w_frac': float(w.mean()), 'w_ssim': float(sm[w].mean()), 'w_dE': float(d[w].mean()), 'w_dE_p95': float(np.percentile(d[w], 95)),
                     'w_hist': float(np.minimum(hwa, hwb).sum()), 'w_dL': float((Lb[..., 0][w] - La[..., 0][w]).mean()), 'h_dE': float(d[hm].mean()) if hm.any() else None})
    res[cam] = rows
    # stills sheet: engine | godot | dE map at 6 times
    S = Image.new('RGB', (1440, 6 * 288))
    for r, k in enumerate(STILL_FRAMES):
        a = Image.open(f'{ROOT}/out/ref/{cam}_all/f{k:04d}.png').convert('RGB'); b = Image.open(f'{O}/{cam}_mp4/f{k:04d}.png').convert('RGB')
        A = load(f'{ROOT}/out/ref/{cam}_all/f{k:04d}.png'); B = load(f'{O}/{cam}_mp4/f{k:04d}.png')
        d = de2000(srgb2lab(np.stack([gaussian_filter(A[..., c], 1) for c in range(3)], -1)), srgb2lab(np.stack([gaussian_filter(B[..., c], 1) for c in range(3)], -1)))
        dm = Image.fromarray((np.clip(d / 20, 0, 1) * 255).astype(np.uint8)).convert('RGB')
        y = r * 288; S.paste(a.resize((480, 270)), (0, y + 18)); S.paste(b.resize((480, 270)), (480, y + 18)); S.paste(dm.resize((480, 270)), (960, y + 18))
        x = res[cam][k]; ImageDraw.Draw(S).text((4, y + 3), f"{cam} {x['t']:.2f}s  engine | godot | dE2000 (white = 20)   SSIM {x['ssim']:.3f}  dE {x['dE']:.2f}  world-only SSIM {x['w_ssim']:.3f} dE {x['w_dE']:.2f}", fill=(255, 255, 0))
    S.save(f'{O}/stills_{cam}.jpg', quality=88)
    for k in STILL_FRAMES:   # individual stills for the page
        os.makedirs(f'{O}/stills', exist_ok=True)
        Image.open(f'{ROOT}/out/ref/{cam}_all/f{k:04d}.png').convert('RGB').save(f'{O}/stills/{cam}_{k:03d}_engine.jpg', quality=90)
        Image.open(f'{O}/{cam}_mp4/f{k:04d}.png').convert('RGB').save(f'{O}/stills/{cam}_{k:03d}_godot.jpg', quality=90)
json.dump(res, open(f'{O}/metrics.json', 'w'))
with open(f'{O}/metrics.csv', 'w') as f:
    f.write('cam,k,t,ssim,dE,dE_p95,hist,dL,w_ssim,w_dE,w_dE_p95,w_hist,w_dL,h_dE\n')
    for cam, rows in res.items():
        for x in rows: f.write(','.join([cam] + [str(round(x[c], 4)) if x[c] is not None else '' for c in ['k', 't', 'ssim', 'dE', 'dE_p95', 'hist', 'dL', 'w_ssim', 'w_dE', 'w_dE_p95', 'w_hist', 'w_dL', 'h_dE']]) + '\n')
with open(f'{O}/summary.md', 'w') as f:
    f.write(f'# look metrics {TAG} (engine v7 clip vs Godot clip, 150 matched frames, both decoded from mp4)\n\n| cam | region | SSIM mean (min) | dE2000 mean (p95 of frames) | dE p95 px (mean) | hist intersect | dL* mean |\n|---|---|---|---|---|---|---|\n')
    for cam, rows in res.items():
        for reg, p in [('full frame', ''), ('world only', 'w_')]:
            s = np.array([x[p + 'ssim'] for x in rows]); e = np.array([x[p + 'dE'] for x in rows]); e95 = np.array([x[p + 'dE_p95'] for x in rows]); h = np.array([x[p + 'hist'] for x in rows]); dl = np.array([x[p + 'dL'] for x in rows])
            f.write(f'| {cam} | {reg} | {s.mean():.3f} ({s.min():.3f}) | {e.mean():.2f} ({np.percentile(e, 95):.2f}) | {e95.mean():.1f} | {h.mean():.3f} | {dl.mean():+.2f} |\n')
        hd = [x['h_dE'] for x in rows if x['h_dE'] is not None]
        if hd: f.write(f'| {cam} | heroes (dilated mask) | | {np.mean(hd):.2f} | | | |\n')
print(open(f'{O}/summary.md').read())
