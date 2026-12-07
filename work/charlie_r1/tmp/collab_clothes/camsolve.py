"""Solve orthographic body cameras (+ arm / leg spread) for each panel of a body turnaround (xcc, CPU only).
usage: camsolve.py SEG_STEM OUT_STEM [glb]
Matches the Godot viewer.gd camera convention (yaw 0 = front, + = camera to model's left, ortho = vertical size in m,
pose = model-space euler about the bone origin). Silhouette terms:
  E_out  model (all Body+cap+curls) pixels on drawing background
  E_miss drawing uncovered pixels (skin/hair/cap) not covered by the model's uncovered parts
  E_cov  drawing garment pixels with no model behind them (weak; garments are loose)
Writes OUT_STEM.json (per-panel camera + shot dict for render.sh at the panel crop) and OUT_STEM_overlay.png."""
import sys, json, numpy as np, cv2
from scipy.optimize import minimize
import glbpose as g

seg = np.load(sys.argv[1] + '.npz'); info = json.load(open(sys.argv[1] + '.json'))
out = sys.argv[2]; glb = sys.argv[3] if len(sys.argv) > 3 else '../../build/charlie_r1.glb'
YAW0 = [float(v) for v in (sys.argv[4].split(',') if len(sys.argv) > 4 else ['0', '35', '90', '180'])]
cls = seg['cls']; H, W = cls.shape
D = g.load(glb, meshes=['Body', 'CharlieCap', 'CharlieCurls'])
COVER = {'Charlie_Charcoal_Proxy', 'Charlie_Denim_Proxy'}
SKIP = {'Charlie_Crown'}   # zero-width crown strands
TGT = np.array([0.0, 0.83, 0.0])


def model(aL, aR, lL, lR):
    pose = {'LeftArm': [0, 0, -aL], 'RightArm': [0, 0, aR], 'LeftUpLeg': [0, 0, lL], 'RightUpLeg': [0, 0, -lR]}
    P = g.posed(D, pose)
    Vu, Fu, Va, Fa = [], [], [], []
    nu = na = 0
    for n, m, V, F in P:
        if m in SKIP: continue
        Va.append(V); Fa.append(F + na); na += len(V)
        if m not in COVER:
            Vu.append(V); Fu.append(F + nu); nu += len(V)
    return np.vstack(Vu), np.vstack(Fu), np.vstack(Va), np.vstack(Fa), g.joint_pos(D, pose)


def cam_axes(yaw, pitch, roll):
    y, p = np.radians(yaw), np.radians(pitch)
    z = np.array([np.sin(y)*np.cos(p), np.sin(p), np.cos(y)*np.cos(p)])
    x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); yv = np.cross(z, x)
    r = np.radians(roll)
    return np.cos(r)*x + np.sin(r)*yv, -np.sin(r)*x + np.cos(r)*yv


def project(V, yaw, pitch, roll, s, cx, cy):
    xa, ya = cam_axes(yaw, pitch, roll)
    d = V - TGT
    return np.c_[cx + s*(d @ xa), cy - s*(d @ ya)]


def raster(uv, F, shape, sc=1.0):
    """Silhouette by dense point splatting + 3x3 close (cv2.fillPoly on many overlapping triangles is even-odd:
    overlaps cancel). IoU .99 against per-triangle fillConvexPoly at half res."""
    uv = uv*sc; P = uv[F]
    pts = [uv, P.mean(1), (P[:, 0]+P[:, 1])/2, (P[:, 1]+P[:, 2])/2, (P[:, 2]+P[:, 0])/2]
    big = np.max(np.linalg.norm(P-np.roll(P, 1, 1), axis=2), 1) > 1.5
    Q = P[big]
    for a, b in [(.6, .2), (.2, .6), (.2, .2)]:
        pts.append(a*Q[:, 0]+b*Q[:, 1]+(1-a-b)*Q[:, 2])
    p = np.round(np.vstack(pts)).astype(int)
    ok = (p[:, 0] >= 0) & (p[:, 0] < shape[1]) & (p[:, 1] >= 0) & (p[:, 1] < shape[0])
    m = np.zeros(shape, np.uint8); m[p[ok, 1], p[ok, 0]] = 1
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool)


def solve_panel(k, pin, yaw0):
    x0, x1 = pin['x0']-30, pin['x1']+30
    C = cls[:, x0:x1]
    fgd = C > 0; U = np.isin(C, [1, 5, 6]); G = np.isin(C, [2, 3])
    sc = 0.5
    shp = (int(H*sc), int((x1-x0)*sc))
    fgs = cv2.resize(fgd.astype(np.uint8), shp[::-1], interpolation=cv2.INTER_AREA) > 0
    Us = cv2.resize(U.astype(np.uint8), shp[::-1], interpolation=cv2.INTER_AREA) > 0
    Gs = cv2.resize(G.astype(np.uint8), shp[::-1], interpolation=cv2.INTER_AREA) > 0
    nU = Us.sum()
    cache = {}

    def evalp(p, full=False):
        yaw, pitch, roll, s, cx, cy, aL, aR, lL, lR = p
        key = (round(aL, 2), round(aR, 2), round(lL, 2), round(lR, 2))
        if key not in cache:
            if len(cache) > 200: cache.clear()
            cache[key] = model(aL, aR, lL, lR)
        Vu, Fu, Va, Fa, J = cache[key]
        A = raster(project(Vu, yaw, pitch, roll, s, cx, cy), Fu, shp, sc)
        M = raster(project(Va, yaw, pitch, roll, s, cx, cy), Fa, shp, sc)
        e_out = (M & ~fgs).sum(); e_miss = (Us & ~A).sum(); e_cov = (Gs & ~M).sum()
        L = (e_out + e_miss + 0.05*e_cov)/nU
        if full: return L, dict(e_out=int(e_out), e_miss=int(e_miss), e_cov=int(e_cov), nU=int(nU),
                                iou_uncovered=float((A & Us).sum()/(A | Us).sum()), A=A, M=M)
        return L
    ys = np.where(fgd.any(1))[0]
    s0 = (ys.max()-ys.min())/1.644
    cx0 = (pin['x0']+pin['x1'])/2 - x0; cy0 = ys.max() - s0*TGT[1]
    best = None
    for yw in yaw0:
        p0 = np.array([yw, 0, 0, s0, cx0, cy0, 68, 68, 3, 3], float)
        r = minimize(evalp, p0, method='Powell', options=dict(maxiter=4000, xtol=1e-3, ftol=1e-5,
                     direc=np.diag([4, 2, 1, 8, 4, 4, 3, 3, 2, 2]).astype(float)))
        r = minimize(evalp, r.x, method='Powell', options=dict(maxiter=4000, xtol=1e-3, ftol=1e-6,
                     direc=np.diag([1, .5, .3, 2, 1, 1, 1, 1, .5, .5]).astype(float)))
        print(f'panel {k} yaw0 {yw}: L={r.fun:.4f} x={np.round(r.x, 2).tolist()}', flush=True)
        if best is None or r.fun < best.fun: best = r
    L, st = evalp(best.x, full=True)
    return best.x, L, st, (x0, x1, sc)


res = []; ov = cv2.imread(sys.argv[1] + '.png')[:H].copy()
for k, pin in enumerate(info):
    cands = [YAW0[k]] if (YAW0[k] in (0.0, 180.0) or len(sys.argv) > 4) else [YAW0[k], -YAW0[k]]
    p, L, st, (x0, x1, sc) = solve_panel(k, pin, cands)
    yaw, pitch, roll, s, cx, cy, aL, aR, lL, lR = [float(v) for v in p]
    # shot for render.sh at the crop window [x0,x1) x [0,H): image centre maps to the target offset
    w = x1-x0; xa, ya = cam_axes(yaw, pitch, roll)
    off_px = np.array([w/2 - cx, -(H/2 - cy)])                # crop centre relative to TGT projection, (right, up)
    tgt = TGT + (off_px[0]*xa + off_px[1]*ya)/s
    shot = dict(name=f'xcc_body_p{k}', yaw=yaw, pitch=pitch, roll=roll, target=tgt.tolist(), res=[int(w), int(H)],
                ortho=H/s, pose={'LeftArm': [0, 0, -aL], 'RightArm': [0, 0, aR], 'LeftUpLeg': [0, 0, lL], 'RightUpLeg': [0, 0, -lR]})
    A, M = st.pop('A'), st.pop('M')
    res.append(dict(panel=k, crop=[int(x0), int(x1)], yaw=yaw, pitch=pitch, roll=roll, px_per_m=s, cx=cx+x0, cy=cy,
                    arm_down_L=aL, arm_down_R=aR, leg_out_L=lL, leg_out_R=lR, loss=float(L), **st, shot=shot))
    Mu = cv2.resize(M.astype(np.uint8), (w, H), interpolation=cv2.INTER_NEAREST) > 0
    Au = cv2.resize(A.astype(np.uint8), (w, H), interpolation=cv2.INTER_NEAREST) > 0
    sub = ov[:, x0:x1]
    edgeM = cv2.morphologyEx(Mu.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3))) > 0
    edgeA = cv2.morphologyEx(Au.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3))) > 0
    sub[edgeM] = (0, 0, 255); sub[edgeA] = (0, 220, 0)
    print(json.dumps({kk: v for kk, v in res[-1].items() if kk != 'shot'}), flush=True)
json.dump(res, open(out + '.json', 'w'), indent=1)
json.dump([r['shot'] for r in res], open(out + '_shots.json', 'w'), indent=1)
cv2.imwrite(out + '_overlay.png', ov)
