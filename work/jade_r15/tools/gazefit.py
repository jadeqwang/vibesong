# gazefit.py TAG : r2 per-view gaze re-solve after lid/eye geometry edits. For every view with mediapipe iris landmarks (468 = image-left iris, 473 = image-right),
# grid-search the shared gaze (pitch, yaw) so the model pupils (eye-mesh vertex furthest along each eye's forward axis) project onto the drawn iris centres.
# Edits gaze_VIEW in build/TAG_fit.npz.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
TAG = sys.argv[1]; fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz'); ec = st['ec']
side = S.eye_side.cpu().numpy() > 0.5; E0 = S.E0.cpu().numpy()
# pupil vertex = the eye-mesh vertex at the centre of the dark iris blob in the fitted eye texture (each half of the texture = one eye)
import eyelib20
et_ = cv2.imread(f'{W15}/build/{TAG}_etex.png'); H_, W_ = et_.shape[:2]
pf = eyelib20.pupil_front(S, st, W15); pup = [(q[0], q[1]) for q in pf]; etr = S.etri.long()   # r20 Jade: pupil = the eye-surface point under the drawn iris centre in the front view (fitted front gaze)
import json as _j
_j.dump([dict(tex=[float(q[2][0] * W_ - (0 if q[2][0] < 0.5 else W_ / 2) - 0.5), float((1 - q[2][1]) * H_ - 0.5), eyelib20.tex_iris_radius(et_[:, (0 if q[2][0] < 0.5 else W_ // 2):(W_ // 2 if q[2][0] < 0.5 else W_)], q[2][0] * W_ - (0 if q[2][0] < 0.5 else W_ / 2) - 0.5, (1 - q[2][1]) * H_ - 0.5)], drawn=[float(x) for x in q[5]]) for q in sorted(pf, key=lambda q: q[2][0])], open(f'{W15}/build/{TAG}_iriscal.json', 'w'))
print('GAZEFIT pupil uv', [q[2].round(4).tolist() for q in pf], 'front err px', [round(q[3], 2) for q in pf], 'tex R', [round(q[4], 1) for q in pf])
def pupil_px(Ve, cam):
    P = torch.stack([(Ve[etr[t_]] * T(w_.astype(np.float32))[:, None]).sum(0) for t_, w_ in pup]); _, px, _ = project(P, cam, 1024); return px.cpu().numpy()[:, :2]
for k in [k for k in st if k.startswith('gaze_')]:
    v = k[5:]; p_ = f'{W15}/metric/ref/{v}_mp.npy'
    GV = os.environ.get('GAZEVIEWS', '').split(',')
    if 'profile' in v or 'blink' in v or v == 'head_front' or not os.path.exists(p_) or (GV != [''] and v not in GV) or (GV == [''] and 'high_front' in v): continue   # r20: the front gaze is the calibration, never changed   # no iris in the blink; high_front mediapipe irises unreliable
    lm = np.load(p_)
    if len(lm) < 478: continue
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    di_ = eyelib20.drawn_iris(target(v)['raw'], lm); tgt_px = np.stack([di_[1][:2], di_[0][:2]])   # r20: limbus-circle centres (mediapipe's 3/4 irises are 2-4 px off)   # eye 0 (x>0) is image right
    g0 = st[k].copy(); best = (1e9, g0)
    if 'high_front' in v: g0 = st['gaze_head_front'].copy()   # r20: the fit's high_front gaze is a wild value (pitch 1.0 rad) that only worked with the baked texture
    def err(g):
        Ve = S.eyes(T(ec), T(st['es']), T(np.array(g, np.float32))); return float(np.linalg.norm(pupil_px(Ve, cam) - tgt_px, axis=1).mean())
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
