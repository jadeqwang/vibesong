# Per-frame engine vs Godot metrics over the turn overlap + join-candidate scoring (metrics_run.py style: dE2000, SSIM, hist,
# full frame / world-only (Godot hero mask dilated 24 px) / heroes).  Uses the lossless PNG frames of both renders.
# usage: join_metrics.py <tag>  (engine PNGs out/eng/fr/f_NNNNN.png, Godot out/<tag>/show/f%04d.png + m%04d.png, Godot k=0 at 81.30 s)
#   -> out/<tag>/join_metrics.{json,csv}, out/<tag>/join_candidates.md, out/<tag>/dmaps/d%04d.png (dE maps)
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); from imgmetrics import load, srgb2lab, de2000, hist
from scipy.ndimage import gaussian_filter, binary_dilation
from PIL import Image
TAG = sys.argv[1]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = f'{R}/out/{TAG}'
G0 = 81.3; F0 = round(G0 * 30); NG = len([f for f in os.listdir(f'{O}/show') if f.startswith('f')])
def ssim_map(x, y):
    x = x @ [0.299, 0.587, 0.114]; y = y @ [0.299, 0.587, 0.114]; C1 = 0.01 ** 2; C2 = 0.03 ** 2; g = lambda z: gaussian_filter(z, 1.5, truncate=3.5)
    mx, my = g(x), g(y); sx = g(x * x) - mx * mx; sy = g(y * y) - my * my; sxy = g(x * y) - mx * my
    return ((2 * mx * my + C1) * (2 * sxy + C2)) / ((mx * mx + my * my + C1) * (sx + sy + C2))
def hist_m(a, m, n=16):
    q = np.clip((a[m] * n).astype(int), 0, n - 1); h = np.bincount((q[:, 0] * n + q[:, 1]) * n + q[:, 2], minlength=n ** 3).astype(float); return h / max(h.sum(), 1)
os.makedirs(f'{O}/dmaps', exist_ok=True)
rows = []; E = {}; G = {}
for k in range(NG):
    ep = f'{R}/out/eng/fr/f_{F0 + k:05d}.png'
    if not os.path.exists(ep): break
    A = load(ep); B = load(f'{O}/show/f{k:04d}.png'); E[k] = A; G[k] = B
    mp = f'{O}/show/m{k:04d}.png'; hm0 = np.asarray(Image.open(mp).convert('L')) > 127 if os.path.exists(mp) else np.zeros(A.shape[:2], bool)
    hm = binary_dilation(hm0, iterations=24) if hm0.any() else hm0; w = ~hm
    La, Lb = srgb2lab(A), srgb2lab(B); d = de2000(La, Lb); sm = ssim_map(A, B)
    hw_a, hw_b = hist_m(A, w), hist_m(B, w)
    Image.fromarray((np.clip(d / 20, 0, 1) * 255).astype(np.uint8)).save(f'{O}/dmaps/d{k:04d}.png')
    rows.append({'k': k, 't': round(G0 + k / 30, 4), 'ssim': float(sm.mean()), 'dE': float(d.mean()), 'dE_p95': float(np.percentile(d, 95)), 'pop10': float((d > 10).mean()),
                 'hist': float(np.minimum(hist(A), hist(B)).sum()), 'dL': float((Lb[..., 0] - La[..., 0]).mean()),
                 'w_ssim': float(sm[w].mean()), 'w_dE': float(d[w].mean()), 'w_dE_p95': float(np.percentile(d[w], 95)), 'w_hist': float(np.minimum(hw_a, hw_b).sum()),
                 'h_px': int(hm0.sum()), 'h_dE': float(d[hm].mean()) if hm.any() else None})
n = len(rows)
# engine's own frame-to-frame change (how much the picture moves anyway: a seam smaller than this hides in the motion)
for k in range(n):
    rows[k]['eng_step'] = float(de2000(srgb2lab(E[k - 1]), srgb2lab(E[k])).mean()) if k > 0 else None
# join candidates: Godot from frame j, crossfade of L frames (frame j+i shows (i+1)/(L+1) Godot; L = 0 hard cut).
# pop = worst per-frame jump the switch adds = max_k (a_k - a_{k-1}) * dE(E_k, G_k)   (the camera itself moves ~10-15 dE per frame here);
# win = mean dE(E, G) over the frames that change (j .. j+L): what a viewer can see appear/disappear during the switch; win_p95 = worst p95 there.
cands = []
for L in [0, 2, 4, 6]:
    for j in range(1, min(n - L, 17)):   # joins 81.333-81.833 (the overlap window)
        al = lambda k: 0.0 if k < j else (1.0 if k >= j + L else (k - j + 1) / (L + 1))
        ks = range(j, min(n, j + L + 1))
        cands.append({'j': j, 't_join': rows[j]['t'], 'L': L, 'pop': max((al(k) - al(k - 1)) * rows[k]['dE'] for k in ks), 'win_dE': float(np.mean([rows[k]['dE'] for k in ks])),
                      'win_w_dE': float(np.mean([rows[k]['w_dE'] for k in ks])), 'win_p95': float(max(rows[k]['dE_p95'] for k in ks)), 'win_ssim': float(min(rows[k]['ssim'] for k in ks))})
json.dump({'rows': rows, 'cands': cands}, open(f'{O}/join_metrics.json', 'w'))
cols = ['k', 't', 'ssim', 'dE', 'dE_p95', 'pop10', 'hist', 'dL', 'w_ssim', 'w_dE', 'w_dE_p95', 'w_hist', 'h_px', 'h_dE', 'eng_step']
with open(f'{O}/join_metrics.csv', 'w') as f:
    f.write(','.join(cols) + '\n')
    for x in rows: f.write(','.join('' if x[c] is None else str(round(x[c], 4)) for c in cols) + '\n')
with open(f'{O}/join_candidates.md', 'w') as f:
    f.write(f'# join candidates ({TAG}). pop = worst per-frame jump added by the switch (dE2000; the camera moves ~10-15 per frame); win = mean dE engine vs Godot over the switching frames\n')
    for L in [0, 2, 4, 6]:
        cs = sorted([c for c in cands if c['L'] == L], key=lambda c: c['win_dE'])[:8]
        f.write(f'\n## crossfade {L} frames (best 8 by win dE)\n| Godot from (first switching frame) | pop | win dE | win world-only dE | win worst p95 | win min SSIM |\n|---|---|---|---|---|---|\n')
        for c in cs: f.write(f"| {c['t_join']:.4f} | {c['pop']:.2f} | {c['win_dE']:.2f} | {c['win_w_dE']:.2f} | {c['win_p95']:.1f} | {c['win_ssim']:.3f} |\n")
print(open(f'{O}/join_candidates.md').read())
print('\n'.join(f"{x['t']:.4f} dE {x['dE']:.2f} p95 {x['dE_p95']:.1f} pop10 {x['pop10']:.3f} ssim {x['ssim']:.3f} w_dE {x['w_dE']:.2f} h_px {x['h_px']} h_dE {x['h_dE'] if x['h_dE'] is None else round(x['h_dE'], 2)} eng_step {x['eng_step'] if x['eng_step'] is None else round(x['eng_step'], 2)}" for x in rows))
