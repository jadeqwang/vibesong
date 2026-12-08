# Shot converter for pitched xmn builds (xmn_rigbody.py pitch=): the glb rest leans by `pitch` in world (the fixed head keeps its world placement for
# the head proof). Shots written for the upright rig (posefix output, e.g. audit/body_x63.json) -> the same picture on the pitched rig.
# usage: xmn_tiltshots.py IN.json OUT.json BUILD_rigbody.json [mode]
#   cam  (default, Godot body shots): the CAMERA is tilted with the body (explicit pos + target + roll); limb poses conjugated q' = T q T^-1.
#        No bone carries the un-tilt (posing Hips by it hid the eye cards: the head shaders want the head in model space).
#   pose (CPU tools, xmn_stack.py): Hips' = q_hips * T^-1, other body bones q' = T q T^-1, target shifted by the Hips displacement.
#   head (head-proof shots, the head stays in world): only conjugate the limb poses.
# Head-internal bones (eyes, HeadTop_End) and "gaze" are never touched. T = rotation about +x (glTF) by pitch (nod-down) about the pivot.
import sys, json, numpy as np
from scipy.spatial.transform import Rotation as Rot
IN, OUT, RJ = sys.argv[1:4]; MODE = sys.argv[4] if len(sys.argv) > 4 else 'cam'; rep = json.load(open(RJ)); tl = rep.get('tilt')
shots = json.load(open(IN)); dg = None
if tl:
    T = Rot.from_euler('x', tl['pitch_deg'], degrees=True); Pv = np.array(tl['pivot_blender']); Ht = np.array(rep['joints']['Hips'])
    Tm = T.as_matrix(); Pg = np.array([Pv[0], Pv[2], -Pv[1]])                # pivot in glTF coords; the matrix is the same in both frames
    Hu = Pv + Tm.T @ (Ht - Pv); db = Ht - Hu; dg = np.array([db[0], db[2], -db[1]])
    e2q = lambda e: Rot.from_euler('YXZ', [e[1], e[0], e[2]], degrees=True)
    def q2e(q): y, x, z = q.as_euler('YXZ', degrees=True); return [round(float(x), 4), round(float(y), 4), round(float(z), 4)]
    KEEP = ('LeftEye', 'RightEye', 'HeadTop_End'); nrm = lambda a: a / np.linalg.norm(a)
    def basis(p, t):
        z = nrm(p - t); x = nrm(np.cross([0, 1.0, 0], z)); return x, np.cross(z, x), z
    for sh in shots:
        pz = sh.get('pose', {}); new = {b: (e if b in KEEP else q2e(T * e2q(e) * T.inv())) for b, e in pz.items()}
        if MODE == 'pose':
            qh = e2q(pz['Hips']) if 'Hips' in pz else Rot.identity(); new['Hips'] = q2e(qh * T.inv())
            sh['target'] = [round(float(x), 5) for x in (np.array(sh.get('target', [0, 1.465, 0]), float) + dg)]
        elif MODE == 'cam':
            assert sh.get('frames', 1) == 1, 'turntable frames: expand to single shots first'
            t = np.array(sh.get('target', [0, 1.465, 0]), float); y, p = np.radians(sh.get('yaw', 0.0)), np.radians(sh.get('pitch', 0.0))
            pos = np.array(sh['pos'], float) if 'pos' in sh else t + np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)]) * sh.get('dist', 2.2)
            x, yl, z = basis(pos, t); r = np.radians(sh.get('roll', 0.0)); up = np.cos(r) * yl - np.sin(r) * x
            pos2 = Pg + Tm @ (pos - Pg); t2 = Pg + Tm @ (t - Pg); up2 = Tm @ up; x2, y2, z2 = basis(pos2, t2)
            sh['pos'] = [round(float(v), 6) for v in pos2]; sh['target'] = [round(float(v), 6) for v in t2]
            sh['roll'] = round(float(np.degrees(np.arctan2(-up2 @ x2, up2 @ y2))), 4)
            for k in ('yaw', 'pitch', 'dist'): sh.pop(k, None)
        if pz or MODE == 'pose': sh['pose'] = new
json.dump(shots, open(OUT, 'w'), indent=1); print('TILTSHOTS', MODE, OUT, len(shots), 'shots', 'tilt', tl and tl['pitch_deg'])
