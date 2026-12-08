"""Silhouette shoulder slope (deg) from 6.5 cm to 14.3 cm off the head centre (front/back views), drawing vs builds, plus
model-minus-drawing shoulder-line offsets per column. usage: trapsil.py TAG [TAG...] (meas_TAG.npz from xcc_bodymeas)"""
import sys, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes'); import camlib as cl
C = np.load('seg_body_turn.npz')['cls']; cams = json.load(open('xcc_cam2.json'))
for pi, v in ((0, 'front'), (3, 'back')):
    r = cams[pi]; s = r['px_per_m']; cam = (r['yaw'], r['pitch'], r['roll'], s, r['cx'], r['cy'])
    hc = cl.project(np.array([[0, 1.40, 0]]), *cam)[0]; y0 = int(cl.project(np.array([[0, 1.367, 0.09]]), *cam)[0][1])+2
    fig = (C > 0) & (C != 5) & (C != 6)
    def top(mk, d):
        o = []
        for sd in (-1, 1):
            a = np.flatnonzero(mk[y0:, int(hc[0]+sd*d*s)]); o.append(a[0]+y0 if len(a) else np.nan)
        return np.nanmean(o)
    ang = lambda m: np.degrees(np.arctan2(top(m, 0.143)-top(m, 0.065), 0.078*s))
    line = '%s drawing %.1f' % (v, ang(fig))
    for T in sys.argv[1:]:
        m = np.load(f'male/meas_{T}.npz')[v] == 1
        offs = ' '.join('%d:%+.1f' % (round(d*100), (top(m, d)-top(fig, d))/s*100) for d in np.arange(0.06, 0.141, 0.02))
        line += ' | %s %.1f [%s]' % (T, ang(m), offs)
    print(line)
