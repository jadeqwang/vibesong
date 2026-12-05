# fit_xkeys.py TAG : fit four whole-face expression targets (x_blink, x_smile, x_sing, x_surprised) on the fitted head to the front expression views of the turnaround.
# Each target = plain combo of the rig's MakeHuman unit keys (start) + a smooth Laplacian-preconditioned correction. Texture, eyes, light fixed.
# -> build/TAG_xkeys.npz (deltas in Godot coords) + build/TAG_xshots.json ; tools/add_xkeys.py writes them into the blend/glb as shape keys.
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tools')
from fitlib import *
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz'))
S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
keep = (S.V0[S.btri][:, :, 1].max(1).values > 1.30); kt = torch.cat([keep, torch.ones(len(S.etri), dtype=torch.bool, device=DEV)])
S.ptri = S.ptri[kt]; S.ctri = S.ctri[kt]; S.is_eye_tri = S.is_eye_tri[kt]
Vb0 = T(st['Vb']); names = list(b['key_names']); DK = lambda k: T(b['keys'][names.index(k)] - b['keys'][0])
tex = T(cv2.resize(cv2.imread(f'{W15}/build/{TAG}_tex_final.png')[::-1, :, ::-1] / 255.0, (2048, 2048), interpolation=cv2.INTER_AREA))
etex = T(cv2.imread(f'{W15}/build/{TAG}_etex_final.png')[::-1, :, ::-1].copy() / 255.0); sh = T(st['sh']); ec = T(st['ec']); es = T(st['es'])
att = dict(np.load(f'{W15}/build/r13d_att.npz')); att_tri = T(att['tri'], torch.int64); att_b = T(att['bary']); lm_sel = torch.as_tensor(LM_GEO, device=DEV)
free_w = ((S.V0[:, 1] - 1.33) / 0.05).clamp(0, 1); skinv = torch.zeros(len(S.V0), device=DEV); skinv[S.btri[S.tri_inner < 0.5].reshape(-1)] = 1.0; free_w = free_w * skinv
idx, Minv, Lap = precond(S.V0, S.btri, free_w, 20.0); fw = free_w[idx][:, None]
inner_v = torch.nonzero((skinv < 0.5) & (S.V0[:, 1] > 1.30))[:, 0]; skin_i = torch.nonzero(skinv > 0.5)[:, 0]
E_ = torch.cat([S.btri[:, [0, 1]], S.btri[:, [1, 2]], S.btri[:, [2, 0]]]); E_ = E_[(free_w[E_] > 0).any(1)]
X = {'x_blink': ('head_front_blink', {'u_eye-left-closure': 0.92, 'u_eye-right-closure': 0.92}),
     'x_smile': ('head_front_smile', {'u_mouth-corner-puller': 0.45, 'u_eye-left-slit': 0.25, 'u_eye-right-slit': 0.25}),
     'x_sing': ('head_front_sing', {'u_mouth-open': 0.5, 'u_eyebrows-left-up': 0.3, 'u_eyebrows-right-up': 0.3}),
     'x_surprised': ('head_front_surprised', {'u_eyebrows-left-up': 0.8, 'u_eyebrows-right-up': 0.8, 'u_eye-left-opened-up': 0.5, 'u_eye-right-opened-up': 0.5, 'u_mouth-open': 0.35})}
X.pop('x_surprised')  # Charlie has three front expression targets.
INLIP = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191]
res = 1024; out = {}; shots = []; tiles = []
for xn, (v, init) in X.items():
    t = target(v); D0 = sum(w * DK(k) for k, w in init.items()); V1 = Vb0 + D0
    e1 = (V1[E_[:, 0]] - V1[E_[:, 1]]).norm(dim=1); e0 = (Vb0[E_[:, 0]] - Vb0[E_[:, 1]]).norm(dim=1)
    u = torch.zeros(len(idx), 3, device=DEV, requires_grad=True)
    p = torch.tensor(st['cam_head_front'], device=DEV, requires_grad=True); T0 = T(st['camt_head_front']); gaze = torch.tensor(st['gaze_head_front'], device=DEV, requires_grad=True)
    opt = torch.optim.Adam([dict(params=[u], lr=1e-4), dict(params=[p], lr=5e-4), dict(params=[gaze], lr=2e-3)])
    mouth = np.zeros((1024, 1024), np.uint8); cv2.fillConvexPoly(mouth, cv2.convexHull(t['lm'][INLIP, :2].astype(np.int32)), 1); mouth = cv2.dilate(mouth, np.ones((5, 5), np.uint8))
    if xn in ('x_blink', 'x_smile'): mouth[:] = 0
    rs = lambda m: T(np.asarray(m, np.float32)); blink = xn == 'x_blink'
    pw = rs(t['w'] * (1 - mouth)); img = t['img']; must0 = rs(t['bg']); must1 = rs(t['face'] & (mouth == 0))
    eye_in = rs(t['eye_in'] if not blink else np.zeros((1024, 1024))); eye_out = rs(t['eye_out'] if not blink else t['face']); lm = T(t['lm'][:, :2])
    # the fold of dist between inner verts and skin is taken on the START shape of this target
    _k = torch.cdist(S.V0[inner_v], S.V0[skin_i]).topk(8, largest=False); fol_idx = skin_i[_k.indices]; fol_w = 1.0 / (_k.values + 1e-4); fol_w = fol_w / fol_w.sum(1, keepdim=True)
    def delta():
        d = torch.zeros_like(S.V0).index_add(0, idx, (Minv @ u) * fw); return d.index_add(0, inner_v, (d[fol_idx] * fol_w[:, :, None]).sum(1))
    for it in range(700):
        opt.zero_grad(); d = delta(); Vb = V1 + d
        B = cam_basis(p[0], p[1], p[2]); cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T0 + p[4] * B[0] + p[5] * B[1])
        col, m_all, m_eye, aux = S.render(Vb, S.eyes(ec, es, gaze), cam, tex, etex, sh, res)
        ww = pw * aux['cov']; l_photo = ((col - img).abs().sum(-1) * ww).sum() / ww.sum()
        l_sil = ((m_all ** 2) * must0).sum() / must1.sum() + (((1 - m_all) ** 2) * must1).sum() / must1.sum()
        l_eye = ((((1 - m_eye) ** 2) * eye_in).sum() + ((m_eye ** 2) * eye_out).sum()) / (eye_in.sum() + 300)
        tv = S.btri[att_tri]; P = (Vb[tv] * att_b[:, :, None]).sum(1); _, pix, _ = project(P[lm_sel], cam, res)
        r = (pix - lm[lm_sel]).norm(dim=1); l_lm = torch.where(r < 6, 0.5 * r * r, 6 * (r - 3)).mean()
        el = (Vb[E_[:, 0]] - Vb[E_[:, 1]]).norm(dim=1)
        l_reg = 4.0 * (d ** 2).sum() + 1.0 * (((el - e1) / (e0 + 1e-4)) ** 2).mean() + 10.0 * ((Lap @ d[idx]) ** 2).sum()
        loss = l_photo + 4 * l_sil + (6 if blink else 2) * l_eye + (0.0 if blink else 0.03) * l_lm + l_reg
        loss.backward(); opt.step()
    with torch.no_grad():
        d = delta(); Dx = (D0 + d).cpu().numpy(); out[xn] = Dx
        print(xn, f'photo {float(l_photo):.3f} sil {float(l_sil):.3f} eye {float(l_eye):.3f} lm {float(l_lm):.1f} corr max {float(d.norm(dim=1).max()) * 1000:.1f} mm', flush=True)
        cam = {k: x.detach() for k, x in cam.items()}; g = np.degrees(gaze.cpu().numpy())
        shots.append(cam_to_shot(cam, v, shapes={xn: 1.0}, extra=dict(gaze=[float(g[0]), float(g[1])])))
        col, m_all, _, _ = S.render(V1 + d, S.eyes(ec, es, gaze), cam, tex, etex, sh, 1024)
        r_ = ((col + (1 - m_all[..., None]) * 0.83).cpu().numpy()[..., ::-1] * 255).clip(0, 255).astype(np.uint8); tiles.append(np.vstack([t['raw'][200:750, 200:800], r_[200:750, 200:800]]))
np.savez(f'{W15}/build/{TAG}_xkeys.npz', **out, src=json.dumps({k: v[1] for k, v in X.items()}))
json.dump(shots, open(f'{W15}/build/{TAG}_expr_shots.json', 'w'), indent=1)
cv2.imwrite(f'{W15}/build/{TAG}_xkeys_sheet.jpg', cv2.resize(np.hstack(tiles), None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA))
