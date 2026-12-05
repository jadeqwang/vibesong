import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from r15lib import *
import cv2
D = load('build/r13d_base.npz')
print(D['Body']['vg_names'][:40]); print(D['Body']['mats'], {k: v for k, v in D['bone'].items()})
names = ['Body', 'Eyes', 'JadeHair', 'JadeJacket', 'JadeTop', 'LashLine']
Vs = []; Ts = []; ids = []; off = 0
for i, n in enumerate(names):
    d = D[n]; Vs.append(d['V']); Ts.append(d['tri'] + off); off += len(d['V'])
    ids.append(np.full(len(d['tri']), i * 10) + d['tri_mat'])
V = T(np.concatenate(Vs)); tri = T(np.concatenate(Ts), torch.int32); ids = np.concatenate(ids)
for vn, yaw in [('front', 0), ('q34_l', 40), ('profile_l', 90)]:
    clip, pix, _ = project(V, mkcam(yaw=yaw)); rast, _, _ = raster(clip, tri)
    tid = rast[0, ..., 3].long().cpu().numpy()
    m = np.where(tid > 0, ids[np.maximum(tid - 1, 0)], -1)
    pal = np.random.RandomState(1).randint(40, 255, (100, 3)); im = np.where(m[..., None] >= 0, pal[np.maximum(m, 0)], 0).astype(np.uint8)
    g = cv2.imread(f'../jade_r13_mh/godot_d/out/d29/tex_{vn}.png')
    e = cv2.Canny(g, 60, 150); im[e > 0] = (255, 255, 255)
    cv2.imwrite(f'log/chk_cam_{vn}.jpg', im)
# uv layout
d = D['Body']; cm = corner_mesh(d); uv = cm['uv']; im = np.zeros((1024, 2048, 3), np.uint8)
pal = [(200, 200, 200), (80, 200, 80), (80, 80, 255), (255, 80, 80)]
for t in range(len(d['tri'])):
    p = (uv[t * 3:t * 3 + 3] * [2048, 1024]); p[:, 1] = 1024 - p[:, 1]
    cv2.polylines(im, [p.astype(np.int32)], True, pal[d['tri_mat'][t]], 1)
cv2.imwrite('log/chk_uv.jpg', im)
print('uv range', uv.min(0), uv.max(0), [(m, (d['tri_mat'] == i).sum()) for i, m in enumerate(d['mats'])])
