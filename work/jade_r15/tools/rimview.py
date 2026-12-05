# rimview.py TAG [view] : overlay of the lid-rim polygon (skin/MH_EyeBag border) of both eyes, projected with the fit camera, on the drawing + its eye_in mask.
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
TAG = sys.argv[1]; v = sys.argv[2] if len(sys.argv) > 2 else 'head_front'
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; Vb = st['Vb']; ec = st['ec']
p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
t = target(v); img = t['raw'].copy(); em = t['eye_in'].astype(np.uint8)
cnts, _ = cv2.findContours(em, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(img, cnts, -1, (0, 255, 0), 1)
tnp = b['tri']; tm = b['tri_mat']; mats = list(b['mats']); sk_t = tnp[S.tri_inner.cpu().numpy() < 0.5]
def edges(tt): ee = np.concatenate([tt[:, [0, 1]], tt[:, [1, 2]], tt[:, [2, 0]]]); ee.sort(1); return set(map(tuple, ee))
bag = tnp[tm == mats.index('MH_EyeBag')]; re = np.array(sorted(edges(bag) & edges(sk_t)))
_, pv, _ = project(T(Vb.astype(np.float32)), cam, 1024); pv = pv.cpu().numpy()
for a, c in re: cv2.line(img, tuple(np.round(pv[a, :2]).astype(int)), tuple(np.round(pv[c, :2]).astype(int)), (0, 0, 255), 1)
_, pe, _ = project(T(ec.astype(np.float32)), cam, 1024); pe = pe.cpu().numpy()
x0, x1 = int(pe[:, 0].min() - 80), int(pe[:, 0].max() + 80); y0 = int(pe[:, 1].mean() - 45)
cv2.imwrite(f'/home/jade/Documents/vibesong/work/jade_r15/tmp/eyes/rim_{v}.png', cv2.resize(img[y0:y0 + 90, x0:x1], None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST))
print('rim edges', len(re))
