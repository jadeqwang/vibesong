# (db) the five bug DANCERS (RIG unit's proxies on one shared humanoid skeleton, bakeoff/common/bugs/<bug>.glb; interface
# engine/checkpoints/native_battle_rig.md) driven by the same free CMU dance takes as the band, with the glitch behaviours as TIMING on top
# (FXB's timing table bakeoff/godot_native/out/db/bug_timing.json; positions = FXB's bug line, out/db/bug_anchors.json feet 'p').
#   .venv/bin/python bakeoff/act3_cast/tools/db_bugs.py [--notrip]     -> takes/dbb_<bug>[_nt].json, anim/dbb_<bug>[_nt].glb,
#                                                                         cast_db1_bugs[_nt]/<bug>.json (+ caterpillar followers)
# Choreography (song time):
#   A + B 110.45-113.683  the bugs' round: CMU 55_27 'dancing ant' (pantomime) tempo-locked to the beats, each bug OFF the beat its own way:
#         firefly OFF BEAT (half a beat late), beetle LOOP (a two-count loop: the same two beats again and again), moth MISS (freezes on
#         beat 3 of every bar, catches up on 4), ladybug GLITCH (stutter: holds every 3rd eighth for 0.1 s), caterpillar LAG (one count
#         late). Offsets in beats from bug_timing.json beat_offset_offbeat.
#   C 113.683-116.915     locking in: each bug's offset / glitch eases to 0 over its lock window (bug_timing.json lock[bug]).
#   D 116.915-119.0       UNISON with the band: the band's Macarena take (same tempo map, db_d_* pins), on the beat; the row stands 30 u
#         toward the party (FXB's D hop) and turns toward the camera.
#   Caterpillar TRIP 117.72 (not with --notrip): the lead pitches forward over its feet (accelerating 0.13 s fall to ~80 deg), lies to
#         118.5, back up by 118.85 (keyed: no free fall mocap converted). Followers: caterpillar_seg.glb x4, each replays the lead's take
#         i beats late, i * 0.21 m behind the lead (-z, toward the seats: the row's x gaps are taken by the other bugs).
import json, os, subprocess, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VS = os.path.normpath(f'{R}/../..'); PY = f'{VS}/.venv/bin/python'
PT = os.path.expanduser('~/Documents/playthru/motion'); FM = f'{VS}/bakeoff/free_mocap/takes'; BUGS = f'{VS}/bakeoff/common/bugs'
GN = f'{VS}/bakeoff/godot_native/out/db'; UPM = 44.375
BEATS = np.array([b['t'] if isinstance(b, dict) else b for b in json.load(open(f'{VS}/analysis/timing.json'))['beat_grid']['beats']])
NAMES = ['firefly', 'ladybug', 'beetle', 'moth', 'caterpillar']
C0, D0, END = 113.65, 116.885, 119.1   # switches between frames around W's cuts (bar lines 113.683 / 116.915)
NOTRIP = '--notrip' in sys.argv


def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: raise SystemExit(' '.join(map(str, c[:3])) + '\n' + r.stdout[-1500:] + r.stderr[-2500:])
    return r.stdout.strip()


def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def bidx(t): return np.interp(t, BEATS, np.arange(len(BEATS), dtype=float))
def btime(b): return np.interp(b, np.arange(len(BEATS), dtype=float), BEATS)


def nlerp(q0, q1, u):
    d = np.sum(q0 * q1, -1, keepdims=True); q1 = np.where(d < 0, -q1, q1); q = q0 * (1 - u) + q1 * u
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def sample(T, src):
    P = np.array(T['P']); Q = np.array(T['Q']); n = len(P); f = np.clip(np.asarray(src) * T['fps'], 0, n - 1)
    i0 = np.floor(f).astype(int); i1 = np.minimum(i0 + 1, n - 1); u = (f - i0)[:, None, None]
    return P[i0] * (1 - u) + P[i1] * u, nlerp(Q[i0], Q[i1], u), np.round(f).astype(int)


def tempo_map(tempo_take):
    """song t -> source t of a take_tempo output (its pins)"""
    pins = np.array(json.load(open(tempo_take))['tempo']['pins'])
    return lambda t: np.interp(t, pins[:, 0], pins[:, 1], left=None, right=None) + np.where(t > pins[-1, 0], (t - pins[-1, 0]) * (pins[-1, 1] - pins[-2, 1]) / (pins[-1, 0] - pins[-2, 0]), 0) + np.where(t < pins[0, 0], (t - pins[0, 0]) * (pins[1, 1] - pins[0, 1]) / (pins[1, 0] - pins[0, 0]), 0)


def glitch_time(bug, tt, timing):
    """song time -> the time this bug dances at (its glitch: a late / looping / freezing / stuttering clock), eased to tt over its lock"""
    off = timing['beat_offset_offbeat'][bug]; l0, l1 = timing['lock'][bug]; w = 1 - sm((tt - l0) / max(l1 - l0, 1e-3))   # 1 = full glitch
    b = bidx(tt)
    if bug == 'firefly': g = btime(b - 0.5)
    elif bug == 'caterpillar': g = btime(b - 1.0)
    elif bug == 'beetle':   # two-count loop: the same two beats (from its bar's beat 1) again and again
        bar0 = np.floor(b / 4) * 4; g = btime(bar0 + np.mod(b - bar0, 2.0) - off)
    elif bug == 'moth':     # MISS: freezes on beat 3 of every bar (a beat), catches up through beat 4
        k = np.mod(b, 4); g = btime(np.where(k < 2, b, np.where(k < 3, np.floor(b / 4) * 4 + 2, np.floor(b / 4) * 4 + 2 + 2 * (k - 3))) - 0.25)
    else:                   # ladybug GLITCH: stutter, every 3rd eighth held for 0.1 s
        e = np.floor(b * 2); hold = (np.mod(e, 3) == 0) & ((tt - btime(e / 2)) < 0.1); g = np.where(hold, btime(e / 2) - off * 0.4045, tt - off * 0.15)
    return tt + w * (g - tt)


def build_bug(bug, tm_ab, Tab, tm_d, Td, spot_a, spot_d, timing, props, part):
    """part 'ab' = 110.35 .. D0 + 0.1 (A-C, the glitch clock), 'd' = D0 - 0.1 .. END (unison): two clips joined by a hard switch at D0 (a
    position / facing jump baked inside one clip would be smeared over the frames around the cut)"""
    fps = 60.0; a0, a1 = (110.35, D0 + 0.1) if part == 'ab' else (D0 - 0.1, END); tt = a0 + np.arange(int(round((a1 - a0) * fps)) + 1) / fps
    tg = glitch_time(bug, tt, timing)
    P1, Q1, n1 = sample(Tab, tm_ab(tg)); P2, Q2, n2 = sample(Td, tm_d(tt)); d = np.full(len(tt), part == 'd')
    P = np.where(d[:, None, None], P2, P1); Q = np.where(d[:, None, None], Q2, Q1)
    # the two source takes are in different frames: put each into the bug's own frame separately (yaw + spot), D toward the camera
    names = Tab['names']; ix = {k: i for i, k in enumerate(names)}
    s_leg = props['leg']; out = {'format': Tab.get('format', 'playthru-take-v1'), 'fps': fps, 't0': float(tt[0]), 'names': names, 'parents': Tab['parents'], 'rest': Tab.get('rest')}
    X = np.zeros_like(P); QQ = np.zeros_like(Q)
    for m, T, spot, hd in ((~d, Tab, spot_a, 90.0), (d, Td, spot_d, 90.0 if bug == 'caterpillar' else 35.0)):   # the caterpillar keeps facing along the row (its followers replay it late: no delayed turn)
        if not m.any(): continue
        Pm = P[m]; s = s_leg / leg(T)
        l = Pm[:, ix['L_Hip']] - Pm[:, ix['R_Hip']]; f = np.cross(l, [0.0, 1.0, 0.0]).mean(0); h0 = np.degrees(np.arctan2(f[0], f[2]))
        th = np.radians(hd - h0); c, sn = np.cos(th), np.sin(th); Ry = np.array([[c, 0, sn], [0, 1, 0], [-sn, 0, c]])
        hm = 0.5 * (Pm[:, ix['L_Hip']] + Pm[:, ix['R_Hip']]); ctr = hm[:, [0, 2]].mean(0)
        Y = (Pm - np.array([ctr[0], 0.0, ctr[1]])) * [s, s, s]
        Y = Y @ Ry.T; Y[..., 0] += spot[0]; Y[..., 2] += spot[2]; Y[..., 1] += spot[1] - np.percentile(np.minimum(Y[:, ix['L_Foot'], 1], Y[:, ix['R_Foot'], 1]), 5)
        X[m] = Y; qy = np.array([0, np.sin(th / 2), 0, np.cos(th / 2)]); QQ[m] = qmul(qy, Q[m])
    if bug == 'caterpillar' and not NOTRIP: trip(X, QQ, tt, ix)
    out['P'] = X.round(5).tolist(); out['Q'] = QQ.round(6).tolist()
    # contacts: re-measured (as tools/db_dance.py recontact) on a flat ground per segment
    gnd = np.where(d, spot_d[1], spot_a[1]); out['ground_track'] = {'L': gnd.round(4).tolist(), 'R': gnd.round(4).tolist()}
    out['contact'] = {}
    for sd in 'LR':
        lo = X[:, ix[sd + '_Foot'], 1] - gnd; v = np.linalg.norm(np.gradient(X[:, ix[sd + '_Foot'], :][:, [0, 2]], axis=0), axis=1) * fps
        out['contact'][sd] = {'flag': ((lo < np.percentile(lo, 3) + 0.04) & (v < 0.45)).astype(int).tolist()}
    out['visible'] = [1] * len(tt); out['source'] = {'kind': 'db_bugs', 'ab': 'cmu 55_27', 'd': 'cmu 143_35'}
    return out


def qmul(a, b):
    x1, y1, z1, w1 = np.moveaxis(np.broadcast_to(a, b.shape), -1, 0); x2, y2, z2, w2 = np.moveaxis(b, -1, 0)
    return np.stack([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2], -1)


def trip(X, Q, tt, ix, t0=117.72, fall=0.13, down=118.5, up=118.85, deg=80.0):
    """pitch the whole body forward about the line through its toes (keyed: accelerating fall, bounce, lie, get up)"""
    u = np.where(tt < t0, 0.0, np.where(tt < t0 + fall, ((tt - t0) / fall) ** 2, np.where(tt < down, 1.0 - 0.06 * np.exp(-(tt - t0 - fall) * 18) * np.abs(np.sin((tt - t0 - fall) * 40)),
                 1.0 - sm((tt - down) / (up - down)))))
    for i in np.where(u > 0)[0]:
        toe = 0.5 * (X[i, ix['L_Foot']] + X[i, ix['R_Foot']]); hm = 0.5 * (X[i, ix['L_Hip']] + X[i, ix['R_Hip']])
        fw = np.cross(X[i, ix['L_Hip']] - X[i, ix['R_Hip']], [0, 1.0, 0]); fw[1] = 0; fw /= np.linalg.norm(fw); ax = np.cross([0, 1.0, 0], fw)
        a = np.radians(deg) * u[i]; K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); Rm = np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
        X[i] = (X[i] - toe) @ Rm.T + toe; q = np.r_[ax * np.sin(a / 2), np.cos(a / 2)]; Q[i] = qmul(q, Q[i][None])[0] if Q[i].ndim == 1 else qmul(q, Q[i])


def leg(T):
    P = np.array(T['P'][0]); ix = {n: i for i, n in enumerate(T['names'])}
    return float(np.mean([np.linalg.norm(P[ix[s + '_Hip']] - P[ix[s + '_Knee']]) + np.linalg.norm(P[ix[s + '_Knee']] - P[ix[s + '_Ankle']]) for s in 'LR']))


def main():
    timing = json.load(open(f'{GN}/bug_timing.json')); A = json.load(open(f'{GN}/bug_anchors.json'))['frames']
    prop = json.load(open(f'{BUGS}/proportions.json'))
    # A-C clip: 55_27 tempo-locked over the whole 110.35-117.0 (one map; each bug reads it at its own glitch clock)
    tmp = f'{R}/out/db/dbb_ab'
    print(run([PY, f'{PT}/take_tempo.py', '--take', f'{FM}/cmu_55_27.take.json', '--out', f'{tmp}.tempo.json', '--src-from', 6.8, '--src-to', 41.0, '--song-from', 109.3,
               '--song-to', 117.1, '--beats', *[b for b in BEATS if 108.3 < b < 118.1], '--per-beat', 1, '--rate-range', 0.8, 1.35, '--snap', 0.06]))
    Tab = json.load(open(f'{FM}/cmu_55_27.take.json')); tm_ab = tempo_map(f'{tmp}.tempo.json')
    Td = json.load(open(f'{FM}/cmu_143_35.take.json')); tm_d = tempo_map(f'{R}/out/db/db_d_jade.tempo.json')
    cdir = f'{R}/cast_db1_bugs' + ('_nt' if NOTRIP else ''); os.makedirs(cdir, exist_ok=True)
    for bug in NAMES:
        pa = np.array(A['100'][bug]['p']) / UPM; pd = np.array(A['300'][bug]['p']) / UPM
        J = prop['bugs'][bug]['joints_gltf']
        lg = np.linalg.norm(np.array(J['LeftUpLeg']) - np.array(J['LeftLeg'])) + np.linalg.norm(np.array(J['LeftLeg']) - np.array(J['LeftFoot']))
        if bug == 'firefly': pa[1] -= 6 / UPM; pd[1] -= 6 / UPM   # FXB's firefly hovers 6 u: the dancer stands on the step
        segs = []
        for part in ('ab', 'd'):
            T = build_bug(bug, tm_ab, Tab, tm_d, Td, pa, pd, timing, {'leg': float(lg)}, part)
            sid = f'dbb_{bug}_{part}' + ('_nt' if NOTRIP else ''); json.dump(T, open(f'{R}/takes/{sid}.json', 'w'))
            print(bug, part, run([PY, f'{PT}/retarget.py', '--char', f'{BUGS}/{bug}.glb', '--take', f'{R}/takes/{sid}.json', '--out', f'{R}/anim/{sid}.glb', '--clip', sid,
                                  '--align', 'none', '--place', 'world', '--world_ground', '0.0', '--ground', '0.0']).splitlines()[-1][:160])
            segs.append({'sid': sid, 'T': T, 'from': T['t0'] if part == 'ab' else D0})
        write_cfg(cdir, bug, f'{BUGS}/{bug}.glb', segs, prop['bugs'][bug]['height_m'])
    ids = NAMES + followers(cdir, '_nt' if NOTRIP else '', prop)
    json.dump({'_doc': 'bug dancers for native_main --smooth_bugs (tools/db_bugs.py)', 'ids': ids}, open(f'{cdir}/cast_list.json', 'w'), indent=1)


def runs(fl, t0, fps):
    out = []; i = 0
    while i < len(fl):
        if fl[i]:
            j = i
            while j + 1 < len(fl) and fl[j + 1]: j += 1
            if (j - i + 1) / fps >= 0.08: out.append([round(t0 + i / fps, 4), round(t0 + j / fps, 4)])
            i = j
        i += 1
    return out


def write_cfg(cdir, cid, model, segs, height, contacts=True):
    """one playthru-character-v1 config + timemap per dancer (paths relative to the config, as the band's cast dirs). segs: [{sid, T, from,
    delay (s, default 0: the clip plays delay late)}], hard switches at each from"""
    rate = 60.0; t0 = segs[0]['from']; t1 = max(s_['T']['t0'] + s_.get('delay', 0) + (len(s_['T']['P']) - 1) / s_['T']['fps'] for s_ in segs)
    tt = t0 + np.arange(int(round((t1 - t0) * rate)) + 1) / rate; gL = np.zeros(len(tt)); gR = np.zeros(len(tt)); con = {'left': [], 'right': []}
    for k, s_ in enumerate(segs):
        T = s_['T']; dl = s_.get('delay', 0.0); a = s_['from']; b = segs[k + 1]['from'] if k + 1 < len(segs) else 1e9
        ts = T['t0'] + dl + np.arange(len(T['P'])) / T['fps']; m = (tt >= a) & (tt < b)
        gL[m] = np.interp(tt[m], ts, T['ground_track']['L']); gR[m] = np.interp(tt[m], ts, T['ground_track']['R'])
        if contacts:
            for sd, key in (('L', 'left'), ('R', 'right')):
                for c0, c1 in runs(T['contact'][sd]['flag'], T['t0'] + dl, T['fps']):
                    c0, c1 = max(c0, a), min(c1, b - 1 / 120)
                    if c1 - c0 > 0.05: con[key].append([round(c0, 4), round(c1, 4)])
    tm = {'format': 'playthru-timemap-v1', '_doc': f'{cid}: dance battle bug dancer (tools/db_bugs.py)', 'tA': t0, 'song_range': [t0, t1], 'contacts': con,
          'ground_track': {'t0': t0, 'rate': rate, 'L': np.round(gL, 4).tolist(), 'R': np.round(gR, 4).tolist()}}
    json.dump(tm, open(f'{cdir}/tm_{cid}.json', 'w'))
    c = {'format': 'playthru-character-v1', '_doc': f'{cid}: dance battle bug dancer (tools/db_bugs.py; RIG proxy {os.path.basename(model)})', 'id': cid,
         'model': os.path.relpath(model, cdir), 'height_m': height, 'timemap': f'tm_{cid}.json', 'ground_y': 0.0,
         'clips': {'song_t0': segs[0]['T']['t0'] + segs[0].get('delay', 0.0), 'segments': [
             {'id': f'db_bug_{k}', 'song': os.path.relpath(f'{R}/anim/{s_["sid"]}.glb', cdir), 'song_t0': s_['T']['t0'] + s_.get('delay', 0.0), 'from': s_['from'],
              'blend_s': 0.001, 'source': 'tools/db_bugs.py (CMU 55_27 + 143_35, glitch timing)'} for k, s_ in enumerate(segs)]},
         'start_t': t0, 'present_from': 110.45, 'active_range': [t0, t1], 'placement': {'mode': 'none'},
         'feet_ik': {'enabled': True, 'blend': True, 'release_lift_m': 0.02}, 'springs': {'overrides': []}, 'surface_exclude': [], 'hidden_meshes': [],
         'layers': [], 'anchors': {'head_top': {'bone': 'Head', 'offset': [0.0, 0.33 * height / 0.9, 0.0]}}}
    json.dump(c, open(f'{cdir}/{cid}.json', 'w'), indent=1)


def followers(cdir, sfx, prop):
    """caterpillar followers: caterpillar_seg.glb x4 (Hips / Spine / legs only: retarget.py cannot map it), each PLAYS THE LEAD'S CLIPS
    (Godot binds its tracks by bone name; the arm / head tracks find no bone) i beats late (segment song_t0 / from + i beats), moved
    i * 0.21 m behind the lead (-z, toward the seats: the row's x gaps are taken by the other bugs) and down by the hips height difference
    (config offsets); the row's D move is carried by an offset from D0 until the late clip reaches it. No foot locks (contacts empty):
    the lead's hip sway is bigger than the segment's short legs absorb, so its little feet shuffle with it (locks slid 17-21 cm, dbb1)"""
    cs = prop['bugs']['caterpillar_seg']; sp = float(cs.get('spacing_m', 0.21)); dlb = float(cs.get('delay_beats_per_segment', 1.0))
    dy = float(cs['hips_y']) - float(cs['lead_hips_y']) + 0.068; ids = []   # +6.8 cm: measured sole sink of the first build (dbb1)
    A = json.load(open(f'{GN}/bug_anchors.json'))['frames']; jump = (np.array(A['300']['caterpillar']['p']) - np.array(A['100']['caterpillar']['p'])) / UPM
    for i in range(1, 5):
        dl = i * dlb * 0.4045; segs = []
        for part in ('ab', 'd'):
            sid = f'dbb_caterpillar_{part}{sfx}'; L = json.load(open(f'{R}/takes/{sid}.json'))
            segs.append({'sid': sid, 'T': L, 'from': L['t0'] + dl if part == 'ab' else D0 + dl, 'delay': dl})
        cid = f'cat{i}'; write_cfg(cdir, cid, f'{BUGS}/caterpillar_seg.glb', segs, 0.9 * float(cs['hips_y_scale']), contacts=False)
        c = json.load(open(f'{cdir}/{cid}.json'))
        c['offsets'] = [{'vector': [0.0, dy, -sp * i], 'window': [100.0, 200.0], 'blend_s': 0.001},
                        {'vector': [round(float(jump[0]), 4), 0.0, round(float(jump[2]), 4)], 'window': [D0, D0 + dl], 'blend_s': 0.001}]
        c['present_from'] = 110.45; c['_doc'] += f'; plays the lead clips {i} beat(s) late'; json.dump(c, open(f'{cdir}/{cid}.json', 'w'), indent=1); ids.append(cid)
    return ids


if __name__ == '__main__':
    main()
