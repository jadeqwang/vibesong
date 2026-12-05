# gazefit.py TAG : r2 per-view gaze re-solve after lid/eye geometry edits. For every view with mediapipe iris landmarks (468 = image-left iris, 473 = image-right),
# grid-search the shared gaze (pitch, yaw) so the model pupils (eye-mesh vertex furthest along each eye's forward axis) project onto the drawn iris centres.
# Edits gaze_VIEW in build/TAG_fit.npz.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
TAG = sys.argv[1]; fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz'); ec = st['ec']
side = S.eye_side.cpu().numpy() > 0.5; E0 = S.E0.cpu().numpy()
# pupil vertex = the eye-mesh vertex at the centre of the dark iris blob in the fitted eye texture (each half of the texture = one eye)
et_ = cv2.imread(f'{W15}/build/{TAG}_etex.png'); H_, W_ = et_.shape[:2]; lum_ = et_.sum(2) / 3; euv = S.euv.cpu().numpy(); etr = S.etri.cpu().numpy().reshape(-1); pup = [None, None]
for h in (0, 1):
    m_ = np.zeros_like(lum_, bool); m_[:, h * W_ // 2:(h + 1) * W_ // 2] = True; d_ = (lum_ < np.percentile(lum_[m_], 4)) & m_; ys, xs = np.nonzero(d_); u_ = (xs.mean() + 0.5) / W_; v_ = 1 - (ys.mean() + 0.5) / H_
    j = np.argmin(((euv - [u_, v_]) ** 2).sum(1)); vi = etr[j]; pup[0 if side[vi] else 1] = vi
    print('GAZEFIT pupil uv %.3f %.3f vertex' % (u_, v_), vi, 'eye', 0 if side[vi] else 1)
for k in [k for k in st if k.startswith('gaze_')]:
    v = k[5:]; p_ = f'{W15}/metric/ref/{v}_mp.npy'
    if 'profile' in v or 'blink' in v or 'high_front' in v or not os.path.exists(p_): continue   # no iris in the blink; high_front mediapipe irises unreliable
    lm = np.load(p_)
    if len(lm) < 478: continue
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    tgt_px = np.stack([lm[473, :2], lm[468, :2]])   # eye 0 (x>0) is image right
    g0 = st[k].copy(); best = (1e9, g0)
    def err(g):
        Ve = S.eyes(T(ec), T(st['es']), T(np.array(g, np.float32))); _, px, _ = project(Ve[pup], cam, 1024); return float(np.linalg.norm(px.cpu().numpy()[:, :2] - tgt_px, axis=1).mean())
    e0 = err(g0); g = g0.copy(); step = 0.08
    for _ in range(40):
        imp = False
        for d in ((step, 0), (-step, 0), (0, step), (0, -step)):
            gn = g + np.array(d, np.float32); en = err(gn)
            if en < best[0]: best = (en, gn); imp = True
        if imp: g = best[1]
        else: step /= 2
        if step < 0.002: break
    st[k] = best[1].astype(st[k].dtype); print('GAZEFIT', v, 'err px %.2f -> %.2f' % (e0, best[0]), 'gaze', g0.round(3), '->', best[1].round(3), flush=True)
np.savez(fp, **st)
