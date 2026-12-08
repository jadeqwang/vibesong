# Per-frame decal visibility from the mask passes.
#   visible% = sum(linear G, hair on) / sum(linear G, hair hidden) for the same frame and camera (G = back dot; R = RARE EARTH lettering).
#   Frames where the dot faces away (hair-hidden dot area < MINFRAC of the clip's largest) are excluded and counted.
# usage: measure.py OUTDIR [OUTDIR ...] -> OUTDIR/visibility.json + printed table
import sys, glob, os, json, numpy as np
from PIL import Image
MINFRAC = 0.25
def lin(a):
    a = a / 255.0; return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
res_all = {}
for d in sys.argv[1:]:
    res = {}
    for cam in sorted(os.listdir(d)):
        md = os.path.join(d, cam, 'mask')
        if not os.path.isdir(md): continue
        rows = []
        for f in sorted(glob.glob(md + '/f*.png')):
            n = os.path.basename(f)
            m = lin(np.asarray(Image.open(f).convert('RGB')).astype(float)); h = lin(np.asarray(Image.open(os.path.join(d, cam, 'nohair', n)).convert('RGB')).astype(float))
            tp = os.path.join(d, cam, 'masktop', n); t = lin(np.asarray(Image.open(tp).convert('RGB')).astype(float)) if os.path.exists(tp) else m
            rows.append([int(n[1:5]), m[..., 1].sum(), h[..., 1].sum(), m[..., 0].sum(), h[..., 0].sum(), t[..., 1].sum()])
        R = np.array(rows); amax = R[:, 2].max(); ok = R[:, 2] >= MINFRAC * amax
        vis = np.where(R[:, 2] > 0, R[:, 1] / np.maximum(R[:, 2], 1e-9), np.nan); let = np.where(R[:, 4] > 0, R[:, 3] / np.maximum(R[:, 4], 1e-9), np.nan)
        okl = R[:, 4] >= MINFRAC * R[:, 4].max()
        v = vis[ok] * 100; vt = (R[:, 5] / np.maximum(R[:, 2], 1e-9))[ok] * 100
        res[cam] = {'frames': int(len(R)), 'frames_facing': int(ok.sum()), 'dot_full_area_px_max': float(amax),
                    'median_pct': float(np.median(v)) if len(v) else None, 'max_pct': float(v.max()) if len(v) else None,
                    'mean_pct': float(v.mean()) if len(v) else None,
                    'pct_frames_ge50': float((v >= 50).mean() * 100) if len(v) else None,
                    'pct_frames_ge25': float((v >= 25).mean() * 100) if len(v) else None,
                    'with_top_bug_median_pct': float(np.median(vt)) if len(vt) else None, 'with_top_bug_max_pct': float(vt.max()) if len(vt) else None, 'with_top_bug_pct_frames_ge50': float((vt >= 50).mean() * 100) if len(vt) else None,
                    'lettering_median_pct': float(np.median(let[okl] * 100)) if okl.any() else None,
                    'lettering_max_pct': float(np.max(let[okl] * 100)) if okl.any() else None,
                    'per_frame': [[int(r[0]), round(float(x) * 100, 2) if o else None, round(float(r[2] / amax), 3)] for r, x, o in zip(R, vis, ok)]}
        c = res[cam]
        print(f"{os.path.basename(d.rstrip('/')):14s} {cam:5s} facing {c['frames_facing']:3d}/{c['frames']:3d}  dot visible: median {c['median_pct']:5.1f}%  max {c['max_pct']:5.1f}%  frames>=50% {c['pct_frames_ge50']:5.1f}%  (>=25% {c['pct_frames_ge25']:5.1f}%) | aj11 as-is (top bug) median {c['with_top_bug_median_pct']:5.1f}% max {c['with_top_bug_max_pct']:5.1f}% >=50% {c['with_top_bug_pct_frames_ge50']:5.1f}% | lettering median {c['lettering_median_pct']:5.1f}% max {c['lettering_max_pct']:5.1f}%")
    json.dump(res, open(os.path.join(d, 'visibility.json'), 'w'), indent=1)
