#!/usr/bin/env python3
"""bakeoff timemap: song time (81.4-86.6) -> composite take time, reproducing engine/src/core/motion/walkMix.js under
--walk mix --phys r15 (beatWarp: take foot strikes snapped onto the song's beat grid through a monotone cubic; physWarp15 for Jade:
the tuck-jump flight plays at a constant rate over 0.40 s with the LANDING on the 84.352 bar, crouch / absorb knots around it).

Pure python3 (no numpy). Inputs (read-only): engine/assets/mocap/mocapMix/mix_rig.json (the engine's extracted clips: strikes,
contacts, per-frame dy), engine/assets/mocap/mocapMix/strum.json, analysis/timing.json (beat grid). tA per hero (= v44 go - 0.25 s)
is taken from the r15b engine log (out/dev/motion_r15/clips/show_r15_v2.log), see TA below.

  python3 bakeoff/common/tools/timemap.py            -> bakeoff/common/anim/timemap_{jade,max,charlie}.json
"""
import json, math, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
ENG = os.path.join(ROOT, 'engine')
OUT = os.path.join(ROOT, 'bakeoff', 'common', 'anim')
SONG = (81.4, 86.6)
RATE = 120
TA = {'jade': 82.044, 'max': 82.044, 'charlie': 82.456}           # r15b log: "[walk mix] <hero>: tA ..."
CLIP = {'jade': 'mx_jade', 'max': 'mx_max', 'charlie': 'mx_charlie'}
NAME = {'jade': 'jade_walkjump', 'max': 'max_walkstrum', 'charlie': 'charlie_walkstrum'}
MX_END, MX_RATE, JADE_RATE = 86.6, (0.6, 1.7), (0.6, 1.9)
PH = {'minAir': 8, 'Tair': 0.40, 'Tpush': 0.17, 'Tabs': 0.12, 'minHop': 3}
# engine r15b root15 info (formation; FYI for the Godot side, not applied to the clips): stride factor S, heading, end mark (world u at 86.4)
R15_INFO = {'jade': {'S': 1.0949, 'th2_deg': -109.23, 'end_u': [292, -21]}, 'charlie': {'S': 0.6793, 'th2_deg': 179.05, 'end_u': [239, -5]},
            'max': {'S': 0.5, 'th2_deg': -140.75, 'end_u': [206, 17]}}
# act3/turn.js HAT = [throw, tag, catch]; throw layer a-0.3 .. a+0.34 (mask upper), catch layer c-0.12 .. c+0.28 (mask arms)
HAT = [[81.93, 82.1, 82.42], [82.5, 82.84, 83.24], [84.98, 85.3, 85.66], [85.78, 86.04, 86.36]]

# ------------------------------------------------------------------ beat grid (show/timing.js)
BEATS = [b['t'] for b in json.load(open(os.path.join(ROOT, 'analysis', 'timing.json')))['beat_grid']['beats']]
def beat(i):
    n = len(BEATS)
    if i <= 0: return BEATS[0] + i * (BEATS[1] - BEATS[0])
    if i >= n - 1: return BEATS[n - 1] + (i - (n - 1)) * (BEATS[n - 1] - BEATS[n - 2])
    k = math.floor(i); f = i - k; return BEATS[k] + f * (BEATS[k + 1] - BEATS[k])
def beatAt(t):
    n = len(BEATS)
    if t <= BEATS[0]: return (t - BEATS[0]) / (BEATS[1] - BEATS[0])
    if t >= BEATS[n - 1]: return n - 1 + (t - BEATS[n - 1]) / (BEATS[n - 1] - BEATS[n - 2])
    lo, hi = 0, n - 1
    while hi - lo > 1:
        m = (lo + hi) >> 1
        if BEATS[m] <= t: lo = m
        else: hi = m
    return lo + (t - BEATS[lo]) / (BEATS[lo + 1] - BEATS[lo])
def jsround(x): return math.floor(x + 0.5)   # Math.round

# ------------------------------------------------------------------ walkMix.js ports
def monotone(K):
    n = len(K); d = [(K[i + 1][1] - K[i][1]) / (K[i + 1][0] - K[i][0]) for i in range(n - 1)]; m = [0.0] * n
    m[0] = d[0]; m[n - 1] = d[n - 2]
    for i in range(1, n - 1): m[i] = 0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2
    for i in range(n - 1):
        if d[i] == 0: m[i] = m[i + 1] = 0; continue
        a = m[i] / d[i]; b = m[i + 1] / d[i]; s = a * a + b * b
        if s > 9: t = 3 / math.sqrt(s); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]
    def f(x):
        if x <= K[0][0]: return K[0][1] + m[0] * (x - K[0][0])
        if x >= K[n - 1][0]: return K[n - 1][1] + m[n - 1] * (x - K[n - 1][0])
        i = 0
        while x > K[i + 1][0]: i += 1
        h = K[i + 1][0] - K[i][0]; t = (x - K[i][0]) / h; t2 = t * t; t3 = t2 * t
        return (2 * t3 - 3 * t2 + 1) * K[i][1] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * K[i + 1][1] + (t3 - t2) * h * m[i + 1]
    return f

def beat_warp(clip, tA, tEnd, grid, rate):
    K = [[tA, 0.0]]; tPrev = tA; bPrev = -1e9; used = []
    for s in clip['strikes']:
        tn = tPrev + (s['t'] - K[-1][1])
        b = jsround(beatAt(tn) / grid) * grid
        if b <= bPrev: b = bPrev + grid
        tb = beat(b)
        r = (s['t'] - K[-1][1]) / (tb - K[-1][0]) if tb != K[-1][0] else 1e9
        if r < rate[0] or r > rate[1] or tb <= K[-1][0] + 0.12: continue
        if tb > tEnd + 0.4: break
        K.append([tb, s['t']]); tPrev = tb; bPrev = b; used.append({'foot': s['foot'], 'take': s['t'], 'song': round(tb, 4), 'beat': b})
    L = K[-1]; K.append([L[0] + 1, L[1] + 1])
    return {'f': monotone(K), 'K': K, 'used': used}

def in_contact(clip, sd, i, N): return any(jsround(a * (N - 1)) <= i < jsround(b * (N - 1)) for a, b in clip['contacts'][sd])
def air_runs(clip, N, minLen):
    air = [not in_contact(clip, 'R', i, N) and not in_contact(clip, 'L', i, N) for i in range(N)]; runs = []; i = 0
    while i < N:
        if air[i]:
            j = i
            while j + 1 < N and air[j + 1]: j += 1
            if j - i + 1 >= minLen: runs.append((i, j))
            i = j
        i += 1
    return runs, air

def phys_warp15(W, clip, fps, N, DYI):
    runs, air = air_runs(clip, N, PH['minAir']); dyAt = lambda i: clip['frames'][i][DYI]
    def inv(f, u):
        lo, hi = 70.0, 100.0
        for _ in range(60):
            m = (lo + hi) / 2
            if f(m) < u: lo = m
            else: hi = m
        return (lo + hi) / 2
    for i0, i1 in runs:
        u0 = i0 / fps; u1 = (i1 + 1) / fps; f0 = W['f']; tL = inv(f0, u1); T = PH['Tair']; t0 = tL - T
        ib = i0 - 1
        for i in range(i0 - 1, max(0, i0 - 1 - jsround(0.35 * fps)) - 1, -1):
            if dyAt(i) < dyAt(ib): ib = i
        ia = i1 + 1
        for i in range(i1 + 1, min(N - 1, i1 + 1 + jsround(0.25 * fps)) + 1):
            if air[i]: break
            if dyAt(i) < dyAt(ia): ia = i
        ub = ib / fps; ua = ia / fps; tb = t0 - PH['Tpush']; ta = tL + PH['Tabs']
        K = [k for k in W['K'] if (k[0] < tb - 0.08 or k[0] > ta + 0.08) and (k[1] < ub or k[1] > ua)]
        K += [[tb, ub], [t0, u0], [tL, u1], [ta, ua]]; K.sort(key=lambda k: k[0])
        g = monotone(K)
        W['f'] = (lambda g, t0, tL, u0, u1, T: (lambda t: u0 + (u1 - u0) * (t - t0) / T if t0 <= t <= tL else g(t)))(g, t0, tL, u0, u1, T)
        W['K'] = K
        W.setdefault('phys', []).append({'take': [u0, u1], 'song': [t0, tL], 'crouch': [ub, tb], 'absorb': [ua, ta], 'rate': (u1 - u0) / T})
    return W

def song_at(tau, f, lo, hi):
    for _ in range(60):
        m = (lo + hi) / 2
        if f(m) < tau: lo = m
        else: hi = m
    return (lo + hi) / 2

def build(hero):
    rig = json.load(open(os.path.join(ENG, 'assets', 'mocap', 'mocapMix', 'mix_rig.json')))
    clip = rig['clips'][CLIP[hero]]; fps = clip['fps']; N = clip['n']; J = (len(clip['frames'][0]) - 7) // 4; DYI = J * 4 + 1
    tA = TA[hero]
    W = beat_warp(clip, tA, MX_END, 1, JADE_RATE if hero == 'jade' else MX_RATE)
    if hero == 'jade': phys_warp15(W, clip, fps, N, DYI)
    tmax = (N - 1) / fps
    tau = lambda t: max(0.0, min(tmax, W['f'](t)))
    n = int(round((SONG[1] - SONG[0]) * RATE)) + 1
    ts = [round(SONG[0] + i / RATE, 6) for i in range(n)]
    taus = [round(tau(t), 5) if t >= tA else 0.0 for t in ts]
    inv = lambda u: song_at(u, W['f'], tA - 1, MX_END + 3)
    # contacts (engine clip contacts, normalized [a, b] of the take) -> song time
    cont = {}
    for sd, side in (('L', 'left'), ('R', 'right')):
        iv = []
        for a, b in clip['contacts'][sd]:
            ta = tA if a <= 0 else inv(a * (N - 1) / fps); tb = 99.0 if b >= 1 else inv(b * (N - 1) / fps)
            if tb <= SONG[0] or ta >= SONG[1]: continue
            iv.append([round(max(SONG[0], ta), 4), round(min(SONG[1], tb), 4), round(a * (N - 1) / fps, 4), round(b * (N - 1) / fps, 4)])
        cont[side] = iv
    out = {
        'format': 'bakeoff-timemap-v1', 'hero': hero, 'clip': NAME[hero],
        'source': 'reproduces engine walkMix.js beatWarp (+ physWarp15 for jade) under --walk mix --phys r15 (r15b); tA from the r15b log',
        'take': 'engine/out/dev/walk_mix/takes/%s.json' % hero, 'take_fps': fps, 'take_frames': N, 'take_dur': round(tmax, 5),
        'usage': 'take_t = interp(song_t, song, take_t) (linear on this 120 Hz table); animation frame = take_t * take_fps in the take-time clip '
                 '<hero>_<clip>.glb (frame 0 = take t 0). Before tA the engine blends from its old v44 walk (fade 0.3 s): here take_t = 0 (standing).',
        'song_range': list(SONG), 'rate': RATE, 'tA': tA, 'fade_in': [tA, tA + 0.3],
        'knots': [[round(k[0], 5), round(k[1], 5)] for k in W['K']],
        'knots_note': 'monotone cubic (Fritsch-Carlson) through knots, linear extrapolation; inside flights take_t is linear (see marks.flights)',
        'beats_used': W['used'], 'song': ts, 'take_t': taus,
        'contacts': cont, 'contacts_note': '[song_start, song_end, take_start, take_end] per planted interval (engine clip contacts)',
        'engine_r15_root': R15_INFO[hero],
        'engine_r15_root_note': 'engine root15: horizontal root = own take travel x S (smoothed track; step surge unscaled) rotated by th2 so the '
                                'hero reaches end_u (engine units, 44.4 u/m) at 86.4; Max/Charlie also scale leg swing by S. NOT baked here.',
    }
    marks = {}
    if hero == 'jade':
        p = W['phys'][0]
        marks.update({'takeoff': round(p['song'][0], 4), 'landing': round(p['song'][1], 4), 'flight_take': [round(x, 4) for x in p['take']],
                      'flight_rate': round(p['rate'], 4), 'crouch_bottom': {'song': round(p['crouch'][1], 4), 'take': round(p['crouch'][0], 4)},
                      'absorb_bottom': {'song': round(p['absorb'][1], 4), 'take': round(p['absorb'][0], 4)},
                      'landing_bar': 84.352, 'hop': [84.612, 84.763],
                      'spin_arms': [round(inv(2.6), 3), round(inv(3.7), 3)],
                      'flights_engine_r15': [{'s': [83.952, 84.352], 'T': 0.4, 'apex_cm': 16.2, 'main': True}, {'s': [84.612, 84.763], 'T': 0.151, 'apex_cm': 3.7, 'main': False}],
                      'note': 'flight is ballistic at 9.81 m/s2 in the engine (root y = parabola, not the take height); the song-time clip '
                              'jade_walkjump_song re-plans hips height the same way (push / parabola / absorb).'})
    if hero in ('max', 'charlie'):
        S = json.load(open(os.path.join(ENG, 'assets', 'mocap', 'mocapMix', 'strum.json')))['strum'][hero]
        def z_at(tu):
            f = max(0.0, min(len(S) - 1, tu * fps)); i = min(len(S) - 2, int(math.floor(f))); return S[i] + (S[i + 1] - S[i]) * (f - i)
        zs = [round(z_at(u), 4) for u in taus]
        ph = [round(((math.asin(max(-1, min(1, z))) / (2 * math.pi)) + 1) % 1, 4) for z in zs]
        tops, bots = [], []
        for i in range(1, len(zs) - 1):
            if zs[i] >= zs[i - 1] and zs[i] > zs[i + 1] and zs[i] > 0.3: tops.append(ts[i])
            if zs[i] <= zs[i - 1] and zs[i] < zs[i + 1] and zs[i] < -0.3: bots.append(ts[i])
        out['strum'] = {'hand': 'right', 'z': zs, 'phase': ph,
                        'note': 'z = picking (right) wrist height vs chest, high-passed, normalized -1..1, sampled on `song` (take strum.json '
                                'through this warp); engine voxfig chord: picking hand offset = 2.6 px * sin(2 pi phase). Downstroke = top -> bottom.',
                        'tops': [round(x, 4) for x in tops], 'bottoms': [round(x, 4) for x in bots]}
        out['play_window'] = [round(TA[hero] + 0.25 - (0.3 if hero == 'max' else 0.6), 3), MX_END + 0.5]
    if hero == 'charlie':
        marks['hat'] = [{'throw': a, 'tag': tg, 'catch': c, 'throw_layer': [round(a - 0.3, 3), round(a + 0.34, 3)], 'catch_layer': [round(c - 0.12, 3), round(c + 0.28, 3)],
                         'hand_off_guitar': [round(a - 0.3, 3), round(a + 0.34, 3)]} for a, tg, c in HAT]
        marks['hat_main'] = {'window': [84.68, 85.32], 'release': 84.98, 'tag': 85.3, 'catch': 85.66,
                             'note': 'right (strumming) hand leaves the guitar at 84.68, winds up, releases the boomerang cap at 84.98 (chest-front), '
                                     'comes back to the strum by 85.32; catch reach 85.54-85.94. Engine masks: throw = shoulderR/elbowR 1, body/head 0.5; '
                                     'fretting (left) hand stays on the neck.'}
    if hero == 'max':
        marks['chords_engine'] = 'Max chord hits (CUE.pairs) are extra keyed layers in the engine; not in this take'
    out['marks'] = marks
    return out, W

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for h in (sys.argv[1:] or ['jade', 'max', 'charlie']):
        o, W = build(h)
        json.dump(o, open(os.path.join(OUT, 'timemap_%s.json' % h), 'w'), separators=(',', ':'))
        print(h, 'tA', o['tA'], 'beats', ' '.join('%s%.2f>%.2f' % (u['foot'], u['take'], u['song']) for u in o['beats_used']),
              '| take_t at 86.6 = %.3f' % o['take_t'][-1], '| marks', {k: v for k, v in o['marks'].items() if k in ('takeoff', 'landing', 'spin_arms')})
