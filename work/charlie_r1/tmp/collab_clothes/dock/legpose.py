"""Shot-pose stance (xcc26+): the MPFB A-stance put the ankles ~5.5 cm outside the hips (drawing: feet roughly under the hips).
Adds DEG of inward roll to both UpLeg bones (Left z -DEG, Right z +DEG) and the same outward on the Foot bones (feet stay flat)
in every shot of IN. usage: legpose.py IN.json OUT.json DEG [GLB|-] [TOE_OUT_DEG=0]  (GLB: report hip/ankle x for the first shot)"""
import sys, json, numpy as np
src, dst, deg = sys.argv[1], sys.argv[2], float(sys.argv[3]); S = json.load(open(src))
YAW = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0   # toe-out yaw on the Foot bones (model-space y)
for s in S:
    p = s.setdefault('pose', {})
    for b, sg in (('LeftUpLeg', -1), ('RightUpLeg', 1), ('LeftFoot', 1), ('RightFoot', -1)):
        e = p.get(b, [0.0, 0.0, 0.0]); p[b] = [e[0], e[1], e[2] + sg*deg]
    for b, sg in (('LeftFoot', 1), ('RightFoot', -1)):
        e = p[b]; p[b] = [e[0], e[1] + sg*YAW, e[2]]
json.dump(S, open(dst, 'w'), indent=1)
if len(sys.argv) > 4 and sys.argv[4] != '-':
    sys.path.insert(0, '.'); import glbpose as g
    D = g.load(sys.argv[4]); jp = g.joint_pos(D, S[0]['pose'])
    print('LEGPOSE', S[0]['name'], {k: np.round(jp[k], 3).tolist() for k in ('LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightFoot')})
print('LEGPOSE +%.2f deg inward ->' % deg, dst)
