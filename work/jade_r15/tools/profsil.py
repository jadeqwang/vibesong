# profsil.py TAG [iters=3] : r18 profile-outline sculpt of chin + jaw underside. Midline vertices that lie on the model's outline in the two profile views are moved (in the
# profile plane only: y and z, never x) onto the drawn skin outline; the move is spread harmonically over the chin / underside zone (zero at its border).
# Edits Vb in build/TAG_fit.npz (run after geoclean.py). Debug overlay log/profsil_TAG.jpg (green = drawn outline, red = model before, yellow = after).
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr, geoclean
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz')
V0, tri_, A, N0, _sk = geoclean.topo(); V = st['Vb'].astype(np.float64); tri = S.btri.int()
zone = (np.abs(V0[:, 0]) < 0.050) & (V0[:, 1] > 1.335) & (V0[:, 1] < 1.404) & (V0[:, 2] > 0.012) & ~geoclean.zone_tongue(V0, N0, A) & (np.abs(N0).sum(1) > 0)
neck = (V0[:, 1] < 1.362) & (V0[:, 1] > 1.30) & (np.abs(V0[:, 0]) < 0.09) & (V0[:, 2] > -0.09) & ~geoclean.zone_tongue(V0, N0, A) & (np.abs(N0).sum(1) > 0)   # the whole neck column moves with its front line (posture: the drawn neck is more upright)
zone = zone | neck
mid = zone & (np.abs(V0[:, 0]) < 0.007) & (V0[:, 1] < 1.398) & (V0[:, 2] > 0.0) & ((V0[:, 1] > 1.345) | neck)
def outline(mask): m = mask.astype(np.uint8); return (m - cv2.erode(m, np.ones((3, 3), np.uint8))) > 0
dbg = {}
for it in range(int(Aa.get('iters', 3))):
    acc = np.zeros((len(V), 3)); cnt = np.zeros(len(V))
    for v in ('head_profile_l', 'head_profile_r'):
        p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt); Bn = B.cpu().numpy()
        P3 = torch.stack([tgt, tgt + 0.01 * B[0], tgt + 0.01 * B[1]]); _, px3, _ = project(P3, cam, 1024); px3 = px3.cpu().numpy(); Mi = np.linalg.inv(np.stack([(px3[1] - px3[0]) / 0.01, (px3[2] - px3[0]) / 0.01], 1))
        Vt = T(V); clip, pix, _ = project(Vt, cam, 2048); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], tri, (2048, 2048)); cov = (rast[0, ..., 3] > 0).cpu().numpy(); pix = pix.cpu().numpy() * 0.5
        t = target(v); skin = t['face'] | (t['masks']['lips'] if 'lips' in t['masks'] else False); ref_o = outline(cv2.morphologyEx(skin.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0) & (cv2.dilate(t['bg'].astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
        mo = outline(cov); dtm = cv2.distanceTransform((~mo).astype(np.uint8), cv2.DIST_L2, 5); ry, rx = np.nonzero(ref_o); rp = np.stack([rx, ry], 1).astype(np.float64)
        if it == 0: dbg[v] = (t['raw'].copy(), ref_o, cv2.resize(mo.astype(np.uint8), (1024, 1024), interpolation=cv2.INTER_AREA) > 0)
        for k in np.nonzero(mid)[0]:
            q = pix[k]; qi = (q * 2).round().astype(int).clip(0, 2047)
            if dtm[qi[1], qi[0]] > 3.0: continue                      # not on the model outline in this view
            if neck[k] and V0[k, 1] < 1.352:                       # neck front: match along the image row (the drawn neck stands well forward of the model's)
                row = np.abs(rp[:, 1] - q[1]) < 1.2
                if not row.any(): continue
                cand = rp[row]; j_ = int(np.argmin(np.abs(cand[:, 0] - q[0])))
                if abs(cand[j_, 0] - q[0]) > 90: continue
                tgt_px = np.array([cand[j_, 0], q[1]])
            else:
                d2 = ((rp - q) ** 2).sum(1); j = int(np.argmin(d2))
                if d2[j] > 14 ** 2: continue
                tgt_px = rp[j]
            dw = (tgt_px - q) @ Mi.T; acc[k] += dw[0] * Bn[0] + dw[1] * Bn[1]; cnt[k] += 1
        if it == int(Aa.get('iters', 3)) - 1: dbg[v] = dbg[v] + (cv2.resize(mo.astype(np.uint8), (1024, 1024), interpolation=cv2.INTER_AREA) > 0,)
    fix = cnt > 0; D = np.zeros((len(V), 3)); D[fix] = acc[fix] / cnt[fix][:, None]; D[:, 0] = 0
    D = geoclean.harmonic(D, zone & ~fix, A, power=2); V = V + 0.8 * D
    print('PROFSIL iter', it, 'outline verts', int(fix.sum()), 'mean move mm %.2f max %.2f' % (np.linalg.norm(D[fix], axis=1).mean() * 1000, np.linalg.norm(D, axis=1).max() * 1000), flush=True)
st['Vb'] = V.astype(st['Vb'].dtype); np.savez(fp, **st); tiles = []
for v, (im, ro, m0, m1) in dbg.items():
    im[m0] = (0, 0, 255); im[m1] = (0, 255, 255); im[ro] = (0, 255, 0); ys, xs = np.nonzero(ro[560:800]); x0 = max(int(xs.min()) - 20, 0) if 'profile_l' in v else min(int(xs.max()) + 20, 1023) - 260
    tiles.append(cv2.resize(im[560:800, x0:x0 + 260], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
cv2.imwrite(f'{W15}/log/profsil_{TAG}.jpg', np.hstack(tiles))
