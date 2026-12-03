# act3 smooth cast, STAGE + T1 (native_stage_cast.md): hand / instrument / pencil contact numbers from a cast dump
# (<tag>.pose.json + <tag>.props.json from godot_native/tools/act3_cast_dump.gd --props_out).
#   .venv/bin/python tools/st_contacts.py ../godot_native/out/act3_cast/<tag>
# Band shot 109.633-110.433: strum palm -> the guitar's strum point, fret palm -> grip_neck (Max strat, Charlie acoustic), stroke count
# on the 8ths; Jade: pencil grip (grip point on the pencil -> palm centre) both hands, the pencil-mic (nearest pencil end -> mouth, approx
# Head joint + 7 cm forward / -6 cm), typing 111.24-111.705 (pencil-tip strokes), Charlie's guitar on his back in T1 (body vs his back).
import json, sys, os, numpy as np
B = sys.argv[1]
D = json.load(open(B + '.pose.json')); PS = json.load(open(B + '.props.json')); TP = np.array(PS['t'])
def st(x): x = np.asarray(x); return [round(float(np.min(x)), 1), round(float(np.median(x)), 1), round(float(np.max(x)), 1)]
def J(h):
    C = D['characters'][h]; return np.array(C['t'], float), np.array(C['pos'], float), {n: i for i, n in enumerate(C['joints'])}
def palm(P, ji, s): return P[:, ji[s + 'Hand']] * 0.45 + P[:, ji[s + 'HandMiddle1']] * 0.55
BAND = (109.633, 110.434); T1 = (110.466, 111.634); FACE = (111.666, 112.434); TYPE = (111.24, 111.705)
out = {}
for h in ('max', 'charlie'):
    t, P, ji = J(h); G = D['props'][f'guitar_{h}']; gp = G['points']; gn = gp['names']; GP = np.array(gp['pos'], float)
    gpt = lambda n: GP[:, gn.index(n)]
    m = (t >= BAND[0]) & (t < BAND[1])
    out[f'{h} band: strum palm -> strum point cm min/med/max'] = st(np.linalg.norm(palm(P, ji, 'Right')[m] - gpt('strum')[m], axis=1) * 100)
    out[f'{h} band: fret palm -> grip_neck cm min/med/max'] = st(np.linalg.norm(palm(P, ji, 'Left')[m] - gpt('grip_neck')[m], axis=1) * 100)
    # strokes: sign changes of the strum hand's velocity along the guitar's y (bass -> treble) axis
    o, yt = gpt('g_origin'), gpt('g_ytip'); Y = yt - o; Y /= np.linalg.norm(Y, axis=1)[:, None]
    ys = np.sum((palm(P, ji, 'Right') - o) * Y, 1)[m]; v = np.diff(ys); n_turn = int(np.sum(np.sign(v[1:]) != np.sign(v[:-1])))
    out[f'{h} band: strum hand stroke extent cm / direction changes (8ths in the shot: 11)'] = [round(float((ys.max() - ys.min()) * 100), 1), n_turn]
    if h == 'charlie':
        # T1 + face: acoustic on his back: guitar origin behind the chest (signed distance along his facing; facing = Hips->toe direction)
        for nm, (a, b) in (('T1', T1), ('face', FACE)):
            mm = (t >= a) & (t < b)
            if not mm.any(): continue
            hips = P[mm, ji['Hips']]; sp = P[mm, ji['Spine2']]
            fw = (P[mm, ji['LeftToeBase']] + P[mm, ji['RightToeBase']]) / 2 - (P[mm, ji['LeftFoot']] + P[mm, ji['RightFoot']]) / 2; fw[:, 1] = 0; fw /= np.linalg.norm(fw, axis=1)[:, None]
            out[f'charlie {nm}: guitar origin in front of Spine2 cm (negative = on his back) min/med/max'] = [round(float(x), 3) for x in st(np.sum((o[mm] - sp) * fw, 1) * 100)]
# Jade: pencils
t, P, ji = J('jade'); Jc = PS['c']['jade']
for node, s in (('hand_prop_pencil_pink_R', 'Right'), ('hand_prop_pencil_blue_L', 'Left')):
    R = np.array(Jc[node], float); tip = R[:, :3]; ax = R[:, 6:9]; ax /= np.linalg.norm(ax, axis=1)[:, None]
    pm = np.array([np.interp(TP, t, palm(P, ji, s)[:, k]) for k in range(3)]).T
    best = None
    for sg in (1, -1):
        d = np.linalg.norm(tip + sg * ax * 0.155 - pm, axis=1) * 100
        if best is None or np.median(d) < np.median(best[0]): best = (d, sg)
    d, sg = best
    for nm, (a, b) in (('band', BAND), ('T1', T1), ('face', FACE)):
        mm = (TP >= a) & (TP < b)
        if mm.any(): out[f'jade {s} pencil grip point -> palm centre cm ({nm}) min/med/max'] = st(d[mm])
    if s == 'Right':   # pencil-mic in the band: nearest pencil end to the mouth
        hd = np.array([np.interp(TP, t, P[:, ji['Head'], k]) for k in range(3)]).T; nk = np.array([np.interp(TP, t, P[:, ji['Neck'], k]) for k in range(3)]).T
        ht = np.array([np.interp(TP, t, P[:, ji['HeadTop_End'], k]) for k in range(3)]).T
        up = ht - hd; up /= np.linalg.norm(up, axis=1)[:, None]
        hips = np.array([np.interp(TP, t, P[:, ji['Hips'], k]) for k in range(3)]).T
        fw = (np.array([np.interp(TP, t, P[:, ji['LeftToeBase'], k]) for k in range(3)]).T + np.array([np.interp(TP, t, P[:, ji['RightToeBase'], k]) for k in range(3)]).T) / 2 - hips
        fw = fw - up * np.sum(fw * up, 1)[:, None]; fw /= np.linalg.norm(fw, axis=1)[:, None]
        mouth = hd + fw * 0.07 - up * 0.02
        end2 = tip + sg * ax * 0.24
        dm = np.minimum(np.linalg.norm(tip - mouth, axis=1), np.linalg.norm(end2 - mouth, axis=1)) * 100
        for nm, (a, b) in (('band', BAND), ('face', FACE)):
            mm = (TP >= a) & (TP < b)
            if mm.any(): out[f'jade pencil-mic: nearest pink-pencil end -> mouth cm ({nm}) min/med/max'] = st(dm[mm])
    mm = (TP >= TYPE[0]) & (TP < TYPE[1])
    if mm.any():
        y = tip[mm, 1]; v = np.diff(y); n_turn = int(np.sum((v[1:] > 0) & (v[:-1] <= 0)))
        out[f'jade typing {s}: tip vertical range cm / strokes (16ths in the window: ~6)'] = [round(float((y.max() - y.min()) * 100), 1), n_turn]
print(json.dumps(out, indent=1))
