# lash.py TAG : upper-lash cards. A thin quad strip per eye along the upper lid rim (overhanging the eye opening by ~1.2 mm, running ~4.5 mm up the lid and
# ~8 mm past the outer corner as the wing), with an RGBA texture fitted to all turnaround views over the finished head (head, texture, eyes fixed).
# -> build/TAG_lash.npz (V in Godot coords, tri, uv, follow idx/w into Body verts) + build/TAG_lash.png (RGBA). apply_fit.py adds it as object "Lash".
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz'))
S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
keep = (S.V0[S.btri][:, :, 1].max(1).values > 1.30); kt = torch.cat([keep, torch.ones(len(S.etri), dtype=torch.bool, device=DEV)])
S.ptri = S.ptri[kt]; S.ctri = S.ctri[kt]; S.is_eye_tri = S.is_eye_tri[kt]
Vb = T(st['Vb']); V = st['Vb'].astype(np.float64); tri = b['tri']; mats = list(b['mats']); tm = b['tri_mat']
nrm = vnormals(Vb, S.ntri, True).cpu().numpy().astype(np.float64)
bagv = np.unique(tri[tm == mats.index('MH_EyeBag')]); inner = np.isin(tm, [mats.index('MH_Inner'), mats.index('MH_EyeBag')]); skinv = np.unique(tri[~inner])
rim = np.intersect1d(bagv, skinv); UP = np.array([0.0, 1.0, 0.0]); cand = skinv[(np.linalg.norm(nrm[skinv], axis=1) > 0.5) & (V[skinv, 1] > 1.42) & (V[skinv, 2] > 0.02)]
def snap(p, n_ref, off):
    c = cand[(nrm[cand] @ n_ref) > 0.3]; d = np.linalg.norm(V[c] - p, axis=1); o = np.argsort(d)[:4]; q = c[o]; w = 1 / (d[o] + 1e-4); w /= w.sum()
    nq = (nrm[q] * w[:, None]).sum(0); nq /= np.linalg.norm(nq); pq = (V[q] * w[:, None]).sum(0)
    return p + nq * ((pq - p) @ nq + off), q, w
ROWS = [-0.0012, 0.0, 0.0015, 0.0030, 0.0045]; NW = 4; Vs = []; Ts = []; UVs = []; FI = []; FW = []
for e, sgn in enumerate((-1, 1)):
    r = rim[np.sign(V[rim, 0]) == sgn]; ax = np.abs(V[r, 0]); i_in = r[np.argmin(ax)]; i_out = r[np.argmax(ax)]
    t = (np.abs(V[r, 0]) - ax.min()) / (ax.max() - ax.min()); yline = V[i_in, 1] + t * (V[i_out, 1] - V[i_in, 1])
    up = r[V[r, 1] >= yline - 1e-5]; up = up[np.argsort(np.abs(V[up, 0]))]   # inner -> outer
    cols = []
    for ci, vi in enumerate(up):
        n = nrm[vi] / np.linalg.norm(nrm[vi]); n = n + np.array([0, 0, 0.6]); n /= np.linalg.norm(n); u = UP - (UP @ n) * n; u /= np.linalg.norm(u); col = []
        for ro in ROWS:
            if ro <= 0: col.append((V[vi] + n * 0.0015 + u * ro, np.array([vi] * 4), np.full(4, 0.25)))
            else: col.append(snap(V[vi] + u * ro, n, 0.0010))
        cols.append(col)
    tang = V[up[-1]] - V[up[-3]]; tang /= np.linalg.norm(tang); n = nrm[up[-1]] / np.linalg.norm(nrm[up[-1]]); n = n + np.array([0, 0, 0.6]); n /= np.linalg.norm(n)
    for k in range(1, NW + 1):
        base = V[up[-1]] + (tang * 0.8 + UP * 0.35) * 0.002 * k; col = []
        for ro in ROWS: col.append(snap(base + UP * (ro + 0.0012), n, 0.0010))
        cols.append(col)
    nc = len(cols); nr_ = len(ROWS); o = sum(len(x) for x in Vs)
    Vs.append(np.array([cols[c][r_][0] for c in range(nc) for r_ in range(nr_)])); FI.append(np.array([cols[c][r_][1] for c in range(nc) for r_ in range(nr_)])); FW.append(np.array([cols[c][r_][2] for c in range(nc) for r_ in range(nr_)]))
    UVs.append(np.array([[c / (nc - 1), (r_ / (nr_ - 1)) * 0.46 + 0.02 + 0.5 * e] for c in range(nc) for r_ in range(nr_)]))
    for c in range(nc - 1):
        for r_ in range(nr_ - 1):
            a0 = o + c * nr_ + r_; a1 = a0 + 1; b0 = a0 + nr_; b1 = b0 + 1; Ts += [[a0, b0, a1], [a1, b0, b1]]
    print('eye', e, 'upper rim verts', len(up), 'cols', nc, flush=True)
LV = np.concatenate(Vs); LT = np.array(Ts, np.int32); LUV = np.concatenate(UVs); FI = np.concatenate(FI); FW = np.concatenate(FW)
lv0 = T(LV); lt = T(LT, torch.int32); luv = T(LUV); fi = T(FI, torch.int64); fw = T(FW)
tex = T(cv2.resize(cv2.imread(f'{W15}/build/{TAG}_tex_final.png')[::-1, :, ::-1] / 255.0, (2048, 2048), interpolation=cv2.INTER_AREA))
etex = T(cv2.imread(f'{W15}/build/{TAG}_etex_final.png')[::-1, :, ::-1].copy() / 255.0); sh = T(st['sh']); ec = T(st['ec']); es = T(st['es'])
names = list(b['key_names']); VW = {'head_front': 2, 'head_q34_l': 1.5, 'head_q34_r': 1.5, 'head_profile_l': .6, 'head_profile_r': .6, 'head_q34_high': .7, 'head_q34_low': .7, 'head_high_front': .5, 'head_front_blink': 1.0}
P = {}; res = 1024
with torch.no_grad():
    for v, wv in VW.items():
        if 'cam_' + v not in st: continue
        t = target(v); p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1])
        Vv = Vb; lv = lv0
        if v == 'head_front_blink':
            dk = sum(T(b['keys'][names.index(k)] - b['keys'][0]) for k in ('u_eye-left-closure', 'u_eye-right-closure')) * 0.92; Vv = Vb + dk; lv = lv0 + (dk[fi] * fw[:, :, None]).sum(1)
        col, m_all, m_eye, aux = S.render(Vv, S.eyes(ec, es, T(st['gaze_' + v])), cam, tex, etex, sh, res)
        clip, _, _ = project(lv, cam, res); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], lt, (res, res))
        uv, _ = dr.interpolate(luv[None], rast, lt); cz = rast[0, ..., 2]; bz = aux['rast'][0, ..., 2]; cc = rast[0, ..., 3] > 0
        vis = cc & ((aux['cov'] < 0.5) | (cz < bz)); visb = cc & ((aux['cov'] < 0.5) | (cz > bz))
        if v == 'head_front': cb, _, _ = project(Vb, cam, res); print('clip z of front-most / back-most head vertex:', float(cb[Vb[:, 2].argmax(), 2]), float(cb[Vb[:, 2].argmin(), 2]), flush=True)
        if v == 'head_front': print('visible frac (z<): %.2f  (z>): %.2f' % (float(vis.sum()) / float(cc.sum()), float(visb.sum()) / float(cc.sum())), flush=True)
        P[v] = dict(base=col + (1 - m_all[..., None]) * T(t['img'])  if False else col, uv=uv[0], vis=vis.float(), img=t['img'], w=T(np.asarray(t['w'], np.float32)) * wv, m=m_all, raw=t['raw'])
logit = torch.zeros(256, 512, 4, device=DEV); logit[..., 3] = -2.0; logit[..., :3] = -2.0; logit.requires_grad_(True); opt = torch.optim.Adam([logit], lr=0.05)
def comp(pv, texl):
    s = dr.texture(texl[None], pv['uv'][None], filter_mode='linear', boundary_mode='clamp')[0]; a = (s[..., 3] * pv['vis'])[..., None]
    return pv['base'] * (1 - a) + s[..., :3] * a, a[..., 0]
for it in range(500):
    opt.zero_grad(); texl = torch.sigmoid(logit); tot = 0
    for v, pv in P.items():
        out, a = comp(pv, texl); ww = pv['w'] * pv['vis']; tot = tot + ((out - pv['img']).abs().sum(-1) * ww).sum() / (ww.sum() + 1) * (pv['w'].max())
    A = texl[..., 3]; tot = tot + 0.02 * A.mean() + 0.05 * ((A[1:] - A[:-1]).abs().mean() + (A[:, 1:] - A[:, :-1]).abs().mean())
    tot.backward(); opt.step()
    if it % 100 == 0 or it == 499: print(it, float(tot), 'alpha mean', float(A.mean()), flush=True)
with torch.no_grad():
    texl = torch.sigmoid(logit).cpu().numpy(); rgba = (np.dstack([texl[..., 2::-1], texl[..., 3:]])[::-1] * 255).clip(0, 255).astype(np.uint8); cv2.imwrite(f'{W15}/build/{TAG}_lash.png', rgba)
    tiles = []
    for v in ('head_front', 'head_q34_l', 'head_profile_l', 'head_front_blink'):
        pv = P[v]; out, a = comp(pv, torch.sigmoid(logit)); o8 = lambda x: (x.cpu().numpy()[..., ::-1] * 255).clip(0, 255).astype(np.uint8)
        y0, y1, x0, x1 = 330, 450, 300, 724
        tiles.append(np.vstack([pv['raw'][y0:y1, x0:x1], o8(pv['base'] + (1 - pv['m'][..., None]) * 0.83)[y0:y1, x0:x1], o8(out + (1 - torch.maximum(pv['m'], a)[..., None]) * 0.83)[y0:y1, x0:x1]]))
    cv2.imwrite(f'{W15}/build/{TAG}_lash_sheet.jpg', cv2.resize(np.hstack(tiles), None, fx=1.0, fy=1.0), [cv2.IMWRITE_JPEG_QUALITY, 92])
np.savez(f'{W15}/build/{TAG}_lash.npz', V=LV, tri=LT, uv=LUV, fi=FI, fw=FW)
print('LASH', TAG, len(LV), 'verts', len(LT), 'tris')
