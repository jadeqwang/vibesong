# xmgf: close-up shot list for the two hands + sleeves of a built pose. usage: xmgf_shots.py TAG
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig
TAG = sys.argv[1]; d = json.load(open(f'build/{TAG}_pose.json')); r = Rig(os.environ.get('XMG_BUILD', '../build/xmc90.glb'), meshes=('MaxBody',)); Q, X = r.fk(d['pose'])
S = []
def shot(name, tgt, yaw, pitch, ortho): S.append(dict(name=name, yaw=yaw, pitch=pitch, roll=0, target=[round(float(v), 3) for v in tgt], res=[768, 768], pose=d['pose'], shapes={}, ortho=ortho, gaze=d['gaze']))
hr = 0.5 * (X['RightHand'] + X['RightHandMiddle2']); hl = 0.5 * (X['LeftHand'] + X['LeftHandMiddle2'])
for nm, c in (('strum', hr), ('fret', hl)):
    shot(f'{nm}_front', c, 0, 0, 0.32); shot(f'{nm}_q24', c, 24, 0, 0.32); shot(f'{nm}_top', c, 0, 55, 0.32); shot(f'{nm}_side', c, -60 if nm == 'strum' else 70, 10, 0.32)
shot('arms_front', [0, 1.05, 0], 0, 0, 0.85); shot('arms_q24', [0, 1.05, 0], 24, 0, 0.85); shot('arms_qm35', [0, 1.05, 0], -35, 0, 0.85); shot('back', [0, 1.1, 0], 180, 0, 0.95)
json.dump(S, open(f'audit/{TAG}_hands.json', 'w'))
# drawing-matched torso frames (drawing crop x 265..765 / 850..1350, y 150..620 of body_guitar.png; fig h 939 px = 1.7014 m)
M = []; c = np.cos(np.radians(24)); s_ = np.sin(np.radians(24))
def mshot(name, tgt, yaw): M.append(dict(name=name, yaw=yaw, pitch=0, roll=0, target=[round(float(v), 3) for v in tgt], res=[1000, 940], pose=d['pose'], shapes={}, ortho=0.852, gaze=d['gaze']))
mshot('mt_front', [0.134, 1.040, 0.0], 0); mshot('mt_q24', [0.141 * c, 1.040, -0.141 * s_], 24)
B = json.load(open(f'audit/{TAG}_body.json')); json.dump(M + [b for b in B if b['name'].startswith('body_guitar')], open(f'audit/{TAG}_match.json', 'w')); print('SHOTS', len(S))
