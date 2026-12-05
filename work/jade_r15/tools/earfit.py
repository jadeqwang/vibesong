# earfit.py TAG : r17 ear placement. Each ear is moved as a piece (shift + turn + uniform scale in the profile plane, soft 3-5 cm grab around the ear) so its rear
# outline (helix, lobe) lies on the drawn ear outline of that side's profile turnaround (skin/hair boundary). Placement only: the ear's own modelling is untouched.
# Edits Vb in build/TAG_fit.npz (original kept once as TAG_fit_preear.npz). Debug overlay: log/earfit_TAG.jpg (green = drawn outline, red = before, yellow = after).
import sys, os, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; fp = f'{W15}/build/{TAG}_fit.npz'; bk = f'{W15}/build/{TAG}_fit_preear.npz'
if not os.path.exists(bk): shutil.copy(fp, bk)
st = dict(np.load(bk)); S = Scene(f'{W15}/build/r13d_base.npz'); V = st['Vb'].copy(); tri = S.btri.long().cpu().numpy(); skin_t = (S.tri_inner < 0.5).cpu().numpy(); dbg = []
_e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); _l = np.linalg.norm(V[_e[:, 0]] - V[_e[:, 1]], axis=1); _sum = np.zeros(len(V)); _cnt = np.zeros(len(V))
np.add.at(_sum, _e[:, 0], _l); np.add.at(_cnt, _e[:, 0], 1); np.add.at(_sum, _e[:, 1], _l); np.add.at(_cnt, _e[:, 1], 1); EL = _sum / np.maximum(_cnt, 1)   # mean edge length at each vertex
def sstep(a, b_, x): tt = np.clip((x - a) / (b_ - a), 0, 1); return tt * tt * (3 - 2 * tt)
for side, v in ((1, 'head_profile_l'), (-1, 'head_profile_r')):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    t = target(v); Bn = B.cpu().numpy()
    P3 = torch.stack([tgt, tgt + 0.01 * B[0], tgt + 0.01 * B[1]]); _, px3, _ = project(P3, cam, 1024); px3 = px3.cpu().numpy(); M = np.stack([(px3[1] - px3[0]) / 0.01, (px3[2] - px3[0]) / 0.01], 1); Mi = np.linalg.inv(M)
    xs = V[:, 0] * side; _, pix, _ = project(T(V), cam, 1024); pix = pix.cpu().numpy()
    # the ear = what stands more than 4 mm proud of the side of the head (side depth map minus its grey opening with a kernel wider than an ear)
    Vt = T(V); fn = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]]); ft = torch.tensor(tri[skin_t & ((fn @ Bn.T)[:, 2] > 0)], device=DEV).int(); clip, _, _ = project(Vt, cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], ft, (1024, 1024)); qz = ((Vt - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, ft); cov = (rast[0, ..., 3] > 0).cpu().numpy(); zb = zb[0, ..., 0].cpu().numpy()
    zf = np.where(cov, zb, zb[cov].min()).astype(np.float32); bump = zf - cv2.morphologyEx(zf, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (95, 95)))
    _, pe, _ = project(T(np.array([[side * 0.08, 1.455, -0.01]], np.float32)), cam, 1024); pe = pe[0].cpu().numpy(); yy, xx = np.mgrid[0:1024, 0:1024]
    em = ((bump > 0.004) & cov & ((xx - pe[0]) ** 2 + (yy - pe[1]) ** 2 < 95 ** 2)).astype(np.uint8); nl, lab, stats, _ = cv2.connectedComponentsWithStats(em); mask = (lab == 1 + int(np.argmax(stats[1:, 4]))).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); cs, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); mc = max(cs, key=len).reshape(-1, 2).astype(np.float32)
    my_, mx_ = np.nonzero(mask); c2 = np.array([mx_.mean(), my_.mean()]); core = xs > 0.07
    wimg = cv2.GaussianBlur(cv2.dilate(mask, np.ones((15, 15), np.uint8)).astype(np.float32), (0, 0), 7); print('EARFIT', v, 'ear mask px', int(mask.sum()), 'centre', c2.round(0), flush=True)
    back = np.sign(pix[core][:, 0].mean() - pix[(xs > 0.03) & (V[:, 2] > 0.06)][:, 0].mean())   # image direction towards the back of the head
    w0 = mc[:, 0].max() - mc[:, 0].min(); mcr = mc[(mc[:, 0] - c2[0]) * back > -0.15 * w0]                                # rear ~65 % of the ear outline (the front edge of the cut is not an outline)
    skin = t['face'].astype(np.uint8); hair = cv2.dilate(t['other'].astype(np.uint8), np.ones((3, 3), np.uint8)); edge = ((skin - cv2.erode(skin, np.ones((3, 3), np.uint8))) > 0) & (hair > 0)
    win = np.zeros_like(edge); x0 = int(c2[0] - 75); x1 = int(c2[0] + 75); y0 = int(c2[1] - 85); y1 = int(c2[1] + 85); win[max(y0, 0):y1, max(x0, 0):x1] = True; edge &= win
    dt = cv2.distanceTransform((~edge).astype(np.uint8), cv2.DIST_L2, 5); ey, ex = np.nonzero(edge); ep = np.stack([ex, ey], 1).astype(np.float32)
    best = None
    for s_ in np.arange(0.85, 1.36, 0.05):
        for r_ in np.radians(np.arange(-12, 13, 4)):
            R = np.array([[np.cos(r_), -np.sin(r_)], [np.sin(r_), np.cos(r_)]]); q0 = (mcr - c2) @ R.T * s_ + c2
            for tx in range(-16, 17, 2):
                for ty in range(-16, 17, 2):
                    q = q0 + [tx, ty]; qi = np.clip(q.round().astype(int), 0, 1023); f = dt[qi[:, 1], qi[:, 0]].clip(max=12).mean()
                    d2 = ((ep[::4, None] - q[None, ::3]) ** 2).sum(-1).min(1) ** 0.5; rv = np.sort(d2)[:int(len(d2) * 0.5)].mean()   # reverse, best half of the drawn edge (sideburn edges ignored)
                    cst = f + rv + 0.02 * (abs(tx) + abs(ty)) + 2.0 * abs(s_ - 1)
                    if best is None or cst < best[0]: best = (cst, s_, r_, tx, ty, f, rv)
    cst, s_, r_, tx, ty, f, rv = best; R = np.array([[np.cos(r_), -np.sin(r_)], [np.sin(r_), np.cos(r_)]])
    q0i = np.clip(mcr.round().astype(int), 0, 1023); print('EARFIT', v, 'outline error before %.1f px  after %.1f px | scale %.2f turn %.0f deg shift %d,%d px' % (dt[q0i[:, 1], q0i[:, 0]].clip(max=12).mean(), f, s_, np.degrees(r_), tx, ty), flush=True)
    pi_ = np.clip(pix.round().astype(int), 0, 1023); w = wimg[pi_[:, 1], pi_[:, 0]] * (xs > 0.045)   # nothing in front of the ear moves (cheek, jaw line stay)
    npx = (pix - c2) @ R.T * s_ + c2 + [tx, ty]; dab = (npx - pix) @ Mi.T; V = V + w[:, None] * (dab[:, :1] * Bn[0][None] + dab[:, 1:2] * Bn[1][None])
    im = t['raw'].copy(); im[edge] = (0, 255, 0); cv2.polylines(im, [mc.astype(np.int32)], True, (0, 0, 255), 1); cv2.polylines(im, [((mc - c2) @ R.T * s_ + c2 + [tx, ty]).astype(np.int32)], True, (0, 255, 255), 1)
    dbg.append(cv2.resize(im[max(y0, 0):y1, max(x0, 0):x1], (450, 510), interpolation=cv2.INTER_CUBIC))
st['Vb'] = V.astype(st['Vb'].dtype); np.savez(fp, **st); cv2.imwrite(f'{W15}/log/earfit_{TAG}.jpg', np.hstack(dbg))
