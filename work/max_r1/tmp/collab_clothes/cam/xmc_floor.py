# Drawing self-consistency floor for body_turn.png: bundle-adjust ONE rigid 3D body-landmark set + a scaled-ortho camera per view
# (yaw, pitch, roll, scale, tx, ty) to the mediapipe pose detections. Residual = what no single rigid figure can explain (+ detector noise).
# Units: % of drawn figure height (hair top to sole, ~910 px).
import numpy as np, torch, json
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/cam'
VIEWS = ['front', 'q34', 'side', 'back']
YAW0 = {'front': 0, 'q34': -35, 'side': -90, 'back': 180}
BODY = [11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32]
FACE = [0, 2, 5, 7, 8]
FIGH = 910.0
def rot(y, p, r):
    cy, sy, cp, sp, cr, sr = [f(a) for a in (y, p, r) for f in (torch.cos, torch.sin)]
    o, l = torch.zeros_like(y), torch.ones_like(y)
    Rz = torch.stack([cy, -sy, o, sy, cy, o, o, o, l]).reshape(3, 3)      # yaw about vertical (Z up)
    Rx = torch.stack([l, o, o, o, cp, -sp, o, sp, cp]).reshape(3, 3)      # pitch
    Ry = torch.stack([cr, o, sr, o, l, o, -sr, o, cr]).reshape(3, 3)      # roll about view axis (Y)
    return Ry @ Rx @ Rz
def project(X, p):   # X (n,3) Z-up, facing -Y; camera looks along +Y; image x = X, image y = -Z
    q = X @ rot(p[0], p[1], p[2]).T
    return torch.stack([q[:, 0], -q[:, 2]], 1) * p[3] + p[4:6]
def weights(v, L):
    w = np.where(L[:, 3] > .5, 1.0, 0.0)
    if v == 'back': w[:11] = 0          # face landmarks are hallucinated from behind
    if v == 'side': w[[0, 2, 5, 7, 8]] *= 1
    return w
SWAP_BACK = False
SWAP = [(1, 4), (2, 5), (3, 6), (7, 8), (9, 10)] + [(a, a + 1) for a in range(11, 33, 2)]
def load():
    L = {v: np.load(f'{D}/xmc_pose_{v}.npy') for v in VIEWS}
    if SWAP_BACK:   # tested 2026-12-07: swapping makes both solves much worse -> mediapipe's back-view labels are already anatomical
        b = L['back'].copy()
        for a, c in SWAP: b[[a, c]] = b[[c, a]]
        L['back'] = b
    return L
if __name__ == '__main__':
    L = load(); IDS = BODY + FACE
    f = L['front']
    X0 = np.zeros((33, 3)); X0[:, 0] = (f[:, 0] - f[IDS, 0].mean()) ; X0[:, 2] = -(f[:, 1] - f[IDS, 1].mean()); X0[:, 1] = f[:, 2] * 0.3
    X = torch.tensor(X0 / FIGH, requires_grad=True)
    P = {v: torch.tensor([np.radians(YAW0[v]), 0, 0, FIGH, L[v][IDS, 0].mean(), L[v][IDS, 1].mean()], dtype=torch.float64, requires_grad=True) for v in VIEWS}
    T = {v: torch.tensor(L[v][:, :2]) for v in VIEWS}; Wt = {v: torch.tensor(weights(v, L[v])) for v in VIEWS}
    ids = torch.tensor(IDS)
    opt = torch.optim.Adam([X] + list(P.values()), lr=0.01)
    for it in range(6000):
        opt.zero_grad(); loss = 0
        for v in VIEWS:
            r = (project(X[ids], P[v]) - T[v][ids]); w = Wt[v][ids]
            loss = loss + (w[:, None] * torch.sqrt(r ** 2 + 1.0)).sum()
        # the back view is a BACK view (back of head visible): ortho + near-symmetric figure leave a front/back mirror minimum, so prior yaw ~180
        loss = loss + 30 * ((P['back'][0] - np.pi) / np.radians(15)) ** 2
        loss = loss + 30 * ((P['side'][0] + np.pi / 2) / np.radians(15)) ** 2
        loss.backward(); opt.step()
        with torch.no_grad(): P['front'][0] = 0
    out = {}
    allr = []
    for v in VIEWS:
        with torch.no_grad():
            r = (project(X[ids], P[v]) - T[v][ids]).numpy(); w = Wt[v][ids].numpy()
        e = np.linalg.norm(r, axis=1); ok = w > 0
        out[v] = dict(yaw=round(float(np.degrees(P[v][0].item())), 1), pitch=round(float(np.degrees(P[v][1].item())), 1), roll=round(float(np.degrees(P[v][2].item())), 1),
                      rms_pct=round(float(np.sqrt((e[ok] ** 2).mean()) / FIGH * 100), 2), max_pct=round(float(e[ok].max() / FIGH * 100), 2),
                      worst=[int(IDS[i]) for i in np.argsort(-e * ok)[:3]], n=int(ok.sum()))
        allr += list(e[ok])
    out['ALL_rms_pct'] = round(float(np.sqrt(np.mean(np.square(allr))) / FIGH * 100), 2)
    json.dump(out, open(f'{D}/xmc_floor.json', 'w'), indent=1); print(json.dumps(out, indent=1))
