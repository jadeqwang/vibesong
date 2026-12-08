# Diagnostics for a solved pose file {pose, place}: target errors (mm), wrist/elbow angles, clearance on the real LBS mesh vs guitar meshes.
# usage: xmg_diag.py POSE.json [OUT.jpg]
import sys, json, numpy as np, cv2
sys.path.insert(0, __file__.rsplit("/", 1)[0])
sys.argv_saved = list(sys.argv); PJ = sys.argv[1]; d = json.load(open(PJ))
json.dump(d['place'], open('/tmp/claude-1000/s/981852437220/scratchpad/_place.json', 'w'))
sys.argv = [sys.argv[0], '/tmp/claude-1000/s/981852437220/scratchpad/_place.json']
import xmg_solve as S
from xmg_rig import eul2q
import xmg_preview as PV, xmg_cpuview as CV, trimesh
from scipy.spatial.transform import Rotation as Rot
r = S.r; pose = d['pose']; Q, X = r.fk(pose)
def wpt(b, p): return X[b] + Q[b].apply(p - r.pos[b])
rep = {}
for f, t in S.TL.items():
    rep[f + '_pad_err_mm'] = np.round((S.to_loc(wpt(S.HL[f]['bones'][2], S.HL[f]['pad'])) - (t - [0, 0, S.PRESS])) * 1000, 1).tolist()
rep['thumbL_err_mm'] = np.round((S.to_loc(wpt(S.HL['Thumb']['bones'][2], S.HL['Thumb']['pad'])) - S.TT) * 1000, 1).tolist()
tp = wpt(S.HR['Thumb']['bones'][2], S.HR['Thumb']['pad']); sp = wpt(S.HR['Index']['bones'][2], S.SIDE_R)
rep['pinch_gap_mm'] = round(float(np.linalg.norm(tp - sp) * 1000), 1); rep['pick_err_mm'] = np.round((S.to_loc(0.5 * (tp + sp)) - S.PICK) * 1000, 1).tolist()
# wrist angles relative to forearm (deg): flex, deviation, twist
for side, H in (('Left', S.HL), ('Right', S.HR)):
    qh = Q[f'{side}ForeArm'].inv() * Q[f'{side}Hand']; v = qh.as_rotvec()
    dF = r.pos[f'{side}Hand'] - r.pos[f'{side}ForeArm']; dF /= np.linalg.norm(dF); n = H['palm_n'] - (H['palm_n'] @ dF) * dF; n /= np.linalg.norm(n); fa = np.cross(dF, n)
    rep[f'wrist{side}_flex_dev_twist'] = [round(float(np.degrees(v @ a)), 1) for a in (fa, n, dF)]
    qf = Q[f'{side}Arm'].inv() * Q[f'{side}ForeArm']; dU = r.pos[f'{side}ForeArm'] - r.pos[f'{side}Arm']; dU /= np.linalg.norm(dU)
    hinge = np.cross(dU, dF); hinge /= np.linalg.norm(hinge); vf = qf.as_rotvec()
    rep[f'elbow{side}_flex_twist_ab'] = [round(float(np.degrees(vf @ a)), 1) for a in (hinge, dF, np.cross(dF, hinge))]
    rep[f'elbow{side}_pos'] = np.round(X[f'{side}ForeArm'], 3).tolist()
# real-mesh clearance: MaxBody hand/forearm verts vs guitar (closest point + normal sign)
Ms = r.mats(pose); VB = r.skin('MaxBody', pose, Ms)
gparts = {p['name']: p for p in S.G.parts()}
def gmesh(names):
    V = np.concatenate([gparts[n]['V'] for n in names]); F = np.concatenate([gparts[n]['F'] + sum(len(gparts[m]['V']) for m in names[:i]) for i, n in enumerate(names)])
    return trimesh.Trimesh(S.to_world(V), F, process=False)
neck = gmesh(['GuitarNeck', 'GuitarBoard']); body = gmesh(['GuitarBody', 'GuitarGuard'])
m = r.M['MaxBody']; dom = np.array(r.names)[m['J'][np.arange(len(m['J'])), np.argmax(m['W'], 1)]]
for side in ('Left', 'Right'):
    sel = np.flatnonzero(np.char.startswith(dom.astype(str), side + 'Hand') | (dom == side + 'ForeArm'))
    for nm, gm in (('neck', neck), ('body', body)):
        cp, dist, tri = trimesh.proximity.closest_point(gm, VB[sel]); sgn = np.sign(((VB[sel] - cp) * gm.face_normals[tri]).sum(1))
        sd = dist * sgn; inside = sd < -0.0005
        bad = dom[sel][inside]; u, c = np.unique(bad, return_counts=True)
        rep[f'{side}_{nm}_pen'] = dict(n=int(inside.sum()), max_mm=round(float(-sd.min() * 1000), 1) if inside.any() else 0.0, bones=dict(zip(u.tolist(), c.tolist())))
        near = np.abs(sd) < 0.004; un, cn = np.unique(dom[sel][near], return_counts=True); rep[f'{side}_{nm}_contact4mm'] = dict(zip(un.tolist(), cn.tolist()))
print(json.dumps(rep, indent=0))
if len(sys.argv_saved) > 2:
    T = S.T; P = PV.scene(r, pose, T, metal=True)
    ims = []
    for c0, sc, cams in ((np.array([0.05, 1.0, 0.05]), 520, (0, 35, 90)),):
        ims.append(np.hstack([CV.view(P, PV.cam(y), sc, 520, 600, c0=c0) for y in cams]))
    hl = 0.5 * (X['LeftHand'] + X['LeftHandMiddle2']); hr = 0.5 * (X['RightHand'] + X['RightHandMiddle2'])
    Pz = [p for p in P]
    z1 = np.hstack([CV.view(Pz, PV.cam(y, p), 2400, 520, 420, c0=hl) for y, p in ((0, 0), (40, -25), (100, 0))])
    z2 = np.hstack([CV.view(Pz, PV.cam(y, p), 2000, 520, 420, c0=hr) for y, p in ((0, 0), (-30, -30), (-80, 0))])
    cv2.imwrite(sys.argv_saved[2], np.vstack([ims[0], z1, z2])); print('SHEET', sys.argv_saved[2])
