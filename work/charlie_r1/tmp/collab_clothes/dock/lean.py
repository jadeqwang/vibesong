"""Neck lean in the profile view (deg, + = top forward): centre line of the neck silhouette (front & back edges, hair excluded)
between y_lo and y_hi, drawing vs builds; also front-edge and back-edge lean. usage: lean.py TAG... [--y 1.31 1.355]"""
import sys, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes'); import camlib as cl
args = [a for a in sys.argv[1:] if not a.startswith('--')]; ylo, yhi = 1.31, 1.355
if '--y' in sys.argv: i = sys.argv.index('--y'); ylo, yhi = float(sys.argv[i+1]), float(sys.argv[i+2]); args = args[:-2]
C = np.load('seg_body_turn.npz')['cls']; r = json.load(open('xcc_cam2.json'))[2]; s = r['px_per_m']; cam = (r['yaw'], r['pitch'], r['roll'], s, r['cx'], r['cy'])
x0, x1 = r['crop']
def lean(mask):
    rows = range(int(cl.project(np.array([[0, yhi, 0]]), *cam)[0][1]), int(cl.project(np.array([[0, ylo, 0]]), *cam)[0][1]))
    F, B, Y = [], [], []
    for yy in rows:
        a = np.flatnonzero(mask[yy, x0:x1])
        if len(a) < 2: continue
        # the neck run: the longest contiguous run
        runs = np.split(a, np.flatnonzero(np.diff(a) > 1)+1); run = max(runs, key=len)
        F.append(run[0]); B.append(run[-1]); Y.append(yy)
    Y = np.array(Y, float); out = {}
    for nm, X in (('front', np.array(F, float)), ('back', np.array(B, float)), ('centre', (np.array(F)+np.array(B))/2)):
        k = np.polyfit(Y, X, 1)[0]   # dx/dy (px); profile faces -x (nose left): top forward = x smaller at smaller y -> k > 0
        out[nm] = round(float(np.degrees(np.arctan(k))), 1)
    out['width_cm'] = round(float(np.mean(np.array(B)-np.array(F))/s*100), 1)
    return out
fig = (C > 0) & (C != 5) & (C != 6)
print('y %.3f-%.3f drawing' % (ylo, yhi), lean(fig))
for T in args:
    m = np.load(f'male/meas_{T}.npz')['side']; print(T, lean(m == 1))
