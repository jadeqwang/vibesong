# dbg_eye.py TAG : eye_in / eye_out target masks vs rendered eyeball mask per view (debug for the l_eye term)
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz')
tex = T(cv2.imread(f'{W15}/build/{TAG}_tex.png')[::-1, :, ::-1] / 255.0); etex = T(cv2.imread(f'{W15}/build/{TAG}_etex.png')[::-1, :, ::-1] / 255.0)
tiles = []
for v in ['head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r']:
    p = st['cam_' + v]; B = cam_basis(T(p[0]), T(p[1]), T(p[2])); cam = dict(yaw=T(p[0]), pitch=T(p[1]), roll=T(p[2]), size=torch.exp(T(p[3])), target=T(st['camt_' + v]) + float(p[4]) * B[0] + float(p[5]) * B[1])
    with torch.no_grad(): col, m_all, m_eye, aux = S.render(T(st['Vb']), S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v])), cam, tex, etex, T(st['sh']), 1024)
    t = target(v); im = t['raw'].copy() // 2 if 'ren' not in sys.argv else (col.cpu().numpy()[..., ::-1] * 255).clip(0, 255).astype(np.uint8) // 2
    im[t['eye_in']] = (0, 255, 0); im[(m_eye.cpu().numpy() > 0.5)] = im[(m_eye.cpu().numpy() > 0.5)] // 2 + (0, 0, 127)
    cv2.putText(im, v, (20, 40), 0, 1, (255, 255, 255), 2); tiles.append(cv2.resize(im[250:650, 250:850], (450, 300)))
cv2.imwrite(f'{W15}/log/dbg_eye_{TAG}.jpg', np.hstack(tiles))
