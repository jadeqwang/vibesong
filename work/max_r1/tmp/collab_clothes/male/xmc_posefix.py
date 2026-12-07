# Convert shot pose dicts written for the OLD rest (r24x1: Jade r12 skeleton, T-pose arms) to a glb with a different rest
# skeleton (round 3b MPFB A-pose rig), so every limb bone ends up pointing the same way as before.
# Viewer semantics (godot viewer.gd _pose): each entry is a MODEL-space rotation about the bone origin, Godot Euler (YXZ,
# degrees); they compose down the chain: final global rot of bone b  Q_b = Q_parent * q_b.
# New:  Q'_b = Q_b * R_b, R_b = shortest rotation taking the NEW rest bone direction onto the OLD one (limb chains only;
# spine/neck/head and the clavicles keep R = I: head untouched when the spine is not posed, clavicle keeps MPFB's slope);  q'_b = Q'_parent^-1 * Q'_b.
# usage: xmc_posefix.py OLD.glb NEW.glb IN_shots.json OUT_shots.json
import sys, json, numpy as np
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); from xmc_glb import GLB
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/male'); import xmc_skel as xs
OLD, NEW, IN, OUTJ = sys.argv[1:5]
def skel(path):
    g = GLB(path); Gm = xs.node_globals(g.J); sk = g.J['skins'][0]; N = g.J['nodes']
    names = [N[j]['name'] for j in sk['joints']]; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
    pos = {N[j]['name']: Gm[j][:3, 3].copy() for j in sk['joints']}             # glTF (= Godot model) frame
    parent = {N[j]['name']: (N[par[j]]['name'] if j in par and N[par[j]]['name'] in names else None) for j in sk['joints']}
    return names, pos, parent
names, PO, parent = skel(OLD); names2, PN, _ = skel(NEW); assert names == names2
LIMB = ('Shoulder', 'Arm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'Toe')
child = {}
for n in names:
    ks = [c for c in names if parent[c] == n and not c.startswith('Spring')]
    pref = [c for c in ks if 'Middle1' in c] + [c for c in ks if c.endswith(('ForeArm', 'Arm', 'Hand', 'Leg', 'Foot', 'ToeBase', '2', '3'))] + ks
    child[n] = pref[0] if pref else None
def shortest(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); ax = np.cross(a, b); s = np.linalg.norm(ax); c = a @ b
    if s < 1e-9: return Rot.identity()
    return Rot.from_rotvec(ax / s * np.arctan2(s, c))
Rb = {}
for n in names:                                   # parents first (glTF joint order lists parents before children here)
    p = parent[n]
    if n.endswith('Shoulder') or n.endswith(('Foot', 'ToeBase')):   # clavicle + feet keep the body's own rest angle (old r24x1 foot pitched 29 deg down vs MPFB 17: heels lifted)
        Rb[n] = Rot.identity()
    elif any(t in n for t in LIMB) and not n.startswith('Spring') and child[n]:
        Rb[n] = shortest(PN[child[n]] - PN[n], PO[child[n]] - PO[n])
    else:
        Rb[n] = Rb[p] if (p and any(t in n for t in LIMB) and not n.startswith('Spring')) else Rot.identity()
def eul2q(e): x, y, z = np.radians(e); return Rot.from_euler('YXZ', [y, x, z])
def q2eul(q): y, x, z = q.as_euler('YXZ'); return [round(float(np.degrees(v)), 4) for v in (x, y, z)]
order = []
def visit(n):
    order.append(n)
    for c in names:
        if parent[c] == n: visit(c)
for r in [n for n in names if parent[n] is None]: visit(r)
shots = json.load(open(IN))
for sh in shots:
    d = sh.get('pose', {}); Q, Qn, out = {}, {}, {}
    for n in order:
        p = parent[n]; q = eul2q(d[n]) if n in d else Rot.identity()
        Q[n] = (Q[p] * q) if p else q
        Qn[n] = Q[n] * Rb[n]
        qn = (Qn[p].inv() * Qn[n]) if p else Qn[n]
        if qn.magnitude() > 1e-6: out[n] = q2eul(qn)
    for k in d:                                   # non-skeleton keys (eyes handled by gaze, unknown bones) pass through
        if k not in names: out[k] = d[k]
    sh['pose'] = out
json.dump(shots, open(OUTJ, 'w'), indent=1)
print('POSEFIX', len(shots), 'shots;', 'limb rest offsets (deg):', {n: round(float(np.degrees(Rb[n].magnitude())), 1) for n in ('LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'LeftUpLeg', 'LeftLeg', 'LeftFoot')})
