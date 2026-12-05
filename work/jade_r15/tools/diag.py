# diag.py TAG : overlays of the fit state vs reference (50/50 blend, and silhouette edges), displacement stats
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz'))
S = Scene(f'{W15}/build/r13d_base.npz')
keep = (S.V0[S.btri][:, :, 1].max(1).values > 1.30) & (S.tri_inner < 0.5); kt = torch.cat([keep, torch.ones(len(S.etri), dtype=torch.bool, device=DEV)])
S.ptri = S.ptri[kt]; S.ctri = S.ctri[kt]; S.is_eye_tri = S.is_eye_tri[kt]
Vb = T(st['Vb']); d = (Vb - S.V0).cpu().numpy(); n = np.linalg.norm(d, axis=1); V0 = S.V0.cpu().numpy()
print('disp mm: max', n.max() * 1000, 'p99', np.percentile(n, 99) * 1000, 'p90', np.percentile(n[n > 0], 90) * 1000, 'median(free)', np.median(n[n > 0]) * 1000)
for name, m in [('front face z>0.04', V0[:, 2] > 0.04), ('back z<-0.05', V0[:, 2] < -0.05), ('top y>1.58', V0[:, 1] > 1.58), ('ears', S.D['Body']['w_ears'] > 0.5), ('neck y<1.38', (V0[:, 1] < 1.38) & (V0[:, 1] > 1.315))]:
    print(f'  {name:20s} mean {n[m].mean() * 1000:.1f} max {n[m].max() * 1000:.1f}  mean d {(d[m].mean(0) * 1000).round(1)}')
i = n.argmax(); print('argmax vert', i, V0[i], d[i] * 1000)
tex = T(cv2.imread(f'{W15}/build/{TAG}_tex.png')[::-1, :, ::-1].copy() / 255.0); etex = T(cv2.imread(f'{W15}/build/{TAG}_etex.png')[::-1, :, ::-1].copy() / 255.0)
tiles = []
for k in st:
    if not k.startswith('cam_'): continue
    v = k[4:]; p = T(st[k]); B = cam_basis(p[0], p[1], p[2]); cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1])
    print(f"{v:16s} yaw {math.degrees(p[0]):.1f} pitch {math.degrees(p[1]):.1f} roll {math.degrees(p[2]):.1f} size {float(torch.exp(p[3])):.4f} gaze {np.degrees(st['gaze_' + v]).round(1)}")
    with torch.no_grad(): col, m_all, m_eye, aux = S.render(Vb, S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v])), cam, tex, etex, T(st['sh']), 1024)
    t = target(v); r = ((col + (1 - m_all[..., None]) * 0.83).cpu().numpy()[..., ::-1] * 255).clip(0, 255).astype(np.uint8)
    bl = (r.astype(np.float32) * 0.5 + t['raw'] * 0.5).astype(np.uint8)
    e = t['raw'].copy(); mm = (m_all.cpu().numpy() > 0.5).astype(np.uint8); cs, _ = cv2.findContours(mm, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); cv2.drawContours(e, cs, -1, (0, 255, 0), 1)
    me = (m_eye.cpu().numpy() > 0.5).astype(np.uint8); cs, _ = cv2.findContours(me, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); cv2.drawContours(e, cs, -1, (255, 255, 0), 1)
    e[t['w'] == 0] = e[t['w'] == 0] // 2
    tiles.append(np.vstack([r[100:800, 162:862], bl[100:800, 162:862], e[100:800, 162:862]]))
cv2.imwrite(f'{W15}/build/{TAG}_diag.jpg', cv2.resize(np.hstack(tiles), None, fx=0.45, fy=0.45, interpolation=cv2.INTER_AREA))
print('sh', st['sh'].round(3).tolist(), 'ec', st['ec'], 'es', st['es'])
