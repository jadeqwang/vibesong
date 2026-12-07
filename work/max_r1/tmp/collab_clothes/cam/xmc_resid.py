# Per-landmark residuals (model - drawing, px and mm at the solved scale) for the solved body cameras.
import numpy as np, torch, json
from xmc_cam_solve import landmarks, IDS, load, project, VIEWS
r = json.load(open('xmc_body_cams.json')); L = load()
q = torch.tensor([np.radians(r['pose_deg'][k]) for k in ['abdL', 'flexL', 'elbowL', 'abdR', 'flexR', 'elbowR', 'legL', 'legR']] + [0.0], dtype=torch.float64)
X = landmarks(q); out = {}
for v in VIEWS:
    c = r['views'][v]; p = torch.tensor([np.radians(c['yaw']), np.radians(c['pitch']), np.radians(c['roll']), c['scale_px_per_m'], c['tx'], c['ty']], dtype=torch.float64)
    d = (project(X, p).numpy() - L[v][IDS, :2]); mm = d / c['scale_px_per_m'] * 1000
    out[v] = {int(i): [round(float(a)), round(float(b))] for i, (a, b) in zip(IDS, mm)}
json.dump(out, open('xmc_resid_mm.json', 'w'), indent=0)
for v in VIEWS: print(v, {k: out[v][k] for k in (11, 12, 13, 14, 15, 16, 27, 28, 31, 32)})
