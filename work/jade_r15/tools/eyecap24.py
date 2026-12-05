# eyecap24.py TAG [solve=1] [z0=mm,mm t=,  ty=,] [rb=1.9] [zmax=0.3] [gaze0=1] [views=head_q34_l,head_q34_r] : r23 eyes (Jade). THE 3/4 IRIS IN THE MODEL (replaces the Godot-only
# iris warp of r22). Finding (tmp/r24_eyes/drawnlimb.py): the drawn limbus is ~0.97-1.02 x the front width on the NEAR eye of each 3/4 drawing and ~0.88 x on the FAR eye, mean =
# cos(yaw): exactly what a PLANAR iris whose normal is turned ~10 deg outwards (temporally) on each eye shows; and its centre sits where an iris at another DEPTH would be.
# What: the iris zone of each eyeball becomes a height field over the front view: every eye vertex within rb limbus radii of the iris centre moves ALONG THE EYE AXIS by
# f(rho) * (z0 + t * x_temporal + ty * y_up) (f = 1 inside 1.1 radii, smooth to 0 at rb). The eyeball texture is projected from the front drawing onto the eyeball as built
# (eyeauth20), so the front view does not change; the 3/4 views get the drawn limbus by real geometry, in any engine. z0 / t / ty per eye are solved so the projected limbus
# (centre x, half width, bottom) lands on the drawn one in the 3/4 drawings, with the neutral gaze (gaze0=1: those views then need NO per-view gaze; the fitted gaze_* of the
# solved views are set to the front gaze, old ones kept as g24_*). Protrusion is capped (zmax mm in front of the original surface: the lids and the blink must still cover it).
# Writes dcap (per eye vertex, rest pose, metres) into build/TAG_eyepiv.npz (read by fitlib.Scene.eyes when present). Run AFTER eyepiv21 and before the lid tools. Debug log/eyecap24_TAG.jpg.
import sys, os, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tmp/r24_eyes')
from fitlib import *
from scipy.optimize import least_squares
import eyelib20, eyelimb24
TAG = sys.argv[1]; A = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fp = f'{W15}/build/{TAG}_fit.npz'; pp = os.environ['E21_PIV']; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz')
VW = A.get('views', 'head_q34_l,head_q34_r').split(','); RB = float(A.get('rb', 1.9)); ZMAX = float(A.get('zmax', 0.3)) / 1000; GAZE0 = A.get('gaze0', '1') == '1'
pz = dict(np.load(pp)); pz.pop('dcap', None); np.savez(pp, **pz)   # start from the plain eyeball
for k in [k for k in st if k.startswith('g24_')]: st['gaze_' + k[4:]] = st.pop(k)   # re-run: original gazes back
side = S.eye_side > 0.5; sides = [side, ~side]; piv = T(pz['piv']); g0 = T(st['gaze_head_front'])
def cam_of(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt), B
X0 = S.eyes(T(st['ec']), T(st['es']), g0)   # rest = front gaze
etr = S.etri.long(); bc = torch.tensor([[a, b, 1 - a - b] for a in np.linspace(0.02, 0.96, 9) for b in np.linspace(0.02, 0.96, 9) if a + b < 0.99], dtype=torch.float32, device=DEV)
D0 = (X0[etr][:, None] * bc[None, :, :, None]).sum(2).reshape(-1, 3); Dside = side[etr[:, 0]].repeat_interleave(len(bc))   # dense surface samples
vF = 'head_front'; camF, BF = cam_of(vF); _, pF, _ = project(D0, camF, 1024); pF = pF[:, :2]; rawF = target(vF)['raw']; lmF = np.load(f'{W15}/metric/ref/{vF}_mp.npy')
def eye_of(DI, pts):
    cs = [pts[Dside].mean(0).cpu().numpy()[:2], pts[~Dside].mean(0).cpu().numpy()[:2]]; return [int(np.argmin([np.hypot(d[0] - c[0], d[1] - c[1]) for d in DI])) for c in cs]
EF = eyelimb24.limbus(rawF, lmF); iF = eye_of(EF, pF); facing = ((D0 - torch.where(Dside[:, None], piv[0][None], piv[1][None])) @ BF[2]) > 0
frame = []; ring = []; disc = []
for e in range(2):
    cx, cy, rx, ry = EF[iF[e]]; rq = torch.sqrt(((pF[:, 0] - cx) / rx) ** 2 + ((pF[:, 1] - cy) / ry) ** 2); m = (Dside if e == 0 else ~Dside) & facing
    sel = m & (rq > 0.97) & (rq < 1.03); rg = D0[sel]; _pr = pF[sel]; _an = torch.floor((torch.atan2(_pr[:, 1] - cy, _pr[:, 0] - cx) + np.pi) / (2 * np.pi) * 36).clamp(0, 35).long(); _d = rg @ BF[2]
    _mx = torch.full((36,), -1e9, device=DEV).scatter_reduce(0, _an, _d, 'amax'); rg = rg[_d > _mx[_an] - 0.0005]; c = (rg.max(0).values + rg.min(0).values) / 2   # outermost layer only (the eye mesh has inner shells)
    a = F.normalize(c - piv[e], dim=0); u = torch.tensor([1.0, 0, 0], device=DEV); u = F.normalize(u - (u @ a) * a, dim=0)
    if (c[0] - (piv[0][0] + piv[1][0]) / 2) < 0: u = -u   # u = temporal (away from the nose)
    w = torch.linalg.cross(a, u); R = float(torch.sqrt(((rg - c) @ u) ** 2 + ((rg - c) @ w) ** 2).median()); frame.append((c, a, u, w, R)); ring.append(rg)
    print(f'EYECAP24 {TAG} eye{e}: front limbus px ({cx:.1f}, {cy:.1f}) rx {rx:.1f} ry {ry:.1f}; 3D radius mm {R * 1000:.2f}; axis {np.round(a.cpu().numpy(), 3)}; ring samples {len(rg)}', flush=True)
def field(P, e, z0, t, ty):
    c, a, u, w, R = frame[e]; q = P - c; x = q @ u; y = q @ w; rho = torch.sqrt(x * x + y * y) / R; f = torch.clamp((RB - rho) / (RB - 1.1), 0, 1); f = f * f * (3 - 2 * f)
    f = f * ((q @ a) > -1.5 * R)   # front of the eyeball only
    return (f * (z0 + t * x + ty * y))[:, None] * a[None]
def pose(P, e, g):
    R = rot_xy(g[0], g[1]); return (P - piv[e]) @ R.T + piv[e]
# drawn targets
tg = {}
for v in VW + [x for x in ('head_q34_high', 'head_q34_low') if x not in VW]:
    raw = target(v)['raw']; E = eyelimb24.limbus(raw, np.load(f'{W15}/metric/ref/{v}_mp.npy')); cam, B = cam_of(v); _, pv, _ = project(S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v]))[etr[:, 0]].repeat_interleave(len(bc), 0), cam, 1024); iV = eye_of(E, pv[:, :2]); tg[v] = (cam, [E[iV[0]], E[iV[1]]], raw)
def meas(v, e, prm, g):
    _, px, _ = project(pose(ring[e] + field(ring[e], e, *prm), e, g), tg[v][0], 1024); x, y = px[:, 0], px[:, 1]; return (x.max() + x.min()) / 2, (x.max() - x.min()) / 2, y.max()
NV = list(tg); G0 = {v: st['gaze_' + v].astype(np.float64) for v in NV}
def unpack(p):
    """p = [t0, t1, (gaze pitch, yaw) per view]; z0 follows from the protrusion cap: the plane's highest point over 1.1 R sits zmax in front of the old surface (recess only)"""
    prm = [((ZMAX - 1.1 * frame[e][4] * abs(p[e])) if not FIXZ else FIXZ[e], p[e], 0.0) for e in range(2)]; gz = {v: T(np.asarray(p[2 + 2 * i:4 + 2 * i], np.float32)) for i, v in enumerate(NV)}; return prm, gz
def resid(p):
    prm, gz = unpack(p); r = []
    for v in NV:
        for e in range(2):
            cx, hw, yb = meas(v, e, prm[e], gz[v]); E = tg[v][1][e]; r += [float(cx) - E[0], 2 * (float(hw) - E[2]), float(yb) - (E[1] + E[3])]
    return np.array(r)
def report(lbl, p):
    prm, gz = unpack(p)
    for v in NV:
        for e in range(2):
            cx, hw, yb = meas(v, e, prm[e], gz[v]); E = tg[v][1][e]
            print(f'EYECAP24 {lbl:6s} {v:14s} eye{e}: model cx {float(cx):6.1f} hw {float(hw):4.1f} bottom {float(yb):6.1f} | drawn {E[0]:6.1f} {E[2]:4.1f} {E[1] + E[3]:6.1f} | d {float(cx) - E[0]:+5.1f} {float(hw) - E[2]:+5.1f} {float(yb) - (E[1] + E[3]):+5.1f}', flush=True)
FIXZ = None; TFIX = [float(x) for x in A['t'].split(',')] if 't' in A else None
p0 = np.concatenate([[0, 0]] + [G0[v] for v in NV]); report('plain', p0)
# stage 0 (reported only): gaze alone on the plain eyeball
lo = np.array([-0.5, -0.5] + [-0.5, -0.5] * len(NV)); hi = -lo
r0 = least_squares(resid, p0, bounds=(np.r_[[-1e-9, -1e-9], lo[2:]], np.r_[[1e-9, 1e-9], hi[2:]]), diff_step=1e-3); report('gaze', r0.x); print('EYECAP24 gaze-only rms px %.2f' % np.sqrt((r0.fun ** 2).mean()))
if TFIX: lo[:2] = np.array(TFIX) - 1e-9; hi[:2] = np.array(TFIX) + 1e-9
r = least_squares(resid, np.clip(r0.x + np.r_[[-0.1, -0.1], np.zeros(2 * len(NV))] * (0 if TFIX else 1), lo, hi), bounds=(lo, hi), diff_step=1e-3); p = r.x; report('fit', p); print('EYECAP24 tilt+gaze rms px %.2f' % np.sqrt((r.fun ** 2).mean()))
prm, gz = unpack(p)
for e in range(2): print(f'EYECAP24 {TAG} eye{e}: iris plane normal turned {np.degrees(np.arctan(-prm[e][1])):+.1f} deg temporal (t {prm[e][1]:+.3f}), z0 mm {prm[e][0] * 1000:+.2f}; limbus depth nasal / temporal edge mm {(prm[e][0] - frame[e][4] * prm[e][1]) * 1000:+.2f} / {(prm[e][0] + frame[e][4] * prm[e][1]) * 1000:+.2f}')
new = {}
for v in NV: new[v] = gz[v].cpu().numpy(); print(f'EYECAP24 {TAG} gaze {v}: {np.degrees(G0[v]).round(2)} -> {np.degrees(new[v]).round(2)} deg')
p = np.array([prm[0][0] * 1000, prm[0][1], 0, prm[1][0] * 1000, prm[1][1], 0])
if A.get('dry') == '1': sys.exit(0)
dcap = torch.zeros_like(X0)
for e in range(2): dcap = torch.where(sides[e][:, None], field(X0, e, p[3 * e] / 1000, p[3 * e + 1], p[3 * e + 2]), dcap)
pz['dcap'] = dcap.cpu().numpy().astype(np.float32); pz['cap24'] = p.astype(np.float32); np.savez(pp, **pz)
for v, g in new.items(): st['g24_' + v] = st['gaze_' + v]; st['gaze_' + v] = np.asarray(g, np.float32)
np.savez(fp, **st); print(f'EYECAP24 {TAG} done: verts moved {int((dcap.norm(dim=1) > 1e-5).sum())} max mm {float(dcap.norm(dim=1).max()) * 1000:.2f}; gazes set {list(new)}')
