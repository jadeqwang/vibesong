# eyepiv21.py TAG : r21 eyes. FINDING: the eye mesh is a cap of a 23 mm sphere, but it turned about its centroid ec, 13.6 mm IN FRONT of the sphere centre (9 mm behind the
# surface): a 15 deg gaze turn swings the cap edge ~4 mm forward through lids and cards (= the "gaze fragility"), and the three drawn views (yaw -9/+6/+10 deg) each had another
# eyeball surface. Here: pivot = the sphere centre at the fitted FRONT gaze, rest pose = front gaze baked in (gaze 0 = the front drawing's look); every other fitted gaze is
# re-solved so the iris centre stays where it was. Writes build/TAG_eyepiv.npz (piv, grest; read by fitlib.Scene.eyes and apply_fit when env E21_PIV points at it) and the new
# gaze_* into build/TAG_fit.npz (old ones kept as og_*). Run with E21_PIV unset or pointing at a file that does not exist yet.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
from scipy.optimize import least_squares
TAG = sys.argv[1]; fp = f'{W15}/build/{TAG}_fit.npz'; pp = f'{W15}/build/{TAG}_eyepiv.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz')
if os.path.exists(pp): os.remove(pp)
if any(k.startswith('og_') for k in st): st.update({'gaze_' + k[3:]: st[k] for k in st if k.startswith('og_')})   # re-run: start from the original gazes
ec, es = T(st['ec']), T(st['es']); g0 = st['gaze_head_front'].astype(np.float32); R0 = rot_xy(*T(g0)); side = [S.eye_side > 0.5, S.eye_side < 0.5]
piv = torch.stack([(S.sc0[i] - S.ec0[i]) * es[i] @ R0.T + ec[i] for i in range(2)]); X0 = S.eyes(ec, es, T(g0))
cap = torch.zeros(len(S.E0), dtype=torch.bool, device=S.E0.device)
for i in range(2):   # iris zone = rest vertices within 7 mm of the eye axis (front of the cap)
    d = (S.E0 - S.ec0[i]); cap |= side[i] & (d[:, :2].norm(dim=1) < 0.007 / 1.0) & (d[:, 2] > 0)
def newpose(g):
    R = rot_xy(*T(np.asarray(g, np.float32))); out = X0.clone()
    for i in range(2): out = torch.where(side[i][:, None], (X0 - piv[i]) @ R.T + piv[i], out)
    return out
new = {}
for k in [k for k in st if k.startswith('gaze_')]:
    old = S.eyes(ec, es, T(st[k])); f = lambda g: (newpose(g)[cap] - old[cap]).mean(0).cpu().numpy() * 1000
    r = least_squares(f, (st[k] - g0) * 0.4); new[k] = r.x.astype(np.float32); sw = (newpose(r.x) - X0).norm(dim=1).max() * 0
    print('EYEPIV21', TAG, k[5:], 'old deg', np.degrees(st[k]).round(1), '-> new deg', np.degrees(r.x).round(1), 'iris centre residual mm %.2f' % np.linalg.norm(r.fun), flush=True)
for k in new: st['og_' + k[5:]] = st[k]; st[k] = new[k]
# taper (E21_TAPER, default 0 = off; .25 tried): the cap is far wider than the lid opening and its outer edge stuck out beside the character's right eye (skin up to 10 mm behind it).
# Rest vertices that project (front camera) more than E21_TAPER0 px (17 = 7 mm = the slide of a 17 deg gaze turn) outside the drawn opening shrink towards the pivot, full by E21_TAPER1 px.
TP = float(os.environ.get('E21_TAPER', '0')); rad = np.ones(len(S.E0), np.float32)
if TP > 0:
    v = 'head_front'; raw = target(v)['raw']; lm = np.load(f'{W15}/metric/ref/{v}_mp.npy'); hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV).astype(np.float32); ns = (((hsv[..., 1] < 70) & (hsv[..., 2] > 150)) | (hsv[..., 2] < 95)).astype(np.uint8); od = np.zeros(raw.shape[:2], np.uint8)
    for ids in ([33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]):
        m = np.zeros(raw.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(lm[ids, :2]).astype(np.int32)], 1); m2 = m | (cv2.dilate(m, np.ones((7, 7), np.uint8)) & ns); n_, lab = cv2.connectedComponents(m2); od |= (lab == lab[int(lm[ids, 1].mean()), int(lm[ids, 0].mean())]).astype(np.uint8)
    dist = cv2.distanceTransform(1 - od, cv2.DIST_L2, 5); p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    _, px, _ = project(X0, cam, 1024); px = px.cpu().numpy(); d = dist[np.clip(np.round(px[:, 1]).astype(int), 0, 1023), np.clip(np.round(px[:, 0]).astype(int), 0, 1023)]
    a0, a1 = float(os.environ.get('E21_TAPER0', '17')), float(os.environ.get('E21_TAPER1', '45')); u = np.clip((d - a0) / (a1 - a0), 0, 1); rad = (1 - TP * u * u * (3 - 2 * u)).astype(np.float32)
    print('EYEPIV21', TAG, 'taper: verts shrunk', int((rad < 0.999).sum()), 'of', len(rad), 'min factor %.2f' % rad.min(), flush=True)
# E21_TUCK=1 (r21, the working variant): shrink the cap only where it NEEDS it. Rest vertices more than E21_TUCK0 px (14) outside the drawn opening that sit in front of the skin
# (front camera; skin depth = min over a 15 px neighbourhood, so it still holds when the eye turns) move towards the pivot until they are 0.8 mm behind it (factor >= .45), eased in
# by E21_TUCK1 px (30) and smoothed over the eye mesh. The lids then need only small pushes (lidcover) instead of a 10 mm bump beside the character's right eye.
if os.environ.get('E21_TUCK') == '1':
    import nvdiffrast.torch as dr
    v = 'head_front'; raw = target(v)['raw']; lm = np.load(f'{W15}/metric/ref/{v}_mp.npy'); hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV).astype(np.float32); ns = (((hsv[..., 1] < 70) & (hsv[..., 2] > 150)) | (hsv[..., 2] < 95)).astype(np.uint8); od = np.zeros(raw.shape[:2], np.uint8)
    for ids in ([33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]):
        m = np.zeros(raw.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(lm[ids, :2]).astype(np.int32)], 1); m2 = m | (cv2.dilate(m, np.ones((7, 7), np.uint8)) & ns); n_, lab = cv2.connectedComponents(m2); od |= (lab == lab[int(lm[ids, 1].mean()), int(lm[ids, 0].mean())]).astype(np.uint8)
    dist = cv2.distanceTransform(1 - od, cv2.DIST_L2, 5); p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    Vb = T(st['Vb']); tri = S.btri.long(); fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); tt = tri[(S.tri_inner < 0.5) & ((fn @ B.T)[:, 2] > 0)].int().contiguous()
    clip, _, _ = project(Vb, cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], tt, (1024, 1024)); z, _ = dr.interpolate(((Vb - tgt) @ B.T)[:, 2:3].contiguous()[None], rast, tt)
    zs = torch.where(rast[0, ..., 3] > 0, z[0, ..., 0], torch.full_like(z[0, ..., 0], 9.0)).cpu().numpy(); zs = cv2.erode(zs, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))   # nvdiffrast row 0 = image top after the y flip (as pokechk)
    _, px, _ = project(X0, cam, 1024); px = px.cpu().numpy(); iy = np.clip(np.round(px[:, 1]).astype(int), 0, 1023); ix = np.clip(np.round(px[:, 0]).astype(int), 0, 1023); d = dist[iy, ix]
    zv = ((X0 - tgt) @ B.T)[:, 2].cpu().numpy(); zp = np.zeros(len(zv)); sd = [m.cpu().numpy() for m in side]
    for i in range(2): zp[sd[i]] = float(((piv[i] - tgt) @ B.T)[2])
    zt = zs[iy, ix] - 0.0008; f = np.where((zv > zt) & (zs[iy, ix] < 8), np.clip((zt - zp) / np.maximum(zv - zp, 1e-4), 0.45, 1.0), 1.0)
    a0, a1 = float(os.environ.get('E21_TUCK0', '14')), float(os.environ.get('E21_TUCK1', '30')); u = np.clip((d - a0) / (a1 - a0), 0, 1); r_ = 1 - u * u * (3 - 2 * u) * (1 - f)
    et = S.etri.cpu().numpy(); nb = [[] for _ in r_]
    for a, b_, c_ in et: nb[a] += [b_, c_]; nb[b_] += [a, c_]; nb[c_] += [a, b_]
    for _ in range(3): r_ = np.minimum(r_, np.array([0.5 * r_[k] + 0.5 * np.mean(r_[nb[k]]) if nb[k] else r_[k] for k in range(len(r_))]))   # smooth, never less tucked than needed
    rad = (rad * r_).astype(np.float32); print('EYEPIV21', TAG, 'tuck: verts moved in', int((r_ < 0.995).sum()), 'of', len(r_), 'min factor %.2f' % r_.min(), 'per eye', [int((r_[sd[i]] < 0.995).sum()) for i in range(2)], flush=True)
np.savez(fp, **st); np.savez(pp, piv=piv.cpu().numpy(), grest=g0, rad=rad)
rr = [(X0[side[i]] - piv[i]).norm(dim=1).cpu().numpy() * 1000 for i in range(2)]
print('EYEPIV21', TAG, 'pivots', piv.cpu().numpy().round(4).tolist(), 'moved back mm', ((piv - ec).norm(dim=1) * 1000).cpu().numpy().round(1), 'surface radius mm p0/p50/p100', [np.percentile(r, [0, 50, 100]).round(1).tolist() for r in rr], flush=True)
