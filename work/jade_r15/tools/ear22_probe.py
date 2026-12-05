# ear22_probe.py TAG [out] : r21 ear. Model head silhouette (green line) over the drawing with the drawn skin mask edge (red), ear boxes, per view. tmp/r22_ear/probe_TAG.jpg
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import geoclean
import nvdiffrast.torch as dr
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; V0, tri, A, N0, skin_t = geoclean.topo(); ear_all = b['w_ears'] > 0.5
V = st['Vb'].astype(np.float64); RR = '/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'
def sil(Vx, cam, R=2048):
    clip, pix, _ = project(T(Vx.astype(np.float32)), cam, 1024); c_ = clip.clone(); c_[:, 1] = -c_[:, 1]; rast, _ = dr.rasterize(ctx(), c_[None], S.btri.int(), (R, R)); return (rast[0, ..., 3] > 0).cpu().numpy(), pix.cpu().numpy() * (R / 1024)
def fcam(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1])
tiles = []
for v in ('head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r'):
    m, px = sil(V, fcam(v)); ref = cv2.resize(cv2.imread(f'{RR}/{v}.png'), (2048, 2048), interpolation=cv2.INTER_CUBIC); sk = np.load(f'{W15}/metric/ref/{v}_masks.npz')['skin'].astype(np.uint8); sk = cv2.resize(sk, (2048, 2048), interpolation=cv2.INTER_NEAREST)
    for sx in (1, -1):
        pe = px[ear_all & (V0[:, 0] * sx > 0)]; x0, y0 = (pe.min(0) - 60).astype(int).clip(0, 2047); x1, y1 = (pe.max(0) + 60).astype(int).clip(0, 2047)
        if x1 - x0 < 60: continue
        im = ref[y0:y1, x0:x1].copy(); a = m[y0:y1, x0:x1].astype(np.uint8); s_ = sk[y0:y1, x0:x1]
        im[(s_ - cv2.erode(s_, np.ones((3, 3), np.uint8))) > 0] = (0, 0, 255); im[(a - cv2.erode(a, np.ones((3, 3), np.uint8))) > 0] = (0, 255, 0)
        im = cv2.resize(im, (int(im.shape[1] * 420 / im.shape[0]), 420)); cv2.putText(im, v[5:] + ('L' if sx > 0 else 'R'), (5, 16), 0, 0.5, (255, 255, 0), 1); tiles.append(im)
os.makedirs(f'{W15}/tmp/r22_ear', exist_ok=True); cv2.imwrite(f'{W15}/tmp/r22_ear/probe_{TAG}.jpg', np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 90]); print('PROBE', [t.shape for t in tiles])
