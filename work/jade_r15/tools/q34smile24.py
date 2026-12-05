# q34smile24.py TAG : r23 eyes (Jade). The 3/4 SMILE shot (drawing head_q34_smile; never built before). Camera = the q34_l camera re-solved on the drawing's face landmarks with
# x_smile = 1 (yaw / pitch / roll / size / shift; landmark points of the fitted head, as fit_expr.py), gaze = both eyes on the drawn limbus centres (tools/eyelimb24.py), eyeball
# as built (E21_PIV with dcap if present). Writes build/TAG_q34smile_shots.json (one shot 'head_q34_smile', shapes x_smile 1) for `metric/run15.py TAG build/TAG_q34smile_shots.json`.
import sys, os, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
from scipy.optimize import least_squares
import eyelimb24
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); v = 'head_q34_smile'; base = 'head_q34_l'
xk = np.load(f'{W15}/build/{TAG}_xkeys.npz'); Vb = T(st['Vb']) + T(xk['x_smile']); att = dict(np.load(f'{W15}/build/r13d_att.npz')); att_tri = T(att['tri'], torch.int64); att_b = T(att['bary'])
lmd = np.load(f'{W15}/metric/ref/{v}_mp.npy')[:, :2]; raw = target(v)['raw']; sel = np.asarray(LM_GEO); tv = S.btri[att_tri]; P = (Vb[tv] * att_b[:, :, None]).sum(1)[torch.as_tensor(sel, device=DEV)]
T0 = T(st['camt_' + base]); p0 = st['cam_' + base].astype(np.float64)
def cam_of(p):
    p = T(np.asarray(p, np.float32)); B = cam_basis(p[0], p[1], p[2]); return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T0 + p[4] * B[0] + p[5] * B[1])
def fr(p):
    _, pix, _ = project(P, cam_of(p), 1024); r = (pix[:, :2].cpu().numpy() - lmd[sel]); return np.clip(r, -8, 8).reshape(-1)
r = least_squares(fr, p0, diff_step=1e-3)
if os.environ.get('E27_QCAM'):   # r24 eyes: the clipped-residual camera solve has local minima (ue1: yaw 20.8 -> 5.4, rms 5.6, where u1 found 23.2, rms 4.0, after a sub-mm lid change): multi-start over yaw offsets, keep the lowest cost; unset = q10b
    for dy_ in (-8, -4, 4, 8):
        q_ = p0.copy(); q_[0] += np.radians(dy_); r2_ = least_squares(fr, q_, diff_step=1e-3)
        if r2_.cost < r.cost: r = r2_
p = r.x; cam = cam_of(p)
print(f'Q34SMILE24 {TAG} camera yaw/pitch/roll deg {np.degrees(p0[:3]).round(1)} -> {np.degrees(p[:3]).round(1)}, size {np.exp(p0[3]):.3f} -> {np.exp(p[3]):.3f}; landmark rms px {np.sqrt((fr(p0) ** 2).mean()):.2f} -> {np.sqrt((r.fun ** 2).mean()):.2f}', flush=True)
# gaze on the drawn limbus (centre x, bottom) of both eyes
E = eyelimb24.limbus(raw, np.load(f'{W15}/metric/ref/{v}_mp.npy')); side = S.eye_side > 0.5; pz = np.load(os.environ['E21_PIV']); piv = T(pz['piv']); g0 = T(st['gaze_head_front']); X0 = S.eyes(T(st['ec']), T(st['es']), g0)
camF = dict(zip(('yaw', 'pitch', 'roll'), T(st['cam_head_front'])[:3])); pf = T(st['cam_head_front']); BF = cam_basis(pf[0], pf[1], pf[2]); camF = dict(yaw=pf[0], pitch=pf[1], roll=pf[2], size=torch.exp(pf[3]), target=T(st['camt_head_front']) + pf[4] * BF[0] + pf[5] * BF[1])
etr = S.etri.long(); bc = torch.tensor([[a, b, 1 - a - b] for a in np.linspace(0.02, 0.96, 9) for b in np.linspace(0.02, 0.96, 9) if a + b < 0.99], dtype=torch.float32, device=DEV)
D0 = (X0[etr][:, None] * bc[None, :, :, None]).sum(2).reshape(-1, 3); Ds = side[etr[:, 0]].repeat_interleave(len(bc)); _, pF, _ = project(D0, camF, 1024); pF = pF[:, :2]
EF = eyelimb24.limbus(target('head_front')['raw'], np.load(f'{W15}/metric/ref/head_front_mp.npy'))
def eye_of(DI, pts): return [int(np.argmin([np.hypot(d[0] - c[0], d[1] - c[1]) for d in DI])) for c in [pts[Ds].mean(0).cpu().numpy()[:2], pts[~Ds].mean(0).cpu().numpy()[:2]]]
iF = eye_of(EF, pF); ring = []
for e in range(2):
    cx, cy, rx, ry = EF[iF[e]]; rq = torch.sqrt(((pF[:, 0] - cx) / rx) ** 2 + ((pF[:, 1] - cy) / ry) ** 2); m = (Ds if e == 0 else ~Ds) & (((D0 - piv[e]) @ BF[2]) > 0); ring.append(D0[m & (rq > 0.97) & (rq < 1.03)])
_, pv, _ = project(D0, cam, 1024); iV = eye_of(E, pv[:, :2])
def meas(e, g):
    R = rot_xy(g[0], g[1]); _, px, _ = project((ring[e] - piv[e]) @ R.T + piv[e], cam, 1024); x, y = px[:, 0], px[:, 1]; return float((x.max() + x.min()) / 2), float((x.max() - x.min()) / 2), float(y.max())
def fg(g):
    out = []
    for e in range(2): cx, hw, yb = meas(e, T(np.asarray(g, np.float32))); out += [cx - E[iV[e]][0], yb - (E[iV[e]][1] + E[iV[e]][3])]
    return np.array(out)
rg = least_squares(lambda x: fg(x - 1), np.ones(2), diff_step=1e-3); g = rg.x - 1   # shifted so the finite-difference step is not zero at gaze 0
for e in range(2): cx, hw, yb = meas(e, T(g.astype(np.float32))); print(f'Q34SMILE24 {TAG} eye{e}: limbus model cx {cx:.1f} hw {hw:.1f} bottom {yb:.1f} | drawn {E[iV[e]][0]:.1f} {E[iV[e]][2]:.1f} {E[iV[e]][1] + E[iV[e]][3]:.1f}')
ns = [x for x in json.load(open(f'{W15}/build/{TAG}_shots.json')) if x['name'] == base][0]
B = cam_basis(cam['yaw'], cam['pitch'], cam['roll']); s = dict(ns, name=v, yaw=float(np.degrees(p[0])), pitch=float(np.degrees(p[1])), roll=float(np.degrees(p[2])), target=[float(x) for x in cam['target'].cpu().numpy()], ortho=float(np.exp(p[3])), shapes={'x_smile': 1.0}, gaze=[float(x) for x in np.degrees(g)])
json.dump([s], open(f'{W15}/build/{TAG}_q34smile_shots.json', 'w'), indent=1); print(f'Q34SMILE24 {TAG} done: gaze deg {np.degrees(g).round(2)} residual px {rg.fun.round(1)}; neutral q34_l shot was yaw {ns["yaw"]:.1f} ortho {ns["ortho"]:.3f} target {np.round(ns["target"], 4)} -> yaw {s["yaw"]:.1f} ortho {s["ortho"]:.3f} target {np.round(s["target"], 4)}')
