"""Fit the tee neckline loop to the DRAWN crew neckline (xcc, coordinator 12-07: round crew neck, higher and closer than the
painted V). Loop on the body surface: y(th) = a + b cos th + c cos 2th (+ d cos 3th), th from the front, left/right symmetric.
Score per view (4 turnaround panels, posed with the panel shots): the drawn neckline = topmost tee pixel (class 2) in columns
where skin (class 1) sits directly above it; loop points facing the camera are compared in image y (cm).
usage: neckline.py BODY.glb CAM.json OUT.npz      (CAM = male/xcc_cam2_TAG.json, panel shots posefixed for BODY)
OUT: L (rest loop points, NB x 3), params, per-view rms; also view/neckline_TAG.jpg (drawing + fitted loop)."""
import sys, json, itertools, numpy as np, cv2, trimesh
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/dock')
import glbpose as gp, camlib as cl
from necklib import neck_loop
GLB, CAM, OUT = sys.argv[1:4]
C = np.load('seg_body_turn.npz')['cls']; IM = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/body_turn.png')
cams = json.load(open(CAM)); D = gp.load(GLB)
rest = [(m, V, F) for (n, m, V, F) in gp.posed(D, {}, names=['Body', 'CharlieBody'])]
offs = np.cumsum([0]+[len(V) for _, V, _ in rest]); Vr = np.vstack([V for _, V, _ in rest]); Fr = np.vstack([F+o for (_, _, F), o in zip(rest, offs)])
tm = trimesh.Trimesh(Vr, Fr, process=False)
NB = 96; TH = (np.arange(NB)+0.5)/NB*2*np.pi-np.pi; YS = np.arange(1.20, 1.375, 0.0025)
# surface grid (th, y): farthest radial hit from the neck axis
czs = []
for y in YS:
    try: czs.append(neck_loop(Vr, Fr, min(y, 1.355), xmax=0.08)['c'][2])
    except Exception: czs.append(np.nan)
czs = np.array(czs); ok = ~np.isnan(czs); czs = np.interp(YS, YS[ok], czs[ok])
org = np.array([[0, y, cz] for y, cz in zip(YS, czs) for _ in TH]); dr = np.array([[np.sin(t), 0, np.cos(t)] for _ in YS for t in TH])
loc, ri, ti = tm.ray.intersects_location(org, dr, multiple_hits=True)
dd = np.linalg.norm(loc-org[ri], axis=1); best = np.full(len(org), -1.0); tri = np.zeros(len(org), int); P = np.zeros((len(org), 3))
for a, c_, t_, e in zip(ri, loc, ti, dd):
    if e < 0.16 and e > best[a]: best[a] = e; tri[a] = t_; P[a] = c_
miss = (best <= 0).reshape(len(YS), NB); print('missed per row', {round(float(YS[i]), 4): int(miss[i].sum()) for i in range(len(YS)) if miss[i].any()})
sys.exit(0) if '--probe' in sys.argv else None
bc = trimesh.triangles.points_to_barycentric(Vr[Fr[tri]], P)
GR = P.reshape(len(YS), NB, 3)
views = []
for r in cams:
    cam = (r['yaw'], r['pitch'], r['roll'], r['px_per_m'], r['cx'], r['cy']); s = r['px_per_m']
    pz = gp.posed(D, r['shot'].get('pose', {}), names=['Body', 'CharlieBody']); Vp = np.vstack([V for (_, _, V, _) in pz])
    Pp = np.einsum('nk,nkj->nj', bc, Vp[Fr[tri]]); uv = cl.project(Pp, *cam).reshape(len(YS), NB, 2)
    xa, ya = cl.cam_axes(r['yaw'], r['pitch'], r['roll']); f = np.cross(xa, ya)
    # facing: posed radial direction at the mid height
    rad = (Pp.reshape(len(YS), NB, 3)-np.c_[np.zeros(len(YS)), YS, czs][:, None, :]); rad[..., 1] = 0
    rad /= np.linalg.norm(rad, axis=2, keepdims=True); face = (rad @ f) > 0.35
    # drawn neckline
    x0, x1 = r['crop']; hc = cl.project(np.array([[0, 1.45, 0]]), *cam)[0]; ych = cl.project(np.array([[0, 1.37, 0.09]]), *cam)[0][1]
    top = {}
    for x in range(int(hc[0]-0.12*s), int(hc[0]+0.12*s)):
        col = C[int(ych):int(ych+0.2*s), x]; t = np.flatnonzero(col == 2)
        if len(t) and t[0] >= 2 and (col[max(t[0]-3, 0):t[0]] == 1).any(): top[x] = t[0]+int(ych)
    views.append(dict(uv=uv, face=face, top=top, s=s, cam=cam, r=r))
def loop_y(p):
    a, b, c, d = p; return a+b*np.cos(TH)+c*np.cos(2*TH)+d*np.cos(3*TH)
def interp_grid(G, yl):   # G (len(YS), NB, k) -> per th at yl
    k = np.clip((yl-YS[0])/(YS[1]-YS[0]), 0, len(YS)-1.001); i = k.astype(int); t = (k-i)[:, None]
    return G[i, np.arange(NB)]*(1-t)+G[i+1, np.arange(NB)]*t
def score(p, detail=False):
    yl = loop_y(p); tot, n, per = 0.0, 0, []
    for v in views:
        uv = interp_grid(v['uv'], yl); fc = interp_grid(v['face'][..., None].astype(float), yl)[:, 0] > 0.5
        e = []
        for (x, y), f_ in zip(uv, fc):
            xi = int(round(x))
            if f_ and xi in v['top']: e.append((y-v['top'][xi])/v['s']*100)
        e = np.array(e); per.append((round(float(np.sqrt((e**2).mean())), 2) if len(e) else None, round(float(e.mean()), 2) if len(e) else None, len(e)))
        wv = 2.0 if v['r']['panel'] in (0, 3) else 1.0
        if len(e): tot += wv*(e**2).sum(); n += wv*len(e)
    return (tot/max(n, 1), per) if detail else tot/max(n, 1)+(0 if n > 60 else 1e3)
CT = np.radians([0, 30, 60, 90, 120, 150, 180])
def loop_y(p):
    if len(p) == 4:
        a, b, c, d = p; return a+b*np.cos(TH)+c*np.cos(2*TH)+d*np.cos(3*TH)
    from scipy.interpolate import CubicSpline
    cs = CubicSpline(np.r_[-CT[::-1], CT[1:]], np.r_[np.asarray(p)[::-1], np.asarray(p)[1:]]); return cs(np.abs(TH))
best = None
for p in itertools.product(np.arange(1.25, 1.35, 0.005), np.arange(-0.05, 0.021, 0.005), np.arange(-0.03, 0.031, 0.005), (-0.01, 0.0, 0.01)):
    sc = score(p)
    if best is None or sc < best[0]: best = (sc, p)
p = np.array(best[1])
for it in range(3):   # local refine incl. d
    for k, st in ((0, .001), (1, .001), (2, .001), (3, .002)):
        for dlt in (-st, st):
            q = p.copy(); q[k] += dlt
            while score(q) < score(p): p = q.copy(); q = p.copy(); q[k] += dlt
p4 = p; p = np.array([loop_y(p4)[np.argmin(np.abs(TH-t))] for t in CT])
print('coarse', np.round(p4, 4).tolist(), score(p4, True))
for it in range(6):
    for k in range(len(p)):
        for dlt in (-0.001, 0.001):
            q = p.copy(); q[k] += dlt
            while score(q) < score(p) and abs(q[k]-p[k]) < 0.05: p = q.copy(); q = p.copy(); q[k] += dlt
from scipy.optimize import minimize
for it in range(3):
    p = minimize(score, p, method='Nelder-Mead', options=dict(initial_simplex=np.vstack([p]+[p+0.006*np.eye(len(p))[k] for k in range(len(p))]), xatol=2e-4, fatol=1e-4, maxiter=3000)).x
sc, per = score(p, True); yl = loop_y(p)
L = interp_grid(GR, yl)
print('NECKLINE params a b c d', np.round(p, 4).tolist(), 'rms_cm', round(float(np.sqrt(sc)), 2), 'per view (rms, mean, n)', per)
print('  loop y front %.3f side %.3f back %.3f' % (yl[np.argmin(np.abs(TH))], yl[np.argmin(np.abs(TH-np.pi/2))], yl[0]))
np.savez(OUT, L=L, params=p, TH=TH, yl=yl)
tiles = []
for v in views:
    im = IM.copy(); uv = interp_grid(v['uv'], yl); fc = interp_grid(v['face'][..., None].astype(float), yl)[:, 0] > 0.5
    for (x, y) in v['top'].items(): cv2.circle(im, (x, y), 1, (0, 200, 0), -1)
    for k in range(NB):
        if fc[k] and fc[(k+1) % NB]: cv2.line(im, tuple(np.int32(uv[k])), tuple(np.int32(uv[(k+1) % NB])), (230, 90, 0), 1)
    s = v['s']; hc = cl.project(np.array([[0, 1.45, 0]]), *v['cam'])[0]
    t = im[int(hc[1]):int(hc[1]+0.3*s), int(hc[0]-0.17*s):int(hc[0]+0.17*s)]; tiles.append(cv2.resize(t, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
h = min(t.shape[0] for t in tiles); cv2.imwrite(OUT.replace('.npz', '.jpg'), np.hstack([t[:h] for t in tiles]))
