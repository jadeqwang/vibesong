# lidfit.py TAG [iters=2] : r2 lid-opening sculpt. In the front view, the geometric eye opening (pixels where the eyeball is seen through the skin) is warped onto the
# drawn opening (mediapipe eye contour of the front turnaround, grown onto sclera/iris pixels): a radial 2D warp about the drawn opening's centre, full inside the opening,
# fading out by 2.2x its radius, applied to skin + eye-bag vertices near each eye in the camera plane. Then lidwrap-style push keeps every skin vertex outside the eyeball.
# The fit painted skin colour onto the eyeball wherever the geometric opening was too big; in 3/4 views that eyeball white showed past the outer corner.
# Edits Vb in build/TAG_fit.npz. Overlay: log/lidfit_TAG.png (green drawn, red before, yellow after).
import sys, os, subprocess; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); ITERS = int(Aa.get('iters', os.environ.get('LIDITERS', 2))); GAIN = float(os.environ.get('LIDGAIN', '1.0'))
fp = f'{W15}/build/{TAG}_fit.npz'; S = Scene(f'{W15}/build/r13d_base.npz'); v = 'head_front'; RZ = 2048
tri = S.btri.long(); t = target(v); raw = t['raw']
lm = np.load(f'{W15}/metric/ref/head_front_mp.npy')
RI = [[33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]]
hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV).astype(np.float32); notskin = ((hsv[..., 1] < 70) & (hsv[..., 2] > 150)) | (hsv[..., 2] < 95)   # sclera (pale, low sat) or iris/pupil (dark)
def drawn(i):
    m = np.zeros(raw.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(lm[RI[i], :2]).astype(np.int32)], 1)
    grow_ = cv2.dilate(m, np.ones((7, 7), np.uint8)) & notskin.astype(np.uint8)
    m2 = m | grow_; n_, lab = cv2.connectedComponents(m2); o_ = (lab == lab[int(lm[RI[i], 1].mean()), int(lm[RI[i], 0].mean())]).astype(np.uint8)
    if os.environ.get('E27_OPEN'):   # r24 eyes: the mediapipe polygon cuts the drawn iris ~1.3 mm above its bottom (mesh lower lid sculpted too high + straight): add the lower limbus ellipse, smooth, lower half out by E27_OPEN_GROW px (tools/eyeopen27.py); unset = q10b
        import eyeopen27; o_ = eyeopen27.improve(o_, raw, lm, grow=float(os.environ.get('E27_OPEN_GROW', '2')))
    return o_
OD = [drawn(0), drawn(1)]
def opening(st):
    Vb = T(st['Vb']); p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v])); fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); front_t = ((fn @ B.T)[:, 2] > 0)
    nf = int(front_t.sum()); Vall = torch.cat([Vb, Ve]); tri_all = torch.cat([tri[front_t], S.etri.long() + len(Vb)]).int(); clip, _, _ = project(Vall, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], tri_all, (RZ, RZ)); tid = rast[0, ..., 3].long() - 1; eyepx = ((tid >= nf) & (rast[0, ..., 3] > 0)).cpu().numpy().astype(np.uint8)
    eyepx = cv2.resize(eyepx, (1024, 1024), interpolation=cv2.INTER_AREA); return eyepx, cam, B
def radial(m, c, n=90):
    th = np.linspace(-np.pi, np.pi, n, endpoint=False); r = np.zeros(n)
    for k, a in enumerate(th):
        rr = np.arange(0, 60, 0.25); xs = np.round(c[0] + rr * np.cos(a)).astype(int).clip(0, 1023); ys = np.round(c[1] + rr * np.sin(a)).astype(int).clip(0, 1023); inside = m[ys, xs] > 0
        r[k] = rr[np.nonzero(inside)[0].max()] if inside.any() else 0
    r = np.convolve(np.concatenate([r[-2:], r, r[:2]]), np.ones(5) / 5, 'valid'); return th, r
st = dict(np.load(fp)); overlay = raw.copy()
for it in range(ITERS):
    og, cam, B = opening(st); Vb = st['Vb'].astype(np.float64); ppm = 1024 / float(cam['size'])
    _, pv, _ = project(T(st['Vb']), cam, 1024); pv = pv.cpu().numpy()[:, :2]; ec = st['ec']
    n_, lab = cv2.connectedComponents(og); disp = np.zeros_like(Vb)
    for i in range(2):
        c = np.argwhere(OD[i]).mean(0)[::-1]; k_ = lab[int(c[1]), int(c[0])]
        if k_ == 0: print('LIDFIT no geometric opening at eye', i); continue
        ogi = (lab == k_).astype(np.uint8); th, rg = radial(ogi, c); _, rd = radial(OD[i], c)
        if it == 0: cv2.drawContours(overlay, cv2.findContours(ogi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, (0, 0, 255), 1)
        d = pv - c; r = np.linalg.norm(d, axis=1); a = np.arctan2(d[:, 1], d[:, 0]); rgv = np.interp(a, th, rg, period=2 * np.pi); rdv = np.interp(a, th, rd, period=2 * np.pi)
        near3 = np.linalg.norm(Vb - ec[1 - i], axis=1) < 0.03;   # ec[0] is x>0 = image right, mediapipe RI[0] = image left
        rho = r / np.maximum(rgv, 1e-3)
        f = np.where(rho <= 1, 1.0, np.clip((2.2 - rho) / 1.2, 0, 1) ** 2 * (3 - 2 * np.clip((2.2 - rho) / 1.2, 0, 1))) * near3
        s = 1 + (rdv / np.maximum(rgv, 1e-3) - 1) * f * GAIN; dpx = d * (s - 1)[:, None]   # image px (x right, y down)
        disp += (dpx[:, :1] * B[0].cpu().numpy()[None] - dpx[:, 1:2] * B[1].cpu().numpy()[None]) / ppm
        print('LIDFIT iter', it, 'eye', i, 'opening px geo', int(ogi.sum()), 'drawn', int(OD[i].sum()), 'IoU %.3f' % ((ogi & OD[i]).sum() / max(1, (ogi | OD[i]).sum())), 'max move mm %.2f' % (np.linalg.norm(disp, axis=1).max() * 1000), flush=True)
    st['Vb'] = (Vb + disp).astype(st['Vb'].dtype); np.savez(fp, **st)
    subprocess.run([sys.executable, f'{W15}/tools/lidwrap.py', TAG], check=True); st = dict(np.load(fp))
og, _, _ = opening(st)
for i in range(2):
    cv2.drawContours(overlay, cv2.findContours(OD[i], cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, (0, 255, 0), 1)
n_, lab = cv2.connectedComponents(og)
for i in range(2):
    c = np.argwhere(OD[i]).mean(0)[::-1]; ogi = (lab == lab[int(c[1]), int(c[0])]).astype(np.uint8)
    cv2.drawContours(overlay, cv2.findContours(ogi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, (0, 255, 255), 1)
    print('LIDFIT final eye', i, 'IoU %.3f' % ((ogi & OD[i]).sum() / max(1, (ogi | OD[i]).sum())))
y0 = int(lm[RI[0], 1].mean()) - 35; x0 = int(lm[RI[0], 0].min()) - 40; x1 = int(lm[RI[1], 0].max()) + 40
cv2.imwrite(f'{W15}/log/lidfit_{TAG}.png', cv2.resize(overlay[y0:y0 + 70, x0:x1], None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST))
