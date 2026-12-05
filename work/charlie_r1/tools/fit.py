# fit.py TAG [key=val ...] : multi-view differentiable fit of the r13d head (geometry offsets, eyes, face texture, eye texture, view-space SH light, cameras)
# to the approved r2 turnaround. State saved to build/TAG_fit.npz (+ TAG_tex.png, TAG_etex.png, TAG_vis.npz); resume with init=OTHER_TAG.
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tools')
from fitlib import *
from score import anchors, band_of
import time
a = sys.argv[1:]; TAG = a[0]
Q = dict(iters=1500, lam=30.0, lr_geo=1.5e-4, lr_tex=0.02, lr_cam=4e-4, lr_eye=1e-4, lr_sh=0.01, w_sil=3.0, w_lm=0.02, w_photo=1.0, w_lap=0.0, tex_scale=0.5, init='', geo=1, cam=1, sh=1,
         w_grad=0.5, res=1024, w_sym=0.0, w_d=4.0, lr_gaze=2e-3, w_edge=2.0, w_hid=200.0, w_tv=3.0, w_eye=1.0, newtex=0)
for x in a[1:]:
    k, v = x.split('='); Q[k] = v if k == 'init' else float(v)
VIEWS = {'head_front': (0, 2.0), 'head_q34_l': (22, 1.5), 'head_q34_r': (-22, 1.5), 'head_profile_l': (90, 1.0), 'head_profile_r': (-90, 1.0),
         'head_q34_high': (18, 0.7), 'head_q34_low': (18, 0.7), 'head_high_front': (0, 0.5), 'head_front_blink': (0, 1.5)}
XSHAPE = {'head_front_blink': {'u_eye-left-closure': 0.92, 'u_eye-right-closure': 0.92}}   # expression views in the fit: fixed shape-key weights
S = Scene(f'{W15}/build/r13d_base.npz'); res = int(Q['res'])
# keep only head geometry in the render (rest pose arms would cross the frame)
keep = (S.V0[S.btri][:, :, 1].max(1).values > 1.30)   # mouth bag / eye bag stay in the render as flat-colour followers of the skin
nT = len(S.btri); kt = torch.cat([keep, torch.ones(len(S.etri), dtype=torch.bool, device=DEV)])
S.ptri = S.ptri[kt]; S.ctri = S.ctri[kt]; S.is_eye_tri = S.is_eye_tri[kt]; S.tri_eyebag = S.tri_eyebag[kt]
free_w = ((S.V0[:, 1] - 1.315) / 0.045).clamp(0, 1); free_w = free_w * free_w * (3 - 2 * free_w)
skinv = torch.zeros(len(S.V0), device=DEV); skinv[S.btri[S.tri_inner < 0.5].reshape(-1)] = 1.0; free_w = free_w * skinv
idx, Minv, Lap = precond(S.V0, S.btri, free_w, Q['lam']); fw = free_w[idx][:, None]
print('free verts', len(idx))
# mirror map for the symmetry prior (MH topology is symmetric in the r13d rest shape only approximately -> nearest mirrored vertex)
TG = {v: target(v) for v in VIEWS}
att = dict(np.load(f'{W15}/build/r13d_att.npz')); M0 = Model(f'{W15}/build/r13d_base.npz')
# attach triangles index M0.tri (all parts); Body comes first so indices are valid for S.btri
att_tri = T(att['tri'], torch.int64); att_b = T(att['bary'])
def lm_pts(Vb):
    tv = S.btri[att_tri]; P = (Vb[tv] * att_b[:, :, None]).sum(1)
    n = torch.linalg.cross(Vb[tv[:, 1]] - Vb[tv[:, 0]], Vb[tv[:, 2]] - Vb[tv[:, 0]]); return P, F.normalize(n, dim=1)
st = dict(np.load(f"{W15}/build/{Q['init']}_fit.npz")) if Q['init'] else None
u = torch.zeros(len(idx), 3, device=DEV, requires_grad=True)
if st is not None: 
    d0 = T(st['Vb']) - S.V0; u.data = (torch.linalg.solve(Minv.double(), (d0[idx] / fw.clamp(min=1e-3)).double())).float()
inner_v = torch.nonzero((skinv < 0.5) & (S.V0[:, 1] > 1.30))[:, 0]; skin_i = torch.nonzero(skinv > 0.5)[:, 0]
_dd = torch.cdist(S.V0[inner_v], S.V0[skin_i]); _k = _dd.topk(8, largest=False); fol_idx = skin_i[_k.indices]; fol_w = 1.0 / (_k.values + 1e-4); fol_w = fol_w / fol_w.sum(1, keepdim=True)
def Vbody():
    d = torch.zeros_like(S.V0); d = d.index_add(0, idx, (Minv @ u) * fw)
    d = d.index_add(0, inner_v, (d[fol_idx] * fol_w[:, :, None]).sum(1)); return S.V0 + d
# cameras
_kn = list(S.D['Body']['key_names']); DSH = {v: T(sum(w * (S.D['Body']['keys'][_kn.index(k)] - S.D['Body']['keys'][0]) for k, w in d.items())) for v, d in XSHAPE.items()}
camp = {}
if st is not None and 'cam_head_front_blink' in st:
    for v in VIEWS: camp[v] = torch.tensor(st['cam_' + v], device=DEV, requires_grad=True)
else:
    from run import solve_all
    cams0 = {x['name']:shot_to_cam(x) for x in json.load(open(f'{W15}/metric/out/wrap/shots.json'))}
    for v in VIEWS:
        c = cams0[v if v in cams0 else 'head_front']; camp[v] = torch.tensor([float(c['yaw']), float(c['pitch']), float(c['roll']), math.log(float(c['size'])), 0, 0], device=DEV, requires_grad=True)
        camp[v].t0 = c['target']
T0 = {v: (T(st['camt_' + v]) if st is not None and 'camt_' + v in st else camp[v].t0) for v in VIEWS}
def cam_of(v):
    p = camp[v]; B = cam_basis(p[0], p[1], p[2])
    return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T0[v] + p[4] * B[0] + p[5] * B[1])
ec = torch.tensor(st['ec'] if st is not None else S.ec0.cpu().numpy(), device=DEV, requires_grad=True)
es = torch.tensor(st['es'] if st is not None else [1.0, 1.0], device=DEV, requires_grad=True)
gaze = {v: torch.tensor(st['gaze_' + v] if st is not None and 'gaze_' + v in st else [0.0, 0.0], device=DEV, requires_grad=True) for v in VIEWS}
sh = torch.zeros(9, 3, device=DEV); sh[0] = 1.0
if st is not None: sh = T(st['sh'])
sh.requires_grad_(True)
tw, th_ = int(TEX_W * Q['tex_scale']), int(TEX_H * Q['tex_scale'])
if st is not None and not Q['newtex'] and os.path.exists(f"{W15}/build/{Q['init']}_tex.png"):
    t0 = cv2.imread(f"{W15}/build/{Q['init']}_tex.png")[::-1, :, ::-1] / 255.0; t0 = cv2.resize(t0, (tw, th_), interpolation=cv2.INTER_AREA if t0.shape[1] > tw else cv2.INTER_CUBIC)
    e0 = cv2.imread(f"{W15}/build/{Q['init']}_etex.png")[::-1, :, ::-1] / 255.0
    tex = T(t0.copy()); etex = T(e0.copy())
else:
    tex = torch.ones(th_, tw, 3, device=DEV) * T([0.93, 0.72, 0.60]); etex = torch.ones(ETEX_H, ETEX_W, 3, device=DEV) * T([0.8, 0.75, 0.72])
SWCOL = dict(eyebag=(0.13, 0.09, 0.09), inner=(0.38, 0.14, 0.13))
tex.requires_grad_(True); etex.requires_grad_(True)
groups = [dict(params=[tex, etex], lr=Q['lr_tex']), dict(params=[ec, es], lr=Q['lr_eye'] if Q['geo'] else 0.0), dict(params=list(gaze.values()), lr=Q['lr_gaze']), dict(params=[sh], lr=Q['lr_sh'] * Q['sh'])]
groups.append(dict(params=[u], lr=Q['lr_geo'] * Q['geo'])); groups.append(dict(params=list(camp.values()), lr=Q['lr_cam'] * Q['cam']))
opt = torch.optim.Adam(groups, betas=(0.9, 0.99))
# static per-view tensors
PV = {}
for v in VIEWS:
    t = TG[v]; ey, cy, by = anchors(v, t['lm'], 1.0, 1024); band = band_of(v, t['face'], ey, cy, by, FH)
    top = np.zeros((1024, 1024), bool); top[:int(cy + 0.14 * FH)] = True          # ignore everything below the chin band (outfit / shoulders)
    must0 = (t['bg'] | (band & t['other'] if 'profile' not in v else t['bg'])) & top; must1 = t['face'] & top
    if v in DSH and 'blink' in v: t['eye_in'] = np.zeros_like(t['face']); t['eye_out'] = t['face'].copy()
    rs = lambda m: T(cv2.resize(m.astype(np.float32), (res, res), interpolation=cv2.INTER_AREA))
    PV[v] = dict(img=T(cv2.resize(t['img'].cpu().numpy(), (res, res), interpolation=cv2.INTER_AREA)), w=rs(t['w']), must0=rs(must0), must1=rs(t['face']), zone=rs(t['zone']), eye_in=rs(t['eye_in']), eye_out=rs(t['eye_out']),
                 lm=None if t['lm'] is None else T(t['lm'][:, :2] * res / 1024))
lm_sel = torch.as_tensor(LM_GEO, device=DEV)
def sobel(x):
    gx = x[:, 1:] - x[:, :-1]; gy = x[1:] - x[:-1]; return gx, gy
t_start = time.time(); iters = int(Q['iters'])
seen = torch.zeros(S.nb, device=DEV)
E_ = torch.cat([S.btri[:, [0, 1]], S.btri[:, [1, 2]], S.btri[:, [2, 0]]]); E_ = E_[(free_w[E_] > 0).any(1)]; e0 = (S.V0[E_[:, 0]] - S.V0[E_[:, 1]]).norm(dim=1)
for it in range(iters + 1):
    opt.zero_grad(); Vb = Vbody(); tot = 0; logs = {}
    P, N = lm_pts(Vb)
    for v, (_, wv) in VIEWS.items():
        cam = cam_of(v); Ve = S.eyes(ec, es, gaze[v]); pv = PV[v]
        Vv = Vb + DSH[v] if v in DSH else Vb
        col, m_all, m_eye, aux = S.render(Vv, Ve, cam, tex, etex, sh, res)
        # grazing-angle down-weighting everywhere except the eye/brow/nostril zones: lid rims and nostril walls are only ever seen at grazing angles and must be constrained
        w = pv['w'] * aux['cov'] * aux['nz'].detach().clamp(0.05, 1) ** 2
        if it < 300 or it % 50 == 0: seen.index_add_(0, S.ptri[aux['tid'][pv['w'] * aux['cov'] > 0.5]].reshape(-1).long().clamp(max=S.nb - 1), torch.ones(1, device=DEV).expand(int((pv['w'] * aux['cov'] > 0.5).sum()) * 3))
        diff = (col - pv['img']).abs().sum(-1)
        l_photo = (diff * w).sum() / w.sum()
        gx, gy = sobel(col); hx, hy = sobel(pv['img']); wx = w[:, 1:] * w[:, :-1]; wy = w[1:] * w[:-1]
        l_grad = (((gx - hx).abs().sum(-1) * wx).sum() + ((gy - hy).abs().sum(-1) * wy).sum()) / w.sum()
        l_sil = ((m_all ** 2) * pv['must0']).sum() / pv['must1'].sum() + (((1 - m_all) ** 2) * pv['must1']).sum() / pv['must1'].sum()
        l_eye = ((((1 - m_eye) ** 2) * pv['eye_in']).sum() + ((m_eye ** 2) * pv['eye_out']).sum()) / (pv['eye_in'].sum() + 1)
        l = Q['w_photo'] * l_photo + Q['w_grad'] * l_grad + Q['w_sil'] * l_sil + Q['w_eye'] * l_eye
        if pv['lm'] is not None and v not in DSH:
            _, pix, _ = project(P[lm_sel], cam, res); vis = ((N[lm_sel] @ cam_basis(cam['yaw'], cam['pitch'], cam['roll'])[2]).detach() > 0.25).float()
            r = (pix - pv['lm'][lm_sel]).norm(dim=1) * (1024 / res); l_lm = (vis * torch.where(r < 4, 0.5 * r * r, 4 * (r - 2))).sum() / vis.sum()
            l = l + Q['w_lm'] * l_lm; logs[v] = (float(l_photo), float(l_sil), float(l_eye))
        else: logs[v] = (float(l_photo), float(l_sil), float(l_eye))
        tot = tot + wv * l
    d = Vb - S.V0
    tot = tot + 1e3 * ((ec - S.ec0) ** 2).sum() + 1.0 * ((es - 1) ** 2).sum() + 0.02 * (sh[1:] ** 2).sum()
    hid = (seen < 1).float()[:, None] if it > 20 else 0.0
    tot = tot + Q['w_d'] * ((d ** 2) * (1 + Q['w_hid'] * hid) * skinv[:, None]).sum()
    el = (Vb[E_[:, 0]] - Vb[E_[:, 1]]).norm(dim=1); tot = tot + Q['w_edge'] * (((el - e0) / (e0 + 1e-4)) ** 2).mean()
    tot = tot + Q['w_tv'] * ((tex[1:] - tex[:-1]).abs().mean() + (tex[:, 1:] - tex[:, :-1]).abs().mean()) + Q['w_tv'] * ((etex[1:] - etex[:-1]).abs().mean() + (etex[:, 1:] - etex[:, :-1]).abs().mean())
    if Q['w_lap'] > 0: tot = tot + Q['w_lap'] * ((Lap @ d[idx]) ** 2).sum()
    tot.backward(); opt.step()
    with torch.no_grad():
        tex.clamp_(0, 1); etex.clamp_(0, 1); sh[0] = 1.0
        for nm, col in SWCOL.items():
            x, y = int(SW[nm][0] * tw), int(SW[nm][1] * th_); tex[y - 12:y + 12, x - 12:x + 12] = T(col)
    if it % 100 == 0:
        print(f"it {it:5d} {time.time() - t_start:5.0f}s tot {float(tot):.4f} | " + ' '.join(f"{v[5:]}:{a:.3f}/{b:.3f}/{c:.3f}" for v, (a, b, c) in logs.items()) + f" | dmax {float(d.norm(dim=1).max()) * 1000:.1f}mm", flush=True)
    if it % 500 == 0 or it == iters:
        with torch.no_grad():
            Vb = Vbody(); out = dict(Vb=Vb.cpu().numpy(), ec=ec.cpu().numpy(), es=es.cpu().numpy(), sh=sh.cpu().numpy())
            for v in VIEWS:
                out['cam_' + v] = camp[v].detach().cpu().numpy(); out['camt_' + v] = T0[v].cpu().numpy(); out['gaze_' + v] = gaze[v].detach().cpu().numpy()
            np.savez(f'{W15}/build/{TAG}_fit.npz', **out)
            cv2.imwrite(f'{W15}/build/{TAG}_tex.png', (tex.cpu().numpy()[::-1, :, ::-1] * 255 + 0.5).astype(np.uint8))
            cv2.imwrite(f'{W15}/build/{TAG}_etex.png', (etex.cpu().numpy()[::-1, :, ::-1] * 255 + 0.5).astype(np.uint8))
            tiles = []
            for v in VIEWS:
                col, m_all, m_eye, aux = S.render(Vb + DSH[v] if v in DSH else Vb, S.eyes(ec, es, gaze[v]), cam_of(v), tex, etex, sh, 1024)
                bgc = T([0.835, 0.831, 0.831]); im = col + (1 - m_all[..., None]) * bgc
                r_ = (im.cpu().numpy()[..., ::-1] * 255).clip(0, 255).astype(np.uint8); tiles.append(np.vstack([TG[v]['raw'][150:750, 200:824] if 'q34' not in v and 'prof' not in v else TG[v]['raw'][150:750, 150:774] if v.endswith('_l') or 'high' in v or 'low' in v else TG[v]['raw'][150:750, 250:874],
                                                                                                         r_[150:750, 200:824] if 'q34' not in v and 'prof' not in v else r_[150:750, 150:774] if v.endswith('_l') or 'high' in v or 'low' in v else r_[150:750, 250:874]]))
            cv2.imwrite(f'{W15}/build/{TAG}_sheet.jpg', cv2.resize(np.hstack(tiles), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
# texel visibility weights (which texels were constrained by reference face pixels / seen as hair)
tex_g = tex.detach().clone().requires_grad_(True); acc = 0
with torch.enable_grad():
    Vb = Vbody().detach()
    for v in VIEWS:
        col, m_all, m_eye, aux = S.render(Vb + DSH[v] if v in DSH else Vb, S.eyes(ec, es, gaze[v]).detach(), {k: x.detach() for k, x in cam_of(v).items()}, tex_g, etex.detach(), sh.detach(), 1024)
        acc = acc + (col.sum(-1) * T(TG[v]['w'])).sum()
    gface, = torch.autograd.grad(acc, tex_g)
    tex_g2 = tex.detach().clone().requires_grad_(True); acc = 0
    for v in VIEWS:
        col, m_all, m_eye, aux = S.render(Vb + DSH[v] if v in DSH else Vb, S.eyes(ec, es, gaze[v]).detach(), {k: x.detach() for k, x in cam_of(v).items()}, tex_g2, etex.detach(), sh.detach(), 1024)
        hair = TG[v]['other'] & (cv2.cvtColor(TG[v]['raw'], cv2.COLOR_BGR2GRAY) < 80)
        acc = acc + (col.sum(-1) * T(hair.astype(np.float32))).sum()
    ghair, = torch.autograd.grad(acc, tex_g2)
np.savez_compressed(f'{W15}/build/{TAG}_vis.npz', face=gface.abs().sum(-1).cpu().numpy()[::-1], hair=ghair.abs().sum(-1).cpu().numpy()[::-1])
print('DONE', TAG)
