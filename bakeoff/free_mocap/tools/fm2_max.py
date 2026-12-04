# free_mocap round 2 (MAX fork, engine/checkpoints/free_mocap_max.md): Max's drop take with the REAL-guitarist power chord layered in.
# LOOK TEST: the body comes from GVHMR video mocap (pc_cb_dip, KRCL Radio CC BY footage); GVHMR is non-commercial until ZJU permission.
#   .venv/bin/python bakeoff/free_mocap/tools/fm2_max.py pc        -> takes/fm2_ms_drop_max.final.json + anim/fm2_ms_drop_max.glb
# Base = the approved motion-swap drop take (motion_swap/takes/ms_drop_max.final.json, 85.8-93.7). Over the hit window (pc_cb_dip's hit
# at 5.0 s take time placed on LZ.hit 89.933) the guitarist's CHANGES are added: trunk pitch (Spine1..3), head nod (Neck + Head, x NOD_K),
# pelvis dip (scaled to Max; legs untouched so retarget's leg IK bends the knees); the base's lean-back is lifted to >= UPRIGHT deg.
# (A direct take_layer of his spine relative to the pelvis was tried first: it leaned Max BACK, his pelvis tilts forward instead.)
import json, os, subprocess, sys
import numpy as np
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VS = os.path.normpath(f'{H}/../..'); PY = f'{VS}/.venv/bin/python'
PT = os.path.expanduser('~/Documents/playthru/motion'); MS = f'{VS}/bakeoff/motion_swap'
HIT, SRC_HIT = 89.933, 5.0
WIN = (89.76, 90.55); BLEND = 0.1; UPRIGHT = 5.0; NOD_K = 0.6


def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stdout[-1500:] + r.stderr[-2500:])
    return r.stdout.strip()


def _pitch(T, P, a, b):
    ix = T['names'].index; v = P[:, ix(b)] - P[:, ix(a)]; l = P[:, ix('L_Hip')] - P[:, ix('R_Hip')]; l[:, 1] = 0
    f = np.cross(l, [0, 1, 0]); f /= np.linalg.norm(f, axis=1, keepdims=True)
    return np.degrees(np.arctan2((v * f).sum(1), v[:, 1]))


def pc(src='pc_cb_dip.take.json', src_hit=SRC_HIT, ref_s=(4.35, 4.55), nod_k=None, tag='fm2_ms_drop_max', label='GVHMR video mocap (pc_cb_dip, KRCL Radio CC BY), not shippable until ZJU permission', base=None):
    """additive, from the real guitarist: trunk pitch change (Spine1..3 share it), head nod (Neck + Head), pelvis dip; plus the base's
    lean-BACK removed after the plug (the ms_drop_max 'lean' toward the jack + Proud idle leave the trunk 8-15 deg behind vertical)"""
    sys.path.insert(0, f'{MS}/tools'); import swap as SW
    base = base or f'{MS}/takes/ms_drop_max.final.json'; s = json.load(open(f'{MS}/out/scale_max.json'))['scale']   # (fm3) base= another drop take
    O = json.load(open(f'{H}/takes/{src}')); O['t0'] = HIT - src_hit; nod_k = NOD_K if nod_k is None else nod_k
    T = json.load(open(base)); P = np.array(T['P']); Q = np.array(T['Q']); t = T['t0'] + np.arange(len(P)) / T['fps']; names = T['names']; par = T['parents']
    Po = np.array(O['P']); to = O['t0'] + np.arange(len(Po)) / O['fps']
    ref = (to - O['t0'] >= ref_s[0]) & (to - O['t0'] <= ref_s[1])     # the guitarist upright before his dip (source time)
    tr_o = _pitch(O, Po, 'Pelvis', 'Neck'); hd_o = _pitch(O, Po, 'Neck', 'Head'); py_o = Po[:, 0, 1]
    d_tr = np.interp(t, to, tr_o) - tr_o[ref].mean(); d_hd = (np.interp(t, to, hd_o) - hd_o[ref].mean()) * nod_k; d_y = (np.interp(t, to, py_o) - py_o[ref].mean()) * s
    x0 = np.clip((t - WIN[0]) / BLEND, 0, 1); x1 = np.clip((WIN[1] - t) / BLEND, 0, 1); w = np.minimum(x0 * x0 * (3 - 2 * x0), x1 * x1 * (3 - 2 * x1))
    base_tr = _pitch(T, P, 'Pelvis', 'Neck')
    fix = np.maximum(0.0, UPRIGHT - base_tr)            # lift the trunk to at least UPRIGHT deg (no lean-back) inside the window
    add_tr = (fix + np.maximum(d_tr, -2.0)) * w; add_hd = np.maximum(d_hd, 0.0) * w; dip = np.minimum(d_y, 0.0) * w
    ix = {n: i for i, n in enumerate(names)}; kids = {j: [k for k in range(len(names)) if SW._anc(par, k, j)] for j in range(len(names))}
    legs = {ix[n] for n in ('L_Knee', 'R_Knee', 'L_Ankle', 'R_Ankle', 'L_Foot', 'R_Foot')}
    for i in np.where(w > 0)[0]:
        l = P[i, ix['L_Hip']] - P[i, ix['R_Hip']]; l[1] = 0; ax = l / max(np.linalg.norm(l), 1e-6)   # + about the left axis = top forward
        for jn, deg in (('Spine1', add_tr[i] / 3), ('Spine2', add_tr[i] / 3), ('Spine3', add_tr[i] / 3), ('Neck', add_hd[i] / 2), ('Head', add_hd[i] / 2)):
            h = np.radians(deg) / 2; q = np.r_[ax * np.sin(h), np.cos(h)]; R = SW._qm(q); j = ix[jn]; piv = P[i, j].copy()
            for k in kids[j]: P[i, k] = piv + R @ (P[i, k] - piv); Q[i, k] = SW._qmul(q, Q[i, k])
        for k in range(len(names)):
            if k not in legs: P[i, k, 1] += dip[i]
    T['P'] = P.round(5).tolist(); T['Q'] = Q.round(6).tolist()
    T['_fm2'] = {'look_test': label, 'src': src, 'hit': HIT, 'win': WIN,
                 'dip_min_cm': round(float(dip.min() * 100), 1), 'trunk_add_max_deg': round(float(add_tr.max()), 1), 'nod_max_deg': round(float(add_hd.max()), 1)}
    out = f'{H}/takes/{tag}.final.json'; json.dump(T, open(out, 'w')); print(T['_fm2'])
    new_tr = _pitch(T, P, 'Pelvis', 'Neck'); new_hd = _pitch(T, P, 'Neck', 'Head'); old_hd = _pitch(T, np.array(json.load(open(base))['P']), 'Neck', 'Head')
    for tt in (89.7, 89.8, 89.85, 89.9, 89.933, 89.97, 90.0, 90.1, 90.2, 90.3, 90.45):
        k = int(np.argmin(abs(t - tt))); print(f'{tt}: trunk {base_tr[k]:+.1f} -> {new_tr[k]:+.1f}  head {old_hd[k]:+.1f} -> {new_hd[k]:+.1f}  dip {dip[k]*100:+.1f} cm')
    print(run([PY, f'{PT}/retarget.py', '--char', f'{VS}/bakeoff/common/characters/max.glb', '--take', out, '--out', f'{H}/anim/{tag}.glb',
               '--clip', tag, '--align', 'none', '--place', 'world', '--world_ground', '0.0', '--ground', '0.0']).splitlines()[-1][:200])


def plug():
    """Room B plug (101.05-101.28): the trunk bend + head of CMU 62_24 ('putting bolt in': bends from ~20 to ~75 deg at the waist,
    3.3-3.8 s; rises 14.5-15.0 s), time-mapped onto the plug, REPLACING the baked 'lean' of ms_v2rB1_max (trunk = CMU change over the
    base's pre-plug trunk); pelvis dip from the CMU take. Hand IK (the runtime reach layer) still does the last cm onto the jack."""
    sys.path.insert(0, f'{MS}/tools'); import swap as SW
    base = f'{MS}/takes/ms_v2rB1_max.final.json'; s = json.load(open(f'{MS}/out/scale_max.json'))['scale']
    O = json.load(open(f'{H}/takes/cmu_62_24.take.json')); Po = np.array(O['P']); to = np.arange(len(Po)) / O['fps']
    # song -> source time map (piecewise linear): approach, bend, hold at the jack, rise
    MAPT = [[100.90, 3.20], [101.24, 3.85], [101.34, 4.30], [101.62, 15.10]]
    MAPT_RISE0 = (101.34, 14.45)
    T = json.load(open(base)); P = np.array(T['P']); Q = np.array(T['Q']); t = T['t0'] + np.arange(len(P)) / T['fps']; names = T['names']; par = T['parents']
    src = np.interp(t, [m[0] for m in MAPT[:3]], [m[1] for m in MAPT[:3]])
    rise = (t > MAPT_RISE0[0]); src[rise] = np.interp(t[rise], [MAPT_RISE0[0], MAPT[3][0]], [MAPT_RISE0[1], MAPT[3][1]])
    tr_o = _pitch(O, Po, 'Pelvis', 'Neck'); hd_o = _pitch(O, Po, 'Neck', 'Head'); py_o = Po[:, 0, 1]
    b0 = (to >= 2.9) & (to <= 3.2)
    d_tr = np.interp(src, to, tr_o) - tr_o[b0].mean(); d_hd = (np.interp(src, to, hd_o) - hd_o[b0].mean()); d_y = (np.interp(src, to, py_o) - py_o[b0].mean()) * s
    W0, W1, BL = 100.9, 101.62, 0.08
    x0 = np.clip((t - W0) / BL, 0, 1); x1 = np.clip((W1 - t) / BL, 0, 1); w = np.minimum(x0 * x0 * (3 - 2 * x0), x1 * x1 * (3 - 2 * x1))
    base_tr = _pitch(T, P, 'Pelvis', 'Neck'); pre = base_tr[np.argmin(abs(t - 100.9))]
    add_tr = (np.maximum(d_tr, 0) * PLUG_K - (base_tr - pre)) * w; add_hd = d_hd * 0.5 * w; dip = np.minimum(d_y, 0.0) * w
    ix = {n: i for i, n in enumerate(names)}; kids = {j: [k for k in range(len(names)) if SW._anc(par, k, j)] for j in range(len(names))}
    legs = {ix[n] for n in ('L_Knee', 'R_Knee', 'L_Ankle', 'R_Ankle', 'L_Foot', 'R_Foot')}
    for i in np.where(w > 0)[0]:
        l = P[i, ix['L_Hip']] - P[i, ix['R_Hip']]; l[1] = 0; ax = l / max(np.linalg.norm(l), 1e-6)
        for jn, deg in (('Spine1', add_tr[i] / 3), ('Spine2', add_tr[i] / 3), ('Spine3', add_tr[i] / 3), ('Neck', add_hd[i] / 2), ('Head', add_hd[i] / 2)):
            h = np.radians(deg) / 2; q = np.r_[ax * np.sin(h), np.cos(h)]; R = SW._qm(q); j = ix[jn]; piv = P[i, j].copy()
            for k in kids[j]: P[i, k] = piv + R @ (P[i, k] - piv); Q[i, k] = SW._qmul(q, Q[i, k])
        for k in range(len(names)):
            if k not in legs: P[i, k, 1] += dip[i]
    T['P'] = P.round(5).tolist(); T['Q'] = Q.round(6).tolist(); T['_fm2'] = {'plug': 'CMU 62_24 trunk/head/dip time-mapped', 'map': MAPT, 'k': PLUG_K}
    out = f'{H}/takes/fm2_ms_v2rB1_max.final.json'; json.dump(T, open(out, 'w'))
    new_tr = _pitch(T, P, 'Pelvis', 'Neck')
    for tt in (100.9, 101.0, 101.1, 101.2, 101.28, 101.34, 101.45, 101.55, 101.65):
        k = int(np.argmin(abs(t - tt))); print(f'{tt}: trunk {base_tr[k]:+.1f} -> {new_tr[k]:+.1f}  dip {dip[k]*100:+.1f} cm')
    print(run([PY, f'{PT}/retarget.py', '--char', f'{VS}/bakeoff/common/characters/max.glb', '--take', out, '--out', f'{H}/anim/fm2_ms_v2rB1_max.glb',
               '--clip', 'fm2_ms_v2rB1_max', '--align', 'none', '--place', 'world', '--world_ground', '0.0', '--ground', '0.0']).splitlines()[-1][:120])


PLUG_K = 0.8   # 62_24 bends ~55 deg past his stance; Max's Room B jack (knee height, 0.7 m) needs ~45


def cast_edit(d):
    """post-edit a CAST_OUT review cast (never cast/): Max's right free-hand window ends 89.86 + keyed big downstroke on the strum table"""
    from scipy.interpolate import PchipInterpolator
    c = json.load(open(f'{d}/max.json'))
    for e in c['instrument']['free_hands']:
        if e['hand'] == 'Right' and abs(e['window'][1] - 89.945) < 1e-3: e['window'][1] = 89.86; e['blend_s'] = 0.06
    c['_fm2'] = 'fm2 power chord body + keyed downstroke (strum table 89.80-90.12, free_hands R ends 89.86)'; json.dump(c, open(f'{d}/max.json', 'w'), indent=1)
    tm = json.load(open(f'{d}/tm_drop_max.json')); st = tm['strum']; z = np.array(st['z']); t = st['t0'] + np.arange(len(z)) / st['rate']
    K = [(89.80, 1.6), (89.88, 4.0), (89.945, -2.5), (89.985, -3.2), (90.02, 1.0), (90.05, -2.4), (90.085, -1.6), (90.12, 1.6)]
    m = (t >= K[0][0]) & (t <= K[-1][0]); z[m] = PchipInterpolator([k[0] for k in K], [k[1] for k in K])(t[m])
    st['z'] = np.round(z, 4).tolist(); st['_fm2'] = 'downstroke keyed 89.80-90.12 (wind-up +4 = 18 cm over the strings, hit -2.5 @89.945)'
    json.dump(tm, open(f'{d}/tm_drop_max.json', 'w'))


if __name__ == '__main__':
    if sys.argv[1] == 'cast_edit': cast_edit(sys.argv[2]); sys.exit()
    {'pc': pc, 'plug': plug,
     # Mixamo 'Guitar Playing' (rock, crouched bob; commercial OK, no credit): its dip + lowest strum hand at 0.50 s on the hit
     'pc_mx': lambda: pc('mx/guitar_playing.take.json', 0.50, (0.30, 0.36), 1.0, 'fm2_mx_drop_max', 'Mixamo Guitar Playing (commercial OK, no credit needed)'),
     # (fm3) the same Mixamo body over the restaged drop takes: fm3_drop_max_noplug (cable already in) / fm3_drop_max_side (left-hand plug beside him)
     'pc_mx_fm3': lambda: [pc('mx/guitar_playing.take.json', 0.50, (0.30, 0.36), 1.0, f'fm3_mx_{v}_max', 'Mixamo Guitar Playing (commercial OK, no credit needed)',
                              f'{MS}/takes/fm3_drop_max_{v}.final.json') for v in ('noplug', 'side')]}[sys.argv[1]]()
