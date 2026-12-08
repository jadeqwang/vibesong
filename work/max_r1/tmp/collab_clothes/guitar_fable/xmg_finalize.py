# Final guitar pose file: solved arms + head/neck turned to the fretboard + eye gaze aimed at the fretting fingers.
# usage: xmg_finalize.py POSE_IN.json POSE_OUT.json [neck_p= neck_y= head_p= head_y=]
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
d = json.load(open(sys.argv[1])); kw = dict(a.split('=') for a in sys.argv[3:] if '=' in a)
p = d['pose']; p['Neck'] = [float(kw.get('neck_p', 7)), float(kw.get('neck_y', 8)), 0.0]; p['Head'] = [float(kw.get('head_p', 9)), float(kw.get('head_y', 10)), 0.0]
r = Rig(os.environ.get('XMG_BUILD', f'{D}/build/xmc70.glb')); Q, X = r.fk(p)
tgt = X['LeftHandMiddle2']; eye = 0.5 * (X['LeftEye'] + X['RightEye']); dw = tgt - eye; dw /= np.linalg.norm(dw)
dh = Q['Head'].inv().apply(dw); gaze = [round(float(np.degrees(np.arcsin(-dh[1]))), 2), round(float(np.degrees(np.arctan2(dh[0], dh[2]))), 2)]
d['gaze'] = gaze; d['gaze_target'] = 'LeftHandMiddle2 (fretting fingers)'
json.dump(d, open(sys.argv[2], 'w'), indent=1); print('FINAL', sys.argv[2], 'gaze', gaze, 'eye->target m', round(float(np.linalg.norm(tgt - eye)), 3))
