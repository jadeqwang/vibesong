"""After xcc_posefix: re-aim each limb root (Arm, UpLeg) so its end joint (Hand, Foot) lands on the ray to where the OLD glb's
end joint was in the OLD shot (the camera-solved drawing pose), since the new body's shoulders/hips are wider. One root rotation
(shortest arc, model space, composed per viewer.gd: global = Qparent*q). usage: xcc_posematch.py OLD.glb OLDSHOTS NEW.glb NEWSHOTS OUT"""
import sys, json, numpy as np
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes'); import glbpose as gp
OG, OS, NG, NS, OUT = sys.argv[1:6]
Do, Dn = gp.load(OG), gp.load(NG); olds = {s['name']: s for s in json.load(open(OS))}; news = json.load(open(NS))
eul2q = lambda e: Rot.from_euler('YXZ', np.radians([e[1], e[0], e[2]]))
def q2eul(q): y, x, z = q.as_euler('YXZ'); return [round(float(np.degrees(v)), 4) for v in (x, y, z)]
for sh in news:
    p = sh.get('pose', {}); po = olds[sh['name']].get('pose', {}); Jo = gp.joint_pos(Do, po)
    for root, end in (('LeftArm', 'LeftHand'), ('RightArm', 'RightHand'), ('LeftUpLeg', 'LeftFoot'), ('RightUpLeg', 'RightFoot')):
        Jn = gp.joint_pos(Dn, p); a = Jn[end]-Jn[root]; b = Jo[end]-Jn[root]
        a /= np.linalg.norm(a); b /= np.linalg.norm(b); ax = np.cross(a, b); s = np.linalg.norm(ax)
        if s < 1e-6: continue
        # global delta R applied on top of the root's global rotation: Qroot' = R*Qroot -> q' = Qparent^-1 R Qparent q (parent unposed => q' = R q)
        R = Rot.from_rotvec(ax/s*np.arctan2(s, a@b)); q = eul2q(p[root]) if root in p else Rot.identity()
        p[root] = q2eul(R*q)
    sh['pose'] = p
json.dump(news, open(OUT, 'w'), indent=1); print('POSEMATCH', len(news))
