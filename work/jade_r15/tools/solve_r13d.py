import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from r15lib import *
M = Model('build/r13d_base.npz')
g = cv2.imread('../jade_r13_mh/godot_d/out/d29/tex_front.png')
att = attach_landmarks(M, g, mkcam(0)); print('attached', att['valid'].sum(), 'of 478')
np.savez('build/r13d_att.npz', **att)
P, N = lm_points(M, att)
YAW = {'head_front': 0, 'head_q34_l': 40, 'head_q34_r': -40, 'head_q34_high': 35, 'head_q34_low': 35, 'head_high_front': 0}
for persp in (False, True):
    print('persp', persp)
    for v, y in YAW.items():
        lm = np.load(f'metric/ref/{v}_mp.npy')
        cam, r, vis, _ = solve_cam(P, N, lm, y, persp=persp)
        rv = r[vis & att['valid'][INNER]]
        print(f"  {v:16s} rms {np.sqrt((rv**2).mean())/FH*100:.2f}% med {np.median(rv)/FH*100:.2f}%  yaw {math.degrees(cam['yaw']):.1f} pitch {math.degrees(cam['pitch']):.1f} roll {math.degrees(cam['roll']):.1f} size {float(cam['size']):.4f} dist {float(cam.get('dist', 0)):.2f} nvis {vis.sum()}")
