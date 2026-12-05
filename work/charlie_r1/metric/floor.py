# Reference self-consistency floor: bundle-adjust ONE rigid 3D landmark set + a scaled-ortho camera per neutral view to the mediapipe detections.
# The residual is what no single rigid 3D head can remove (plus detector noise). Also tests a perspective camera.
import numpy as np, torch, json, sys
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tools')
REF = '/home/jade/Documents/vibesong/work/charlie_r1/metric/ref'
OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
INNER = np.array([i for i in range(468) if i not in OVAL])
NEUTRAL = {'head_front': 0, 'head_q34_l': 40, 'head_q34_r': -40, 'head_q34_high': 35, 'head_q34_low': 35, 'head_high_front': 0}
def rot(y, p, r):
    cy, sy, cp, sp, cr, sr = torch.cos(y), torch.sin(y), torch.cos(p), torch.sin(p), torch.cos(r), torch.sin(r)
    o = torch.zeros_like(y); l = torch.ones_like(y)
    Ry = torch.stack([cy, o, -sy, o, l, o, sy, o, cy]).reshape(3, 3)   # head turned so that camera sits at +yaw (to model's left)
    Rp = torch.stack([l, o, o, o, cp, sp, o, -sp, cp]).reshape(3, 3)
    Rr = torch.stack([cr, sr, o, -sr, cr, o, o, o, l]).reshape(3, 3)
    return Rr @ Rp @ Ry
def run(persp=False, views=NEUTRAL, iters=4000, verbose=True):
    L = {v: np.load(f'{REF}/{v}_mp.npy') for v in views}
    f = L['head_front']; FH = float(np.linalg.norm(f[10, :2] - f[152, :2]))
    c0 = f[INNER].mean(0)
    X = torch.tensor((f[INNER] - c0) * [1, -1, -1], dtype=torch.float64, requires_grad=True)   # x right, y up, z towards camera (px units)
    P = {v: torch.tensor([np.radians(a), 0, 0, 1.0, L[v][INNER, 0].mean(), L[v][INNER, 1].mean(), 0.0], dtype=torch.float64, requires_grad=True) for v, a in views.items()}
    tgt = {v: torch.tensor(L[v][INNER, :2], dtype=torch.float64) for v in views}
    opt = torch.optim.Adam([X] + list(P.values()), lr=0.01)
    def res(v):
        p = P[v]; q = X @ rot(p[0], p[1], p[2]).T
        if persp: k = 1.0 / (1.0 - q[:, 2:3] * p[6] * 1e-3)
        else: k = 1.0
        xy = torch.stack([q[:, 0], -q[:, 1]], 1) * k * p[3] + p[4:6]
        return xy - tgt[v]
    for it in range(iters):
        opt.zero_grad(); loss = 0
        for v in views:
            r = res(v).norm(dim=1); d = 6.0
            loss = loss + torch.where(r < d, 0.5 * r ** 2, d * (r - 0.5 * d)).mean()
        # gauge: front view carries no rotation
        loss = loss + 1e3 * (P['head_front'][:3] ** 2).sum()
        loss.backward(); opt.step()
        for g in opt.param_groups: g['lr'] = 0.01 if it < 300 else 0.003
    out = {}
    for v in views:
        r = res(v).norm(dim=1).detach().numpy(); p = P[v].detach().numpy()
        out[v] = dict(rms_px=float(np.sqrt((r ** 2).mean())), med_px=float(np.median(r)), rms_pct=float(np.sqrt((r ** 2).mean()) / FH * 100), med_pct=float(np.median(r) / FH * 100),
                      p90_pct=float(np.percentile(r, 90) / FH * 100), yaw=float(np.degrees(p[0])), pitch=float(np.degrees(p[1])), roll=float(np.degrees(p[2])), scale=float(p[3]), persp=float(p[6]))
        if verbose: print(f"{v:18s} rms {out[v]['rms_pct']:.2f}%  med {out[v]['med_pct']:.2f}%  p90 {out[v]['p90_pct']:.2f}%  yaw {out[v]['yaw']:.1f} pitch {out[v]['pitch']:.1f} roll {out[v]['roll']:.1f} scale {out[v]['scale']:.3f} k {out[v]['persp']:.3f}")
    return out, FH, X.detach().numpy()
if __name__ == '__main__':
    print('ORTHO'); o, FH, X = run(False); print('face height px (mp 10->152, front):', FH)
    print('PERSPECTIVE'); p, _, _ = run(True)
    # detector noise: front vs mirrored-front is not available; use leave-one-out: front+one view only
    print('PAIRWISE front+view (2-view BA = lower bound for that view)')
    pw = {}
    for v in NEUTRAL:
        if v == 'head_front': continue
        r, _, _ = run(False, {'head_front': 0, v: NEUTRAL[v]}, 2500, False); pw[v] = r[v]; print(f"  {v:18s} rms {r[v]['rms_pct']:.2f}% (front {r['head_front']['rms_pct']:.2f}%)")
    json.dump(dict(face_height_px=FH, ortho=o, persp=p, pairwise=pw), open(f'{REF}/floor.json', 'w'), indent=1)
