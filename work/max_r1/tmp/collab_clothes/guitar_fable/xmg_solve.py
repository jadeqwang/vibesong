# body_guitar pose solver: guitar placed in model space (place JSON), then both arms + fingers solved by least squares on
# bone FK (viewer semantics), with contact targets, wrist/elbow ranges and an analytic neck/body clearance model.
# Fretting hand: open C major (index B1, middle D2, ring A3, pinky hovering), thumb pad on the back of the neck.
# Strum hand: pick pinch (thumb pad on the index side) over the middle strings between the neck and middle pickups; forearm on the bass edge.
# usage: xmg_solve.py PLACE.json OUT_POSE.json [head=..]
import sys, json, numpy as np, cv2
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from xmg_rig import Rig, eul2q, q2eul; import xmg_guitar as G, xmg_place as PL, xmg_hand as XH, trimesh
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
import os; r = Rig(os.environ.get('XMG_BUILD', f'{D}/build/xmc70.glb'))
PLACE = json.load(open(sys.argv[1])); T = PL.T_of(PLACE); R, C = PL.R_of(PLACE), T[:3, 3]; GS = PLACE.get('scale', 1.0)
def to_loc(X): return (X - C) @ R / GS      # xmgf: unscaled guitar-local metres
def to_world(p): return GS * (p @ R.T) + C
FEAT = G.FEAT
# ---- guitar clearance models (local frame) ----
def neck_sdf(p):
    u, b, f = p[:, 0], p[:, 1], p[:, 2]
    w = 0.021 + (0.561 - u) * 0.011; fmin = 0.0161 - (0.561 - u) * 0.0125; fc = 0.036; d = fc - fmin
    box = np.maximum.reduce([np.abs(b) - w, f - 0.0436, fc - f])
    rr = np.sqrt((b / w) ** 2 + ((f - fc) / d) ** 2); ell = (rr - 1) * np.minimum(w, d)
    s = np.where(f >= fc, box, np.minimum(ell, np.maximum(np.abs(b) - w, f - 0.0436)) if False else ell)
    s = np.where(f >= fc, box, ell)
    s = np.where((u > 0.17) & (u < 0.60), s, 1.0)
    return s
_parts = {p['name']: p for p in G.parts()}
_bm = trimesh.Trimesh(_parts['GuitarBody']['V'], _parts['GuitarBody']['F'], process=False)
_sec = _bm.section(plane_origin=[0, 0, 0.018], plane_normal=[0, 0, 1]); _poly = max(_sec.discrete, key=len)[:, :2].astype(np.float32)
def body_sdf(p, top=0.0355):
    d2 = np.array([-cv2.pointPolygonTest(_poly, (float(a), float(b)), True) for a, b in p[:, :2]])
    slab = np.maximum(-p[:, 2], p[:, 2] - top)
    return np.where(d2 < 0, np.maximum(d2, slab), np.where(slab < 0, d2, np.hypot(np.maximum(d2, 0), np.maximum(slab, 0))))
# ---- hands ----
HL, HR = XH.analyse(r, 'Left'), XH.analyse(r, 'Right')
FINGERS = ('Index', 'Middle', 'Ring', 'Pinky')
def side_point(r, side):
    """radial side of the index distal (where a pick sits against the thumb)"""
    P = r.M['MaxBody']['P']; vi = r.bone_verts('MaxBody', f'{side}HandIndex3', 0.6); X = P[vi]
    k = r.pos[f'{side}HandIndex1'] - r.pos[f'{side}HandPinky1']; k /= np.linalg.norm(k)
    b2, b3 = r.pos[f'{side}HandIndex2'], r.pos[f'{side}HandIndex3']; dd = (b3 - b2) / np.linalg.norm(b3 - b2)
    t = (X - b3) @ dd; sel = (t > 0) & (t < 0.6 * t.max()); Y = X[sel]; return Y[np.argsort(-(Y @ k))[:5]].mean(0)
SIDE_R = side_point(r, 'Right')
# sample skin points rigidly bound to their dominant bone (hands + forearms) for clearance
def samples(side, n=500, seed=0):
    m = r.M['MaxBody']; bones = [f'{side}ForeArm', f'{side}Hand'] + [f'{side}Hand{f}{k}' for f in XH.FING for k in (1, 2, 3)]
    bi = [r.bi[b] for b in bones]; dom = m['J'][np.arange(len(m['J'])), np.argmax(m['W'], 1)]
    vi = np.flatnonzero(np.isin(dom, bi)); rng = np.random.default_rng(seed); vi = rng.choice(vi, min(n, len(vi)), replace=False)
    return vi, np.array([r.names[d] for d in dom[vi]])
SL, SR = samples('Left', 900), samples('Right', 1500)
# ---- FK on one arm (spine/shoulder unposed -> parent rotation identity) ----
def arm_rots(x, side, H):
    q = {}
    q[f'{side}Arm'] = Rot.from_rotvec(x[0:3]); q[f'{side}ForeArm'] = Rot.from_rotvec(x[3:6]); q[f'{side}Hand'] = Rot.from_rotvec(x[6:9])
    k = 9
    for f in FINGERS:
        b = H[f]['bones']; ax = H[f]['axes']
        q[b[0]] = Rot.from_rotvec(ax[0] * x[k + 1]) * Rot.from_rotvec(H['palm_n'] * x[k]); q[b[1]] = Rot.from_rotvec(ax[1] * x[k + 2]); q[b[2]] = Rot.from_rotvec(ax[2] * x[k + 3]); k += 4
    b = H['Thumb']['bones']; ax = H['Thumb']['axes']
    q[b[0]] = Rot.from_rotvec(x[k:k + 3]); q[b[1]] = Rot.from_rotvec(ax[1] * x[k + 3]); q[b[2]] = Rot.from_rotvec(ax[2] * x[k + 4])
    return q
NX = 9 + 16 + 5
_cd = float(os.environ.get('XMG_CLAV', 0))      # round 3: clavicle depression (deg) = shoulders down, no shrug
CLAV = {'Left': Rot.from_rotvec([0, 0, -np.radians(_cd)]), 'Right': Rot.from_rotvec([0, 0, np.radians(_cd)])}
ELB = {'Left': np.array([float(v) for v in os.environ.get('XMG_ELB_L', '0.205,1.005,0.05').split(',')]),
       'Right': np.array([float(v) for v in os.environ.get('XMG_ELB_R', '-0.195,1.035,0.0').split(',')])}
ELB_W = float(os.environ.get('XMG_ELB_W', 0))     # round 3: soft elbow targets (upper arms hang close to the ribs)
TH_ANG = float(os.environ.get('XMG_THUMB_ANG', 62))
def chain_fk(q, side):
    Q, X = {}, {}
    sh = f'{side}Shoulder'; Q[sh] = CLAV[side]; X[sh] = r.pos[sh]
    order = [f'{side}Arm', f'{side}ForeArm', f'{side}Hand'] + [f'{side}Hand{f}{k}' for f in XH.FING for k in (1, 2, 3)]
    for n in order:
        p = r.parent[n]; Q[n] = Q[p] * q.get(n, Rot.identity()); X[n] = X[p] + Q[p].apply(r.pos[n] - r.pos[p])
    return Q, X
def wp(Q, X, bone, p): return X[bone] + Q[bone].apply(p - r.pos[bone])
def wps(Q, X, bn, P):
    ub, inv = np.unique(bn, return_inverse=True)
    Rm = np.stack([Q[b].as_matrix() for b in ub])[inv]; Xb = np.stack([X[b] for b in ub])[inv]; Pb = np.stack([r.pos[b] for b in ub])[inv]
    return Xb + np.einsum('nij,nj->ni', Rm, P - Pb)
def ranges(x, side, H):
    """anatomical limits -> residuals (deg beyond the range)"""
    res = []
    dU = r.pos[f'{side}ForeArm'] - r.pos[f'{side}Arm']; dU /= np.linalg.norm(dU)
    dF = r.pos[f'{side}Hand'] - r.pos[f'{side}ForeArm']; dF /= np.linalg.norm(dF)
    hinge = np.cross(dU, dF); hinge /= np.linalg.norm(hinge); oth = np.cross(dF, hinge)
    v = x[3:6]; flex, twist, ab = np.degrees(v @ hinge), np.degrees(v @ dF), np.degrees(v @ oth)
    rest_bend = np.degrees(np.arccos(np.clip(dU @ dF, -1, 1)))
    res += [max(0, -(flex + rest_bend) - 0) * 1.0, max(0, flex + rest_bend - 135), ab * 1.0, max(0, abs(twist) - float(os.environ.get('XMG_TWIST', 70)))]   # xmg4: 45 (a 70 deg forearm twist rolled the sleeve cuff into a 'bracelet')
    n = H['palm_n'] - (H['palm_n'] @ dF) * dF; n /= np.linalg.norm(n); fa = np.cross(dF, n)
    h = x[6:9]; wf, wd, wt = np.degrees(h @ fa), np.degrees(h @ n), np.degrees(h @ dF)
    res += [max(0, abs(wf) - 40) * 2, max(0, abs(wd) - 18) * 2, max(0, abs(wt) - float(os.environ.get('XMG_WTWIST', 25))) * 2, wt * 0.1]   # wrist: flex/ext 40, deviation 18, twist share <= 25 (rest in the forearm)
    k = 9
    for f in FINGERS:
        sp, f1, f2, f3 = np.degrees(x[k:k + 4]); k += 4
        res += [max(0, abs(sp) - 15), max(0, -f1 - 10), max(0, f1 - 90), max(0, -f2), max(0, f2 - 105), max(0, -f3), max(0, f3 - 80), 0.3 * (f3 - 0.67 * f2)]
    th = np.degrees(x[k:k + 5]); res += [max(0, np.linalg.norm(th[:3]) - 60), max(0, -th[3] - 10), max(0, th[3] - 60), max(0, -th[4] - 10), max(0, th[4] - 80)]
    return res
TL = dict(Index=G.fret_spot(4, 1), Middle=G.fret_spot(2, 2), Ring=G.fret_spot(1, 3))
PINKY_HOVER = G.fret_spot(5, 3) + np.array([0, 0, 0.016])
def thumb_target():
    u = FEAT['fret_u'][2] + 0.3 * (FEAT['fret_u'][1] - FEAT['fret_u'][2]); w = 0.021 + (0.561 - u) * 0.011; fmin = 0.0161 - (0.561 - u) * 0.0125
    ang = np.radians(TH_ANG); fc = 0.036; d = fc - fmin                                   # on the back, toward the bass edge
    return np.array([u, w * np.sin(ang) * 0.98, fc - d * np.cos(ang) * 0.98])
TT = thumb_target()
PRESS = 0.0012
CW = [1.0]          # collision weight (continuation: 0 -> 1)
def res_left(x):
    q = arm_rots(x, 'Left', HL); Q, X = chain_fk(q, 'Left'); out = []
    fdir = R[:, 2]
    for f, tgt in TL.items():
        pad = wp(Q, X, HL[f]['bones'][2], HL[f]['pad']); out += list((to_loc(pad) - (tgt - [0, 0, PRESS])) * 1000 * 1.0)
        tipd = wp(Q, X, HL[f]['bones'][2], HL[f]['tip']) - X[HL[f]['bones'][2]]; tipd /= np.linalg.norm(tipd)
        out.append(max(0, 0.55 + tipd @ fdir) * 40)                                  # fingertips come down onto the board (arched)
    pp = wp(Q, X, HL['Pinky']['bones'][2], HL['Pinky']['pad']); out += list((to_loc(pp) - PINKY_HOVER) * 1000 * 0.25)
    tp = wp(Q, X, HL['Thumb']['bones'][2], HL['Thumb']['pad']); out += list((to_loc(tp) - (TT - 0.001 * np.array([0, np.sin(np.radians(TH_ANG)), -np.cos(np.radians(TH_ANG))]))) * 1000 * 0.7)
    vi, bn = SL; P = r.M['MaxBody']['P'][vi]
    W = wps(Q, X, bn, P); s = neck_sdf(to_loc(W))
    pads = np.zeros(len(vi), bool)
    for f in ('Index', 'Middle', 'Ring', 'Thumb'):
        pads |= (bn == HL[f]['bones'][2]) & (np.linalg.norm(P - (HL[f]['pad'] if True else 0), axis=1) < 0.009)
    out += list(np.minimum(s[~pads] - 0.002, 0) * 1000 * 1.5 * CW[0])                     # nothing else inside the neck (2 mm clearance)
    sb = body_sdf(to_loc(W)); out += list(np.minimum(sb - 0.002, 0) * 1000 * CW[0])
    out += [v * 0.6 for v in ranges(x, 'Left', HL)]
    el = X['LeftForeArm']; out += [max(0, float(os.environ.get('XMG_ELB_MINX', 0.215)) - el[0]) * 1000 * 0.5]                 # elbow clear of the torso side
    if ELB_W: out += list((el - ELB['Left']) * 1000 * ELB_W)
    out += list(x[0:9] * 0.5)
    return np.array(out, float)
PICK_U = float(os.environ.get("XMG_PICK_U", -0.012))   # xmg4: -0.08 = toward the bridge pickup, as drawn
PICK = np.array([PICK_U, G.string_point(2, PICK_U)[1], FEAT["string_f"] + float(os.environ.get("XMG_PICK_F", 0.011))])
EDGE = np.array([PICK_U - 0.10, 0.150, 0.030])
def res_right(x):
    q = arm_rots(x, 'Right', HR); Q, X = chain_fk(q, 'Right'); out = []
    tp = wp(Q, X, HR['Thumb']['bones'][2], HR['Thumb']['pad']); sp = wp(Q, X, HR['Index']['bones'][2], SIDE_R)
    out += list((tp - sp) * 1000 * 0.25 - 0)                                      # pinch: thumb pad on the index side (soft; a pick sits between)
    gap = np.linalg.norm(tp - sp); out.append((gap - 0.006) * 1000)
    out += list((to_loc(0.5 * (tp + sp)) - PICK) * 1000 * 0.8)
    a, b = X['RightForeArm'], X['RightHand']; e = to_world(EDGE); t = np.clip((e - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    if not os.environ.get('XMG_FA_REST'): out.append((np.linalg.norm(a + t * (b - a) - e) - float(os.environ.get('XMG_FA_R', 0.040))) * 1000 * 0.6)          # forearm rests on the bass edge (xmg4: 0.048 clears the real forearm skin)
    if not os.environ.get('XMG_FA_REST'): out.append((t - 0.62) * 30)
    vi, bn = SR; P = r.M['MaxBody']['P'][vi]
    W = wps(Q, X, bn, P); L = to_loc(W)
    tipm = np.isin(bn, [HR['Index']['bones'][2], HR['Thumb']['bones'][2]])
    out += list(np.minimum(body_sdf(L[~tipm], top=np.where(L[~tipm, 0] < 0.17, 0.052, 0.0355)) + 0.0015, 0) * 1000 * CW[0])   # <= 1.5 mm soft overlap; hands stay above guard/pickups/strings
    out += list(np.minimum(body_sdf(L[tipm], top=0.0355) + 0.0015, 0) * 1000 * CW[0])
    k = 9
    CURL = ((40, 70, 50), (60, 80, 50), (65, 85, 50), (70, 85, 45)) if os.environ.get('XMG_CURL') else ((None), (45, 60, 40), (55, 70, 45), (60, 75, 45))
    for f, tgt in zip(FINGERS, CURL):
        if tgt is not None: out += list((np.degrees(x[k + 1:k + 4]) - tgt) * (0.4 if os.environ.get('XMG_CURL') else 0.15))
        k += 4
    if os.environ.get('XMG_CURL'):          # relaxed curled fingers float 6-22 mm over the strings (not flat on the guard)
        for f in ('Middle', 'Ring', 'Pinky'):
            ft = to_loc(wp(Q, X, HR[f]['bones'][2], HR[f]['tip']))[2] - FEAT['string_f']; out.append((max(0, 0.006 - ft) + max(0, ft - 0.022)) * 1000 * 0.5)
    out += [v * 0.6 for v in ranges(x, 'Right', HR)]
    el = X['RightForeArm']; out += [max(0, el[0] + float(os.environ.get('XMG_ELB_MINX', 0.215))) * 1000 * 0.5]
    if ELB_W: out += list((el - ELB['Right']) * 1000 * ELB_W)
    if os.environ.get('XMG_FA_REST'):        # round 3: the forearm RESTS on the body's top edge (closest forearm skin touches, ~1 mm)
        fa = bn == 'RightForeArm'; out.append((body_sdf(L[fa], top=0.0355).min() - float(os.environ.get('XMG_FA_GAP', 0.001))) * 1000 * 0.8)   # analytic outline is ~6 mm inside the real rounded edge
    out += list(x[0:9] * 0.5)
    return np.array(out, float)
def res_frame(x, side, H, pc, hd, extra):
    q = arm_rots(x, side, H); Q, X = chain_fk(q, side); out = []
    out += list((to_loc(wp(Q, X, f'{side}Hand', H['palm_c'])) - pc) * 1000)
    out += list((Q[f'{side}Hand'].apply(H['dir']) @ R - hd) * 60)
    out += extra(Q, X)
    out += [v * 0.6 for v in ranges(x, side, H)]
    return np.array(out, float)
def solve(fun, x0):
    s = least_squares(fun, x0, method="trf", max_nfev=4000, diff_step=1e-4, x_scale=0.3)
    print("  lsq", s.status, s.message, s.nfev, round(s.cost, 2))
    return s.x, s
def init(side):
    x = np.zeros(NX)
    b = json.load(open(f'{D}/audit/rom_x63.json')); g = [s for s in b if s['name'] == 'rom_guitar_y+000'][0]['pose']
    x[0:3] = eul2q(g[f'{side}Arm']).as_rotvec(); x[3:6] = eul2q(g[f'{side}ForeArm']).as_rotvec(); x[6:9] = eul2q(g[f'{side}Hand']).as_rotvec()
    k = 9
    for f in FINGERS: x[k + 1:k + 4] = np.radians([30, 50, 30]); k += 4
    return x
def to_pose(xl, xr, base):
    pose = {k: v for k, v in base.items() if 'Arm' not in k and 'Hand' not in k}
    for x, side, H in ((xl, 'Left', HL), (xr, 'Right', HR)):
        for n, q in arm_rots(x, side, H).items():
            if q.magnitude() > 1e-6: pose[n] = q2eul(q)
        if CLAV[side].magnitude() > 1e-6: pose[f'{side}Shoulder'] = q2eul(CLAV[side])
    return pose
if __name__ == '__main__':
    OUT = sys.argv[2]
    hdL = np.array([0.0, 0.72, 0.69]); hdL /= np.linalg.norm(hdL)
    exL = lambda Q, X: [max(0, 0.215 - X['LeftForeArm'][0]) * 500] + (list((X['LeftForeArm'] - ELB['Left']) * 1000 * ELB_W) if ELB_W else [])
    x0, _ = solve(lambda x: res_frame(x, 'Left', HL, np.array([0.49, -0.045, 0.018]), hdL, exL), init('Left'))
    hdR = np.array([0.15, -0.75, -0.3]); hdR /= np.linalg.norm(hdR)
    exR = lambda Q, X: ([max(0, X['RightForeArm'][0] + 0.215) * 500] if not ELB_W else list((X['RightForeArm'] - ELB['Right']) * 1000 * ELB_W))
    xr0, _ = solve(lambda x: res_frame(x, 'Right', HR, np.array([PICK_U - 0.01, 0.03, 0.10]), hdR, exR), init('Right'))
    for cw in (0.0, 0.1, 0.4, 1.0):
        CW[0] = cw; x0, sl = solve(res_left, x0); xr0, sr = solve(res_right, xr0)
    xl, xr = x0, xr0
    print('LEFT cost', round(sl.cost, 2), 'RIGHT cost', round(sr.cost, 2))
    np.savez(OUT.replace('.json', '_x.npz'), xl=xl, xr=xr)
    base = json.load(open(f'{D}/audit/body_x63.json'))[0]['pose']
    pose = to_pose(xl, xr, base)
    hp = dict(a.split('=') for a in sys.argv[3:] if '=' in a)
    pose['Neck'] = [float(hp.get('neck_p', 8)), float(hp.get('neck_y', 6)), 0.0]; pose['Head'] = [float(hp.get('head_p', 10)), float(hp.get('head_y', 10)), 0.0]
    json.dump(dict(pose=pose, place=PLACE), open(OUT, 'w'), indent=1); print('POSE', OUT)
