"""gaze_solve.py TAG [views=a,b] : Opus interim (2026-12-05). Re-solve the per-view gaze (pitch, yaw shared by both eyes) with everything else
fixed, after clean_eye.py replaced the eyeball texture: photo L1 inside the drawn eye openings (eye_in) + a dark-iris overlap term.
Coarse grid, then Adam. Writes gaze_<view> into build/TAG_fit.npz (backup TAG_fit_pregaze.npz); export_fit.py then writes them to the shots."""
import sys, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tools')
from fitlib import *
TAG = sys.argv[1]; opt = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a)
VIEWS = opt.get('views', 'head_front,head_q34_l,head_q34_r,head_q34_high,head_q34_low,head_high_front').split(',')
fp = f'{W15}/build/{TAG}_fit.npz'; shutil.copy(fp, f'{W15}/build/{TAG}_fit_pregaze.npz'); st = dict(np.load(fp))
S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); ec = T(st['ec']); es = T(st['es']); sh = T(st['sh'])
tex = T(cv2.resize(cv2.imread(f'{W15}/build/{TAG}_tex_final.png')[::-1, :, ::-1] / 255.0, (2048, 2048), interpolation=cv2.INTER_AREA))
etex = T(cv2.imread(f'{W15}/build/{TAG}_etex_final.png')[::-1, :, ::-1].copy() / 255.0)
for v in VIEWS:
    t = target(v); p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1])
    ein = T(t['eye_in'].astype(np.float32)); img = t['img']
    lum = img.mean(-1); irisd = ein * (lum < 0.35).float()   # drawn iris/pupil pixels inside the opening
    def loss_of(g):
        col, m_all, m_eye, aux = S.render(Vb, S.eyes(ec, es, g), cam, tex, etex, sh, 1024)
        l1 = ((col - img).abs().sum(-1) * ein).sum() / ein.sum()
        rl = col.mean(-1); ri = torch.sigmoid((0.35 - rl) * 30) * ein
        iou = (ri * irisd).sum() / (ri.sum() + irisd.sum() - (ri * irisd).sum() + 1)
        return l1 + 0.5 * (1 - iou), float(l1), float(iou)
    g0 = st['gaze_' + v].copy(); best = (1e9, g0)
    with torch.no_grad():
        l, a_, b_ = loss_of(T(g0)); print(v, 'start gaze deg', np.degrees(g0).round(1), f'l1 {a_:.3f} iris IoU {b_:.3f}', flush=True)
        for gp in np.radians(np.arange(-20, 20.1, 2.5)):
            for gy in np.radians(np.arange(-30, 30.1, 2.5)):
                l, _, _ = loss_of(T([gp, gy]))
                if float(l) < best[0]: best = (float(l), np.array([gp, gy], np.float32))
    g = torch.tensor(best[1], device=DEV, requires_grad=True); o = torch.optim.Adam([g], lr=4e-3)
    for it in range(80):
        o.zero_grad(); l, _, _ = loss_of(g); l.backward(); o.step()
    with torch.no_grad():
        l, a_, b_ = loss_of(g); st['gaze_' + v] = g.detach().cpu().numpy().astype(np.float32)
        col, _, _, _ = S.render(Vb, S.eyes(ec, es, g), cam, tex, etex, sh, 1024); ys_, xs_ = np.nonzero(t['eye_in']); y0, y1, x0, x1 = ys_.min() - 30, ys_.max() + 30, xs_.min() - 30, xs_.max() + 30
        rc = (col.cpu().numpy()[..., ::-1] * 255).clip(0, 255).astype(np.uint8); eo = (t['eye_in'] * 255).astype(np.uint8)
        cv2.imwrite(f'{W15}/log/{TAG}_gaze_{v}.jpg', np.vstack([t['raw'][y0:y1, x0:x1], rc[y0:y1, x0:x1], cv2.cvtColor(eo[y0:y1, x0:x1], cv2.COLOR_GRAY2BGR)]))
    print(v, 'solved gaze deg', np.degrees(st['gaze_' + v]).round(1), f'l1 {a_:.3f} iris IoU {b_:.3f}', flush=True)
np.savez(fp, **st)
