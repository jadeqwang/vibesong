# xmgf (Fable): arm solver for the body_guitar pose, built on the copied xmg_solve pieces (FK, hand analysis, ranges, sdfs) with new targets
# read off the drawing: strum elbow out + forearm ACROSS the top of the lower bout, hand over the strings near the bridge-side pickups;
# fretting hand = compact Am shape (index B1, middle D2, ring G2), fingers perpendicular to the neck, thumb peeking over the bass edge.
# usage: xmgf_solve.py PLACE.json OUT_POSE.json [k=v ...]   (XMG_BUILD env = build glb)
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_argv = list(sys.argv); KW = dict(a.split('=', 1) for a in _argv[3:] if '=' in a)
def kw(k, d): return type(d)(KW.get(k, d)) if not isinstance(d, (list, tuple)) else [float(v) for v in KW[k].split(',')] if k in KW else list(d)
os.environ.setdefault('XMG_CLAV', str(kw('clav', 4.0)))
sys.argv = [_argv[0], _argv[1]]
import xmg_solve as S
from scipy.spatial.transform import Rotation as Rot
r, G, FEAT, HL, HR, R = S.r, S.G, S.FEAT, S.HL, S.HR, S.R
FINGERS = S.FINGERS
TWIST_L = kw('twist_l', 65.0); TWIST_R = kw('twist_r', 45.0); os.environ['XMG_WTWIST'] = str(kw('wtwist', 30.0))
# ---------------- fretting hand ----------------
SHAPES = dict(A=dict(Index=(2, 2), Middle=(3, 2), Ring=(4, 2)), Am=dict(Index=(4, 1), Middle=(2, 2), Ring=(3, 2)), C=dict(Index=(4, 1), Middle=(2, 2), Ring=(1, 3)), D=dict(Index=(3, 2), Middle=(5, 2), Ring=(4, 3)))
SHAPE = SHAPES[KW.get('chord', 'Am')]
FO = kw('fret_off', 1)
TL = {f: G.fret_spot(i, n + FO) for f, (i, n) in SHAPE.items()}
PINKY_HOVER = G.fret_spot(4, 3 + FO) + np.array([0, 0, kw('pinky_h', 0.014)])
TH_ANG = kw('thumb_ang', 88.0); TH_U = kw('thumb_u', 0.48)
def thumb_target():
    u = TH_U; w = 0.021 + (0.561 - u) * 0.011; fmin = 0.0161 - (0.561 - u) * 0.0125; ang = np.radians(TH_ANG); fc = 0.036; d = fc - fmin
    return np.array([u, w * np.sin(ang) * 0.98, fc - d * np.cos(ang) * 0.98])
TT = thumb_target(); PRESS = 0.0012
ELB_L = np.array(kw('elb_l', (0.215, 1.035, -0.02))); ELB_R = np.array(kw('elb_r', (-0.255, 1.058, -0.04))); ELB_WL = kw('elb_wl', 0.3); ELB_WR = kw('elb_wr', 0.3)
HDL = np.array(kw('hd_l', (0.0, 0.80, 0.60))); HDL /= np.linalg.norm(HDL); HDL_W = kw('hd_wl', 0.0); ROW_W = kw('row_w', 30.0); PERP_W = kw('perp_w', 30.0); KN_B = kw('kn_b', -0.035); KN_F = kw('kn_f', 0.048); KN_W = kw('kn_w', 0.3); WR_B = kw('wr_b', -0.09); WR_F = kw('wr_f', -0.01); WR_W = kw('wr_w', 0.4)
def res_left(x):
    os.environ['XMG_TWIST'] = str(TWIST_L)
    q = S.arm_rots(x, 'Left', HL); Q, X = S.chain_fk(q, 'Left'); out = []
    fdir = R[:, 2]
    for f, tgt in TL.items():
        pad = S.wp(Q, X, HL[f]['bones'][2], HL[f]['pad']); out += list((S.to_loc(pad) - (tgt - [0, 0, PRESS])) * 1000)
        tipd = S.wp(Q, X, HL[f]['bones'][2], HL[f]['tip']) - X[HL[f]['bones'][2]]; tipd /= np.linalg.norm(tipd)
        out.append(max(0, 0.60 + tipd @ fdir) * 40)                                   # fingertips come down onto the board (arched)
    pp = S.wp(Q, X, HL['Pinky']['bones'][2], HL['Pinky']['pad']); out += list((S.to_loc(pp) - PINKY_HOVER) * 1000 * 0.25)
    tp = S.wp(Q, X, HL['Thumb']['bones'][2], HL['Thumb']['pad']); out += list((S.to_loc(tp) - TT) * 1000 * 0.7)
    vi, bn = S.SL; P = r.M['MaxBody']['P'][vi]; W = S.wps(Q, X, bn, P); s = S.neck_sdf(S.to_loc(W))
    pads = np.zeros(len(vi), bool)
    for f in ('Index', 'Middle', 'Ring', 'Thumb'): pads |= (bn == HL[f]['bones'][2]) & (np.linalg.norm(P - HL[f]['pad'], axis=1) < 0.009)
    out += list(np.minimum(s[~pads] - 0.002, 0) * 1000 * 1.5 * S.CW[0])
    out += list(np.minimum(S.body_sdf(S.to_loc(W)) - 0.002, 0) * 1000 * S.CW[0])
    out += [v * 0.6 for v in S.ranges(x, 'Left', HL)]
    el = X['LeftForeArm']; out += list((el - ELB_L) * 1000 * ELB_WL)
    out += list((Q['LeftHand'].apply(HL['dir']) @ R - HDL) * HDL_W)
    row = (X['LeftHandIndex1'] - X['LeftHandPinky1']) @ R; row /= np.linalg.norm(row); out += [row[1] * ROW_W, row[2] * ROW_W]      # knuckle row parallel to the neck
    for f in ('Index', 'Middle', 'Ring'):
        b = HL[f]['bones']; pd = (X[b[1]] - X[b[0]]) @ R; pd /= np.linalg.norm(pd); out.append(pd[0] * PERP_W)                 # fingers cross the board square-on
    wl = S.to_loc(X['LeftHand']); out += [(wl[1] - WR_B) * 1000 * WR_W, (wl[2] - WR_F) * 1000 * WR_W]                                # palm heel below the neck, as drawn
    mk = S.to_loc(X['LeftHandMiddle1']); out += [(mk[1] - KN_B) * 1000 * KN_W, (mk[2] - KN_F) * 1000 * KN_W]                        # knuckles in front of / below the treble edge                    # knuckle row parallel to the neck, fingers up across the board
    out += list(x[0:9] * 0.5)
    return np.array(out, float)
# ---------------- strum hand ----------------
PICK_U = kw('pick_u', -0.005); PICK_S = kw('pick_s', 4.0)       # string index (float) under the pick
PICK = np.array([PICK_U, np.interp(PICK_S, range(6), [G.string_point(i, PICK_U)[1] for i in range(6)]), FEAT['string_f'] + kw('pick_f', 0.012)])
HDR = np.array(kw('hd_r', (0.60, -0.78, -0.15))); HDR /= np.linalg.norm(HDR); HDR_W = kw('hd_wr', 40.0)
TIP_TOP = kw('tip_top', 0.041); PINCH_W = kw('pinch_w', 2.0); FA_GAP = kw('fa_gap', 0.006); FA_W = kw('fa_w', 0.8)
CURL = ((38, 62, 42), (50, 68, 45), (56, 72, 46), (60, 72, 44))
def res_right(x):
    os.environ['XMG_TWIST'] = str(TWIST_R)
    q = S.arm_rots(x, 'Right', HR); Q, X = S.chain_fk(q, 'Right'); out = []
    tp = S.wp(Q, X, HR['Thumb']['bones'][2], HR['Thumb']['pad']); sp = S.wp(Q, X, HR['Index']['bones'][2], S.SIDE_R)
    out += list((tp - sp) * 1000 * 0.25 * PINCH_W); gap = np.linalg.norm(tp - sp); out.append((gap - 0.006) * 1000 * PINCH_W)
    out += list((S.to_loc(0.5 * (tp + sp)) - PICK) * 1000 * 0.8)
    vi, bn = S.SR; P = r.M['MaxBody']['P'][vi]; W = S.wps(Q, X, bn, P); L = S.to_loc(W)
    tipm = np.isin(bn, [HR['Index']['bones'][2], HR['Thumb']['bones'][2]])
    out += list(np.minimum(S.body_sdf(L[~tipm], top=np.where(L[~tipm, 0] < 0.17, 0.052, 0.0355)) + 0.0015, 0) * 1000 * S.CW[0])
    out += list(np.minimum(S.body_sdf(L[tipm], top=TIP_TOP) + 0.0005, 0) * 1000 * S.CW[0])      # thumb/index tips stay above the pickup covers
    k = 9
    for f, tgt in zip(FINGERS, CURL): out += list((np.degrees(x[k + 1:k + 4]) - tgt) * 0.4); k += 4
    for f in ('Middle', 'Ring', 'Pinky'):
        ft = S.to_loc(S.wp(Q, X, HR[f]['bones'][2], HR[f]['tip']))[2] - FEAT['string_f']; out.append((max(0, 0.005 - ft) + max(0, ft - 0.022)) * 1000 * 0.5)
    out += [v * 0.6 for v in S.ranges(x, 'Right', HR)]
    el = X['RightForeArm']; out += list((el - ELB_R) * 1000 * ELB_WR)
    fa = bn == 'RightForeArm'; out.append((S.body_sdf(L[fa], top=0.0355).min() - FA_GAP) * 1000 * FA_W)        # forearm rests on the body's top edge
    out += list((Q['RightHand'].apply(HR['dir']) @ R - HDR) * HDR_W)                   # hand points to the treble side and toward the neck, as drawn
    out.append(max(0, Q['RightHand'].apply(HR['palm_n']) @ R[:, 2] + 0.55) * 30)         # palm faces the guitar top
    out += list(x[0:9] * 0.5)
    return np.array(out, float)
if __name__ == '__main__':
    OUT = _argv[2]
    exL = lambda Q, X: list((X['LeftForeArm'] - ELB_L) * 1000 * ELB_WL)
    x0, _ = S.solve(lambda x: S.res_frame(x, 'Left', HL, np.array([0.50, -0.040, 0.020]), HDL, exL), S.init('Left'))
    exR = lambda Q, X: list((X['RightForeArm'] - ELB_R) * 1000 * ELB_WR)
    xr0, _ = S.solve(lambda x: S.res_frame(x, 'Right', HR, np.array([PICK_U + 0.0, PICK[1] + 0.05, 0.09]), HDR, exR), S.init('Right'))
    for cw in (0.0, 0.1, 0.4, 1.0):
        S.CW[0] = cw; x0, sl = S.solve(res_left, x0); xr0, sr = S.solve(res_right, xr0)
    xl, xr = x0, xr0; print('LEFT cost', round(sl.cost, 2), 'RIGHT cost', round(sr.cost, 2))
    np.savez(OUT.replace('.json', '_x.npz'), xl=xl, xr=xr)
    base = json.load(open(f'{S.D}/audit/body_x63.json'))[0]['pose']; pose = S.to_pose(xl, xr, base)
    pose['Neck'] = [kw('neck_p', 9.0), kw('neck_y', 12.0), 0.0]; pose['Head'] = [kw('head_p', 12.0), kw('head_y', 16.0), 0.0]
    json.dump(dict(pose=pose, place=S.PLACE, solver=dict(KW, chord=KW.get('chord', 'Am'))), open(OUT, 'w'), indent=1); print('POSE', OUT)
    # report
    Q, X = r.fk(pose); rep = {}
    def wpt(b, p): return X[b] + Q[b].apply(p - r.pos[b])
    for f, t in TL.items(): rep[f + '_pad_mm'] = np.round((S.to_loc(wpt(HL[f]['bones'][2], HL[f]['pad'])) - (t - [0, 0, PRESS])) * 1000, 1).tolist()
    rep['thumbL_mm'] = np.round((S.to_loc(wpt(HL['Thumb']['bones'][2], HL['Thumb']['pad'])) - TT) * 1000, 1).tolist()
    tp = wpt(HR['Thumb']['bones'][2], HR['Thumb']['pad']); sp = wpt(HR['Index']['bones'][2], S.SIDE_R)
    rep['pinch_gap_mm'] = round(float(np.linalg.norm(tp - sp) * 1000), 1); rep['pick_err_mm'] = np.round((S.to_loc(0.5 * (tp + sp)) - PICK) * 1000, 1).tolist()
    for side, H in (('Left', HL), ('Right', HR)):
        qh = Q[f'{side}ForeArm'].inv() * Q[f'{side}Hand']; v = qh.as_rotvec()
        dF = r.pos[f'{side}Hand'] - r.pos[f'{side}ForeArm']; dF /= np.linalg.norm(dF); n = H['palm_n'] - (H['palm_n'] @ dF) * dF; n /= np.linalg.norm(n); fa = np.cross(dF, n)
        rep[f'wrist{side}_flex_dev_twist'] = [round(float(np.degrees(v @ a)), 1) for a in (fa, n, dF)]
        qf = Q[f'{side}Arm'].inv() * Q[f'{side}ForeArm']; dU = r.pos[f'{side}ForeArm'] - r.pos[f'{side}Arm']; dU /= np.linalg.norm(dU)
        hinge = np.cross(dU, dF); hinge /= np.linalg.norm(hinge); vf = qf.as_rotvec()
        rep[f'elbow{side}_flex_twist_ab'] = [round(float(np.degrees(vf @ a)), 1) for a in (hinge, dF, np.cross(dF, hinge))]
        rep[f'elbow{side}'] = np.round(X[f'{side}ForeArm'], 3).tolist(); rep[f'wrist{side}'] = np.round(X[f'{side}Hand'], 3).tolist()
        rep[f'hand_dir_local_{side}'] = np.round(Q[f'{side}Hand'].apply(H['dir']) @ R, 2).tolist()
    print(json.dumps(rep))
