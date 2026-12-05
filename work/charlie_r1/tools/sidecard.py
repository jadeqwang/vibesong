# sidecard.py TAG : r17 side-eye cards (run after eyepaint.py). The drawn side-on eye of each profile turnaround (iris, white, lid rim, lashes) cut out as RGBA and
# draped over the eye as seen from that side; appended to build/TAG_lash.npz / .png. The card shader shows them only near pure profile (u offset by +1 marks them;
# vertex normal = the direction the card was drawn from). In x_blink they sink 15 mm into the head. Standard anime-game camera-angle cheat, still plain skinned geometry.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long(); RZ = 2048
lz = dict(np.load(f'{W15}/build/{TAG}_lash.npz')); atlas = cv2.imread(f'{W15}/build/{TAG}_lash.png', cv2.IMREAD_UNCHANGED); n0 = len(lz['V'])
def sstep(a, b_, x): tt = np.clip((x - a) / (b_ - a), 0, 1); return tt * tt * (3 - 2 * tt)
cards = []
for v in ('head_profile_l', 'head_profile_r'):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    t = target(v); clean = defreckle(t['raw'], t['masks'])[0]
    Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v])); fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); front_t = ((fn @ B.T)[:, 2] > 0)
    Vall = torch.cat([Vb, Ve]); tri_all = torch.cat([tri[front_t], S.etri.long() + len(Vb)]).int(); clip, _, _ = project(Vall, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], tri_all, (RZ, RZ)); qz = ((Vall - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, tri_all); zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], -9.0)).cpu().numpy()
    # pixel <-> view plane (affine, measured)
    P3 = torch.stack([tgt, tgt + 0.01 * B[0], tgt + 0.01 * B[1]]); _, px3, _ = project(P3, cam, 1024); px3 = px3.cpu().numpy(); ax = (px3[1] - px3[0]) / 0.01; ay = (px3[2] - px3[0]) / 0.01   # px per metre along B0, B1
    M = np.stack([ax, ay], 1); Mi = np.linalg.inv(M)
    # the drawn eye: the eye-interior component nearest the model's projected eye
    eye_all = t['eye_in'].astype(np.uint8); nl, lab, stats, cent = cv2.connectedComponentsWithStats(eye_all); k = 1 + int(np.argmax(stats[1:, 4])); eye1 = (lab == k).astype(np.uint8)
    eye1 = (cv2.GaussianBlur(cv2.morphologyEx(eye1, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(np.float32), (0, 0), 1.5) > 0.5).astype(np.uint8)
    dist = cv2.distanceTransform(1 - eye1, cv2.DIST_L2, 5); gray = cv2.cvtColor(clean, cv2.COLOR_BGR2GRAY).astype(np.float32)
    skl = cv2.GaussianBlur(cv2.morphologyEx(gray, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27))), (0, 0), 4)
    nohair = np.maximum(1 - cv2.dilate(t['other'].astype(np.uint8), np.ones((3, 3), np.uint8)), (dist < 8).astype(np.float32)); onface = cv2.dilate(t['face'].astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    matte = sstep(0.07, 0.22, (skl - gray) / (skl + 1e-3)) * sstep(17.0, 12.0, dist) * nohair
    alpha = np.maximum(np.maximum(matte, sstep(8.0, 3.5, dist) * nohair), eye1.astype(np.float32)) * np.maximum(onface, eye1)
    ys_, xs_ = np.nonzero(alpha > 0.02); x0 = xs_.min() - 3; x1 = xs_.max() + 4; y0 = ys_.min() - 3; y1 = ys_.max() + 4
    # grid, 1 mm, in the view plane
    stp = 0.001 * np.linalg.norm(ax); gx = np.arange(x0, x1 + stp, stp); gy = np.arange(y0, y1 + stp, stp); GX, GY = np.meshgrid(gx, gy); pg = np.stack([GX.ravel(), GY.ravel()], 1)
    ab = (pg - px3[0]) @ Mi.T; Pg0 = tgt[None] + T(ab[:, :1].astype(np.float32)) * B[0][None] + T(ab[:, 1:2].astype(np.float32)) * B[1][None]
    zs = cv2.remap(zb, (GX * RZ / 1024).astype(np.float32), (GY * RZ / 1024).astype(np.float32), cv2.INTER_NEAREST); ok = zs > -1
    zd = cv2.dilate(np.where(ok, zs, -9).astype(np.float32), np.ones((5, 5), np.uint8)); zmed = float(np.median(zs[ok])); zd = np.where(zd > -1, zd, zmed)
    zc = np.maximum(cv2.GaussianBlur(zd.astype(np.float32), (0, 0), 1.5), zd) + 0.0015
    Pg = (Pg0 + T(zc.reshape(-1, 1).astype(np.float32)) * B[2][None]).cpu().numpy()
    crop = clean[y0:y1, x0:x1]; ac = alpha[y0:y1, x0:x1].astype(np.float32); Z = 4
    rgb4 = cv2.resize(crop, None, fx=Z, fy=Z, interpolation=cv2.INTER_LANCZOS4); a4 = np.clip(cv2.GaussianBlur(cv2.resize(ac, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC), (0, 0), 1.5), 0, 1)
    uv = np.stack([np.clip((pg[:, 0] - x0) / (x1 - x0), 0.002, 0.998), 1 - np.clip((pg[:, 1] - y0) / (y1 - y0), 0.002, 0.998)], 1)
    nr_, nc_ = GX.shape; tris = []; aq = cv2.dilate(ac, np.ones((5, 5), np.uint8))
    for r in range(nr_ - 1):
        for cc in range(nc_ - 1):
            i0 = r * nc_ + cc; i1 = i0 + 1; i2 = i0 + nc_; i3 = i2 + 1; cx = int(round(pg[[i0, i1, i2, i3], 0].mean() - x0)); cy = int(round(pg[[i0, i1, i2, i3], 1].mean() - y0))
            if aq[np.clip(cy, 0, aq.shape[0] - 1), np.clip(cx, 0, aq.shape[1] - 1)] > 0.02: tris += [[i0, i1, i2], [i1, i3, i2]]
    tris = np.array(tris, np.int64); used = np.unique(tris); remap = -np.ones(len(Pg), np.int64); remap[used] = np.arange(len(used)); nv = B[2].cpu().numpy()
    cards.append(dict(P=Pg[used], uv=uv[used], tri=remap[tris], rgba=np.dstack([rgb4, (a4 * 255).astype(np.uint8)]), n=nv))
    print('SIDECARD', v, 'verts', len(used), 'tris', len(tris), 'crop', (x0, y0, x1, y1), 'facing', nv.round(2), flush=True)
H0, W0 = atlas.shape[:2]; Hn = max([H0] + [c_['rgba'].shape[0] for c_ in cards]); Wn = W0 + sum(c_['rgba'].shape[1] for c_ in cards); A2 = np.zeros((Hn, Wn, 4), np.uint8); A2[:H0, :W0] = atlas
uv0 = lz['uv'].copy(); k0 = np.floor(uv0[:, 0]); uv0[:, 0] = np.clip((uv0[:, 0] - k0) * W0 / Wn, 0, 0.9995) + k0   # r2: integer part = card kind (0 front, 2 per-view 3/4)
uv0[:, 1] = 1 - (1 - uv0[:, 1]) * H0 / Hn
V = [lz['V']]; TR = [lz['tri']]; UV = [uv0]; NR = [lz['nrm'] if 'nrm' in lz else np.tile(np.array([[0.0, 0.0, 1.0]]), (n0, 1))]; XB = [lz['xb']]; FO = [lz['follow']]; FI = [lz['fi']]; FW = [lz['fw']]; o = n0; xo = W0
for c_ in cards:
    h_, w_ = c_['rgba'].shape[:2]; A2[:h_, xo:xo + w_] = c_['rgba']; u = c_['uv'].copy(); u[:, 0] = (xo + u[:, 0] * w_) / Wn + 1.0; u[:, 1] = 1 - (1 - u[:, 1]) * h_ / Hn; xo += w_; m = len(c_['P'])
    V.append(c_['P']); TR.append(c_['tri'] + o); UV.append(u); NR.append(np.tile(c_['n'][None], (m, 1))); XB.append(np.tile(-0.015 * c_['n'][None], (m, 1))); FO.append(np.zeros(m)); FI.append(np.tile(lz['fi'][:1], (m, 1))); FW.append(np.tile(lz['fw'][:1], (m, 1))); o += m
cv2.imwrite(f'{W15}/build/{TAG}_lash.png', A2)
np.savez(f'{W15}/build/{TAG}_lash.npz', V=np.concatenate(V), tri=np.concatenate(TR).astype(np.int32), uv=np.concatenate(UV), fi=np.concatenate(FI), fw=np.concatenate(FW), xb=np.concatenate(XB), follow=np.concatenate(FO), nrm=np.concatenate(NR))
print('SIDECARD', TAG, 'total verts', o, 'atlas', A2.shape)
