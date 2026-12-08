# xmgf: close-ups of both cuffs (elbow/forearm) for a built pose. usage: XMG_BUILD=base.glb xmgf_cuffshots.py TAG -> audit/TAG_cuff.json
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig
TAG = sys.argv[1]; d = json.load(open(f'build/{TAG}_pose.json')); r = Rig(os.environ.get('XMG_BUILD', '../build/xmc90.glb'), meshes=('MaxBody',)); Q, X = r.fk(d['pose'])
S = []
for nm, sd in (('R', 'Right'), ('L', 'Left')):
    c = 0.65 * X[sd + 'ForeArm'] + 0.35 * X[sd + 'Hand']
    for yaw, pitch in ((0, 0), (24, 0), (-40, 0), (0, 50), (60, 10), (-80, 0)):
        S.append(dict(name=f'cuff{nm}_y{yaw:+04d}_p{pitch:02d}', yaw=yaw, pitch=pitch, roll=0, target=[round(float(v), 3) for v in c], res=[640, 640], pose=d['pose'], shapes={}, ortho=0.26, gaze=d['gaze']))
json.dump(S, open(f'audit/{TAG}_cuff.json', 'w')); print('CUFFSHOTS', len(S))
