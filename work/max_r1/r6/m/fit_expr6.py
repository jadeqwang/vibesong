# r6/m/fit_expr6.py TAG (copy of tools/fit_expr.py; r6 m: env EXPRLOCK='view:key,key;view:key' pins those weights to 0 for that view) : solve shape-key weights (the rig's MakeHuman unit keys) + camera + gaze for each reference EXPRESSION view, with the fitted neutral model fixed.
# -> build/TAG_expr.json {view: {shapes{}, shot{}}}   (used by metric/run15.py TAG build/TAG_expr_shots.json)
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz'))
S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
keep = (S.V0[S.btri][:, :, 1].max(1).values > 1.30); kt = torch.cat([keep, torch.ones(len(S.etri), dtype=torch.bool, device=DEV)])
S.ptri = S.ptri[kt]; S.ctri = S.ctri[kt]; S.is_eye_tri = S.is_eye_tri[kt]
Vb0 = T(st['Vb']); names = list(b['key_names'])[1:]; DK = T(b['keys'][1:] - b['keys'][0])   # K,N,3
tex = T(cv2.imread(f'{W15}/build/{TAG}_tex_final.png')[::-1, :, ::-1].copy() / 255.0); tex = T(cv2.resize(tex.cpu().numpy(), (2048, 2048), interpolation=cv2.INTER_AREA))
etex = T(cv2.imread(f'{W15}/build/{TAG}_etex_final.png')[::-1, :, ::-1].copy() / 255.0); sh = T(st['sh']); ec = T(st['ec']); es = T(st['es'])
att = dict(np.load(f'{W15}/build/r13d_att.npz')); att_tri = T(att['tri'], torch.int64); att_b = T(att['bary']); lm_sel = torch.as_tensor(LM_GEO, device=DEV)
EXPR = {'head_front_smile': ('head_front', {'u_mouth-corner-puller': 0.6}), 'head_front_sing': ('head_front', {'u_mouth-open': 0.5}),
        # Max: no surprised view
        'head_front_blink': ('head_front', {'u_eye-left-closure': 0.9, 'u_eye-right-closure': 0.9}),
        'head_q34_smile': ('head_q34_l', {'u_mouth-corner-puller': 0.6}), 'head_q34_sing': ('head_q34_l', {'u_mouth-open': 0.5})}
INLIP = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191]
LOCK = {}
for it_ in filter(None, os.environ.get('EXPRLOCK', '').split(';')):
    v_, ks_ = it_.split(':'); LOCK[v_] = [names.index(k) for k in ks_.split(',')]
res = 768; out = {}; shots = []; tiles = []
for v, (base, init) in EXPR.items():
    t = target(v)
    if t['lm'] is None: print('no landmarks', v); continue
    w0 = torch.zeros(len(names), device=DEV)
    for k, x in init.items(): w0[names.index(k)] = x
    lockm = torch.ones(len(names), device=DEV)
    for i_ in LOCK.get(v, []): lockm[i_] = 0; w0[i_] = 0
    w = w0.clone().requires_grad_(True)
    p = torch.tensor(st['cam_' + base], device=DEV, requires_grad=True); T0 = T(st['camt_' + base]); gaze = torch.tensor(st['gaze_' + base], device=DEV, requires_grad=True)
    opt = torch.optim.Adam([dict(params=[w], lr=0.01), dict(params=[p], lr=5e-4), dict(params=[gaze], lr=2e-3)])
    mouth = np.zeros((1024, 1024), np.uint8); cv2.fillConvexPoly(mouth, cv2.convexHull(t['lm'][INLIP, :2].astype(np.int32)), 1); mouth = cv2.dilate(mouth, np.ones((5, 5), np.uint8))
    rs = lambda m: T(cv2.resize(np.asarray(m, np.float32), (res, res), interpolation=cv2.INTER_AREA))
    blink = 'blink' in v
    pw = rs(t['w'] * (1 - mouth)); img = T(cv2.resize(t['img'].cpu().numpy(), (res, res), interpolation=cv2.INTER_AREA)); must0 = rs(t['bg']); must1 = rs(t['face'])
    eye_in = rs(t['eye_in'] if not blink else np.zeros((1024, 1024))); eye_out = rs(t['eye_out'] if not blink else t['face']); lm = T(t['lm'][:, :2] * res / 1024)
    YAWFIX = dict(kv.split('=') for kv in filter(None, os.environ.get('EXPRYAW', '').split(',')))   # r6 m: 'view=rad' fixes the camera yaw for that view
    if v in YAWFIX:
        with torch.no_grad(): p[0] = float(YAWFIX[v])
        p.register_hook(lambda g: g * torch.tensor([0., 1, 1, 1, 1, 1], device=DEV))
    YAWINIT = dict(kv.split('=') for kv in filter(None, os.environ.get('EXPRYAWINIT', '').split(',')))   # r6 m: 'view=rad' initial yaw only (free afterwards)
    if v in YAWINIT:
        with torch.no_grad(): p[0] = float(YAWINIT[v])
    if v in os.environ.get('EXPRCAMPRE', '').split(','):   # r6 m: rigid camera pre-solve on landmarks only (the 3/4 smile drawing is framed tighter than q34_l: photo/sil loss got stuck)
        opc = torch.optim.Adam([p], lr=3e-3)
        for it in range(600):
            opc.zero_grad(); Vb = Vb0 + (w[:, None, None] * DK).sum(0).detach()
            B = cam_basis(p[0], p[1], p[2]); cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T0 + p[4] * B[0] + p[5] * B[1])
            tv = S.btri[att_tri]; P = (Vb[tv] * att_b[:, :, None]).sum(1); _, pix, _ = project(P[lm_sel], cam, res)
            r = (pix - lm[lm_sel]).norm(dim=1) * (1024 / res); l_lm = torch.where(r < 6, 0.5 * r * r, 6 * (r - 3)).mean(); l_lm.backward()
            if v in YAWINIT: p.grad[0] = 0
            opc.step()
        print(v, 'campre lm %.1f' % float(l_lm), [round(float(x), 3) for x in p], flush=True)
    for it in range(500):
        opt.zero_grad(); Vb = Vb0 + (w[:, None, None] * DK).sum(0)
        B = cam_basis(p[0], p[1], p[2]); cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T0 + p[4] * B[0] + p[5] * B[1])
        col, m_all, m_eye, aux = S.render(Vb, S.eyes(ec, es, gaze), cam, tex, etex, sh, res)
        ww = pw * aux['cov']; l_photo = ((col - img).abs().sum(-1) * ww).sum() / ww.sum()
        l_sil = ((m_all ** 2) * must0).sum() / must1.sum() + (((1 - m_all) ** 2) * must1).sum() / must1.sum()
        l_eye = ((((1 - m_eye) ** 2) * eye_in).sum() + ((m_eye ** 2) * eye_out).sum()) / (eye_in.sum() + 200)
        tv = S.btri[att_tri]; P = (Vb[tv] * att_b[:, :, None]).sum(1); _, pix, _ = project(P[lm_sel], cam, res)
        r = (pix - lm[lm_sel]).norm(dim=1) * (1024 / res); l_lm = torch.where(r < 6, 0.5 * r * r, 6 * (r - 3)).mean()
        loss = l_photo + 3 * l_sil + 2 * l_eye + 0.03 * l_lm + 0.02 * w.abs().sum()
        loss.backward(); opt.step()
        with torch.no_grad(): w.clamp_(0, 1.3); w.mul_(lockm)
    ws = {names[i]: round(float(x), 3) for i, x in enumerate(w) if float(x) > 0.03}
    if blink: ws['u_eye-left-closure'] = ws['u_eye-right-closure'] = 1.0   # r3: a blink is fully closed (the closed-eye cards ride these keys to 1.0); the solved .75-.85 only reflected the mesh lids
    print(v, f'photo {float(l_photo):.3f} sil {float(l_sil):.3f} eye {float(l_eye):.3f} lm {float(l_lm):.1f}', ws, flush=True)
    cam = {k: x.detach() for k, x in cam.items()}; g = np.degrees(gaze.detach().cpu().numpy())
    shot = cam_to_shot(cam, v, shapes=ws, extra=dict(gaze=[float(g[0]), float(g[1])])); shots.append(shot); out[v] = dict(shapes=ws, shot=shot)
    with torch.no_grad(): col, m_all, _, _ = S.render(Vb, S.eyes(ec, es, gaze), cam, tex, etex, sh, 1024)
    r_ = ((col + (1 - m_all[..., None]) * 0.83).cpu().numpy()[..., ::-1] * 255).clip(0, 255).astype(np.uint8); tiles.append(np.vstack([t['raw'][200:750, 200:800], r_[200:750, 200:800]]))
json.dump(out, open(f'{W15}/build/{TAG}_expr.json', 'w'), indent=1); json.dump(shots, open(f'{W15}/build/{TAG}_expr_shots.json', 'w'), indent=1)
cv2.imwrite(f'{W15}/build/{TAG}_expr_sheet.jpg', cv2.resize(np.hstack(tiles), None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA))
