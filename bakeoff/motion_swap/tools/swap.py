# motion swap (engine/checkpoints/motion_swap_act3.md): one canonical, motion-matched stretch for one hero -> a world-space take + baked
# clip that plugs into the act-3 smooth cast as a motion_sources.json segment (bakeoff/act3_cast/tools/make_cast.py).
#   .venv/bin/python bakeoff/motion_swap/tools/swap.py specs/<id>.json [--no-retarget]
# Pipeline (playthru motion/): mm_search (the hero's canonical 100STYLE set; real starts / stops / turns) -> take_beatlock (one heel strike
# per bar on the downbeat, natural steps between) -> take_fit (scale to the hero, rotate / move onto the master's blocking marks = the
# engine dump's hips; residual spread over travel; per-foot ground from the dump) -> take_layer (story-action ARMS from the dump, --fk)
# -> take_clear -> take_gaze (world targets) -> retarget --place world. Reports gait (cadence vs root travel) for the swap vs the dump.
# SPEC (json): {"hero", "id", "ref": dump seg id (blocking + ground + layers), "db": [style files], "rates": [lo, hi],
#   "segments": [mm_search segments; "profile": "auto" = the dump's hip speed, "heading_deg": "auto" = the dump's travel heading],
#   "marks": [t | [t, x, z, w]], "lock": {"from", "to", "pins": [...], "dev", "beats": "bars" | "beats" | [...]},
#   "layers": [{"over": seg id | path, "joints", "ref", "windows", "blend", "weight"}], "clear": r, "looks": [[a, b, [x, y, z] | "hero:<name>"]],
#   "fix_yaw": deg (optional)}
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.path.normpath(f'{H}/..'); VS = os.path.normpath(f'{B}/..')
PY = f'{VS}/.venv/bin/python'; PT = os.path.expanduser('~/Documents/playthru/motion'); MC = os.path.expanduser('~/.cache/playthru/mocap')
TIMING = json.load(open(f'{VS}/analysis/timing.json'))['beat_grid']
BARS = [x if isinstance(x, float) else x['t'] for x in TIMING['downbeats']]; BEATS = [x if isinstance(x, float) else x['t'] for x in TIMING['beats']]


def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: raise SystemExit(' '.join(map(str, c[:3])) + '\n' + r.stdout[-1500:] + r.stderr[-2500:])
    return r.stdout.strip()


def dbfile(name):
    for d in ('100style_r3', '100style_tr', 'cmu'):
        for ext in ('.bvh', ''):
            p = f'{MC}/{d}/{name}{ext}'
            if os.path.exists(p): return p
    raise SystemExit(f'no mocap file {name}')


def ref_take(seg, h):
    p = seg if seg.endswith('.json') else f'{B}/act3_cast/takes/{seg}_{h}.json'
    return p, json.load(open(p))


def hipmid(T):
    P = np.array(T['P']); ix = {n: i for i, n in enumerate(T['names'])}; t = T['t0'] + np.arange(len(P)) / T['fps']
    return t, 0.5 * (P[:, ix['L_Hip']] + P[:, ix['R_Hip']])


def smooth(x, sig):
    R = int(3 * sig) + 1; k = np.exp(-0.5 * (np.arange(-R, R + 1) / sig) ** 2); k /= k.sum()
    return np.stack([np.convolve(np.pad(x[:, d], R, mode='edge'), k, mode='valid') for d in range(x.shape[1])], 1)


def gait(T, a, b):
    """cadence (strikes/min), root travel speed, step length over [a, b] (contact starts of either foot while the hips move)"""
    fps = T['fps']; t, hm = hipmid(T); m = (t >= a) & (t <= b); xz = hm[:, [0, 2]]
    st = []
    for s in ('L', 'R'):
        f = np.array(T['contact'][s]['flag'], bool)
        for i in np.where(f[1:] & ~f[:-1])[0] + 1:
            if a <= t[i] <= b: st.append(t[i])
    st.sort(); travel = float(np.sum(np.linalg.norm(np.diff(xz[m], axis=0), axis=1)))
    if len(st) < 2: return {'strikes': len(st), 'travel_m': round(travel, 2)}
    dt = st[-1] - st[0]; i0, i1 = int(np.argmin(abs(t - st[0]))), int(np.argmin(abs(t - st[-1])))
    tr = float(np.sum(np.linalg.norm(np.diff(xz[i0:i1 + 1], axis=0), axis=1)))
    return {'strikes': len(st), 'cadence_spm': round(60 * (len(st) - 1) / dt), 'root_ms': round(float(tr / dt), 2), 'step_m': round(float(tr / (len(st) - 1)), 2),
            'travel_m': round(travel, 2)}


def _qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def bend(T, specs):
    """(max fork) forward hip-hinge lean baked into a take: Spine1, Spine2, Spine3 each turn deg/3 (eased window) about the horizontal axis
    that tips the trunk toward the target; every joint above turns with them (global Q + positions about each pivot)."""
    names = T['names']; par = T['parents']; P = np.array(T['P']); Q = np.array(T['Q']); t = T['t0'] + np.arange(len(P)) / T['fps']
    kids = lambda j: [k for k in range(len(names)) if _anc(par, k, j)]
    for a, b, deg, tg, *bl in specs:
        bl = bl[0] if bl else 0.15
        x = np.minimum(np.clip((t - a) / bl + 1, 0, 1), np.clip((b - t) / bl + 1, 0, 1)); w = x * x * (3 - 2 * x)
        for i in np.where(w > 0)[0]:
            d = np.array(tg, float) - P[i, 0]; d[1] = 0; d /= max(np.linalg.norm(d), 1e-6); ax = np.cross([0, 1.0, 0], d); ax /= np.linalg.norm(ax)
            h = np.radians(deg) * w[i] / 6.0; q = np.r_[ax * np.sin(h), np.cos(h)]; R = _qm(q)
            for jn in ('Spine1', 'Spine2', 'Spine3'):
                j = names.index(jn); piv = P[i, j].copy()
                for k in kids(j):
                    P[i, k] = piv + R @ (P[i, k] - piv); Q[i, k] = _qmul(q, Q[i, k])
    T['P'] = P.round(5).tolist(); T['Q'] = Q.round(6).tolist()


def hit_pose(T, specs):
    """(ms follow-up) a keyed accent over the take (e.g. a rock power-chord hit): weight w(t) rises over [a, t] (smoothstep), holds to
    t + hold, releases by b. The trunk tips FORWARD over the hips (Spine1..3 share fwd_deg, axis = the hips' own left axis, so 'forward'
    is wherever the body faces), Neck + Head nod by nod_deg, and the body drops dip_m (pelvis and everything above it; knees / ankles /
    feet stay, so retarget's leg IK bends the knees on the planted feet). spec: {t, a, b, hold, fwd_deg, nod_deg, dip_m}"""
    names = T['names']; par = T['parents']; P = np.array(T['P']); Q = np.array(T['Q']); tt = T['t0'] + np.arange(len(P)) / T['fps']
    ix = {n: i for i, n in enumerate(names)}; kids = {j: [k for k in range(len(names)) if _anc(par, k, j)] for j in range(len(names))}
    legs = {ix[n] for n in ('L_Knee', 'R_Knee', 'L_Ankle', 'R_Ankle', 'L_Foot', 'R_Foot')}
    for H in specs:
        sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
        w = np.where(tt < H['t'], sm((tt - H['a']) / max(H['t'] - H['a'], 1e-3)), 1 - sm((tt - H['t'] - H.get('hold', 0.1)) / max(H['b'] - H['t'] - H.get('hold', 0.1), 1e-3)))
        w[(tt < H['a']) | (tt > H['b'])] = 0
        for i in np.where(w > 0)[0]:
            l = P[i, ix['L_Hip']] - P[i, ix['R_Hip']]; l[1] = 0; ax = l / max(np.linalg.norm(l), 1e-6)   # +angle about the left axis tips the top forward
            for jn, deg in (('Spine1', H.get('fwd_deg', 0) / 3), ('Spine2', H.get('fwd_deg', 0) / 3), ('Spine3', H.get('fwd_deg', 0) / 3), ('Neck', H.get('nod_deg', 0) / 2), ('Head', H.get('nod_deg', 0) / 2)):
                h = np.radians(deg) * w[i] / 2; q = np.r_[ax * np.sin(h), np.cos(h)]; R = _qm(q); j = ix[jn]; piv = P[i, j].copy()
                for k in kids[j]: P[i, k] = piv + R @ (P[i, k] - piv); Q[i, k] = _qmul(q, Q[i, k])
            for k in range(len(names)):
                if k not in legs: P[i, k, 1] -= H.get('dip_m', 0) * w[i]
    T['P'] = P.round(5).tolist(); T['Q'] = Q.round(6).tolist()


def _anc(par, k, j):
    while k >= 0:
        if k == j: return True
        k = par[k]
    return False


def _qm(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def main():
    spec_p = sys.argv[1]; S = json.load(open(spec_p)); h = S['hero']; sid = S['id']; out = f'{H}/takes/{sid}'
    os.makedirs(f'{H}/takes', exist_ok=True); os.makedirs(f'{H}/anim', exist_ok=True); os.makedirs(f'{H}/out', exist_ok=True)
    rp, RT = ref_take(S['ref'], h); rt, rhm = hipmid(RT); rhs = smooth(rhm, 0.08 * RT['fps'])
    rv = np.linalg.norm(np.gradient(rhs[:, [0, 2]], axis=0), axis=1) * RT['fps']
    # 1. motion-matching script (auto profiles / headings from the dump's blocking). Profiles are WORLD speeds (the hero's): the
    # capture is played at the hero's scale s (leg ratio), so the source speed wanted = world speed / s
    s = json.load(open(f'{H}/out/scale_{h}.json'))['scale']
    segs = []
    for sg in S['segments']:
        sg = dict(sg)
        if sg.get('profile') == 'auto':
            ts = np.arange(sg['from'], sg['to'] + 1e-9, 0.1); sg['profile'] = [[round(float(x), 3), round(float(np.interp(x, rt, rv)) * sg.get('speed_k', 1.0), 3)] for x in ts]
        if sg.get('heading_deg') == 'auto':
            m = (rt >= sg['from']) & (rt <= sg['to']) & (rv > 0.3)
            if m.sum() > 2:
                d = rhs[np.where(m)[0][-1], [0, 2]] - rhs[np.where(m)[0][0], [0, 2]]; sg['heading_deg'] = round(float(np.degrees(np.arctan2(d[0], d[1]))), 1)
            else: sg['heading_deg'] = 0.0
        if sg.pop('profile_space', 'world') != 'source': sg['profile'] = [[x, round(v / s, 3)] for x, v in sg['profile']]   # 'source': already capture speeds (e.g. a reused natural-unit script)
        segs.append(sg)
    script = {'format': 'playthru-mm-script-v1', '_doc': f'motion swap {sid}', 'fps': 60, 'rates': S.get('rates', [0.9, 1.1]),
              'credit': S.get('credit', '100STYLE dataset – Ian Mason (CC BY 4.0)'), 'segments': segs}
    json.dump(script, open(f'{out}.script.json', 'w'), indent=1)
    db = [dbfile(x) for x in S['db']]
    print(run([PY, f'{PT}/mm_search.py', '--db', *db, '--script', f'{out}.script.json', '--out-take', f'{out}.mm.json', '--out-tm', f'{out}.mm.tm.json',
               '--report', f'{out}.mm.report.json', '--cuts', f'{MC}/100style_tr/Frame_Cuts.csv', '--blend', str(S.get('blend', 0.25))]))
    # 2. beat lock (one strike per bar by default)
    L = S.get('lock', {}); cur = f'{out}.mm.json'
    if L is not None and L != False:
        beats = BARS if L.get('beats', 'bars') == 'bars' else BEATS if L.get('beats') == 'beats' else L['beats']
        c = [PY, f'{PT}/take_beatlock.py', '--take', cur, '--out', f'{out}.lock.json', '--beats', *beats, '--dev', L.get('dev', 0.12),
             '--reach', L.get('reach', 0.3), '--report', f'{out}.lock.report.json']
        if L.get('pins'): c += ['--pin', *L['pins']]
        if 'from' in L: c += ['--from', L['from']]
        if 'to' in L: c += ['--to', L['to']]
        print(run(c)); cur = f'{out}.lock.json'
    # 3. scale (retarget's own leg ratio), fit onto the marks, ground from the dump
    mk = []
    for m in S['marks']:
        if isinstance(m, (int, float)): i = int(np.argmin(abs(rt - m))); mk.append([m, rhm[i, 0], rhm[i, 2], 1.0])
        elif isinstance(m, dict) and 'arc_from' in m:   # (jade fork) {"t", "arc_from", "w"}: the point on the dump's hip path at the arc
            # length the capture itself covers from arc_from to t (scaled to the hero): follow the blocking's path SHAPE at the capture's
            # own pace (a run the capture cannot do at the dump's speed)
            Tc = json.load(open(cur)); Pc = np.array(Tc['P'])[:, 0, [0, 2]] * s; tc = Tc['t0'] + np.arange(len(Pc)) / Tc['fps']
            mm_ = (tc >= m['arc_from']) & (tc <= m['t']); d = float(np.sum(np.linalg.norm(np.diff(Pc[mm_], axis=0), axis=1))) * m.get('k', 1.0)
            mr = rt >= m['arc_from']; ph = rhs[mr][:, [0, 2]]; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ph, axis=0), axis=1))]
            q = ph[min(int(np.searchsorted(arc, d)), len(ph) - 1)]; mk.append([m['t'], q[0], q[1], m.get('w', 1.0)])
        elif len(m) == 2: i = int(np.argmin(abs(rt - m[0]))); mk.append([m[0], rhm[i, 0], rhm[i, 2], m[1]])   # [t, weight]
        else: mk.append(list(m) + ([1.0] if len(m) == 3 else []))
    c = [PY, f'{PT}/take_fit.py', '--take', cur, '--out', f'{out}.fit.json', '--scale', s, '--hipmid', '--ground-ref', rp] + (['--warp', '--max-stride', S.get('max_stride', 0.12)] if S.get('warp', True) else []) + ['--report', f'{out}.fit.report.json'] + (['--max-spread', S['max_spread']] if 'max_spread' in S else []) + (['--warp-anchor'] if S.get('warp_anchor') else [])   # (jade fork) warp_anchor: no turn at the first mark
    for m in mk: c += ['--mark', *m]
    if 'fix_yaw' in S: c += ['--fix-yaw', '--yaw', S['fix_yaw']]
    print(run(c)); cur = f'{out}.fit.json'
    # 4. story-action layers (arms from the dump, relative to the thorax), arm clearance, gaze
    T = json.load(open(cur)); json.dump(T, open(f'{out}.final.json', 'w')); cur = f'{out}.final.json'
    for Ly in S.get('layers', []):
        op, _ = ref_take(Ly['over'], h)
        print(run([PY, f'{PT}/take_layer.py', '--base', cur, '--over', op, '--out', cur, '--joints', Ly['joints'], '--ref', Ly.get('ref', 'Spine3'),
                   '--blend', Ly.get('blend', 0.15), '--weight', Ly.get('weight', 1.0)] + (['--fk'] if Ly.get('fk', True) else []) + sum([['--window', a, b] for a, b in Ly['windows']], [])))
    if S.get('hit'):   # (ms follow-up) keyed accents: [{t, a, b, hold, fwd_deg, nod_deg, dip_m}] (tools/swap.py hit_pose)
        T = json.load(open(cur)); hit_pose(T, S['hit']); json.dump(T, open(cur, 'w'))
    if S.get('lean'):   # (max fork) [[a, b, deg, [x, y, z] world target, blend_s], ...]: a hip-hinge lean toward a world point (e.g. a low
        T = json.load(open(cur)); bend(T, S['lean']); json.dump(T, open(cur, 'w'))   # socket the hand must reach), Spine1..3 share it
    if S.get('unplant'):   # [[a, b, 'L'|'R'], ...]: that foot is free in the window (a layered leg action, e.g. a foot tap)
        T = json.load(open(cur)); tt = T['t0'] + np.arange(len(T['P'])) / T['fps']
        for a, b, sd in S['unplant']:
            f = np.array(T['contact'][sd]['flag']); f[(tt >= a) & (tt <= b)] = 0; T['contact'][sd]['flag'] = f.tolist()
        json.dump(T, open(cur, 'w'))
    if S.get('clear'): print(run([PY, f'{PT}/take_clear.py', '--take', cur, '--out', cur, '--radius', S['clear']]))
    if S.get('looks'):
        T = json.load(open(cur)); g = np.mean(T['ground_track']['L']); looks = []
        for a, b, tg in S['looks']:
            if isinstance(tg, str) and tg.startswith('hero:'):   # another hero's head (from that hero's dump at the window's middle)
                _, OT = ref_take(S['ref'], tg[5:]); ot = OT['t0'] + np.arange(len(OT['P'])) / OT['fps']; P = np.array(OT['P'])
                tg = P[int(np.argmin(abs(ot - 0.5 * (a + b)))), OT['names'].index('Head')].tolist()
            looks += ['--look', a, b, tg[0], g + (tg[1] - g) / s, tg[2]]
        po = sum(S.get('pitch_offset', {}).values()) if isinstance(S.get('pitch_offset'), dict) else S.get('pitch_offset', 0)
        print(run([PY, f'{PT}/take_gaze.py', '--take', cur, '--out', cur, '--pitch-offset', po] + looks))
    if S.get('foot_match'):   # (charlie fork) [{"t": junction, "ref": seg (default spec ref), "ease": s}]: at a junction with another
        # segment (e.g. the dump), each foot planted in BOTH takes at t is moved (xz, Ankle + Foot joints) onto the other take's planted
        # spot for the whole contact run containing t (eased in over the swing before it), so the cross-fade does not slide the feet
        T = json.load(open(cur)); tt = T['t0'] + np.arange(len(T['P'])) / T['fps']; P = np.array(T['P']); ix = {n: i for i, n in enumerate(T['names'])}
        for fm in S['foot_match']:
            _, OT = ref_take(fm.get('ref', S['ref']), h); ot = OT['t0'] + np.arange(len(OT['P'])) / OT['fps']; OP = np.array(OT['P']); oix = {n: i for i, n in enumerate(OT['names'])}
            k = int(np.argmin(abs(tt - fm['t']))); ko = int(np.argmin(abs(ot - fm['t'])))
            for sd in ('L', 'R'):
                f = np.array(T['contact'][sd]['flag'], bool); fo = np.array(OT['contact'][sd]['flag'], bool)
                if not (f[k] and fo[ko]): continue
                i0 = k; i1 = k
                while i0 > 0 and f[i0 - 1]: i0 -= 1
                while i1 < len(f) - 1 and f[i1 + 1]: i1 += 1
                d = OP[ko, oix[sd + '_Ankle'], [0, 2]] - P[k, ix[sd + '_Ankle'], [0, 2]]
                ne = max(1, int(fm.get('ease', 0.15) * T['fps'])); w = np.zeros(len(f)); w[i0:i1 + 1] = 1.0
                ramp = np.linspace(0, 1, ne + 1)[1:]; ramp = ramp * ramp * (3 - 2 * ramp); w[max(0, i0 - ne):i0] = ramp[-(i0 - max(0, i0 - ne)):] if i0 > 0 else []
                for j in (sd + '_Ankle', sd + '_Foot'): P[:, ix[j], 0] += w * d[0]; P[:, ix[j], 2] += w * d[1]
                print(f'foot_match {fm["t"]} {sd}: {np.linalg.norm(d) * 100:.1f} cm over {tt[i0]:.2f}-{tt[i1]:.2f}')
        T['P'] = P.round(5).tolist(); json.dump(T, open(cur, 'w'))
    # 5. retarget in the world (as the dump segments: tools/build_seg.sh)
    if '--no-retarget' not in sys.argv:
        print(run([PY, f'{PT}/retarget.py', '--char', f'{B}/common/characters/{h}.glb', '--take', cur, '--out', f'{H}/anim/{sid}.glb', '--clip', sid,
                   '--align', 'none', '--place', 'world', '--world_ground', '0.0', '--ground', '0.0']).splitlines()[-1][:300])
    T = json.load(open(cur)); a, b = S.get('gait', [T['t0'], T['t0'] + (len(T['P']) - 1) / T['fps']])
    rep = {'id': sid, 'hero': h, 'range': [round(T['t0'], 3), round(T['t0'] + (len(T['P']) - 1) / T['fps'], 3)], 'gait_window': [a, b],
           'swap': gait(T, a, b), 'dump': gait(RT, a, b), 'mm': json.load(open(f'{out}.mm.report.json'))['segments'],
           'lock': json.load(open(f'{out}.lock.report.json')) if os.path.exists(f'{out}.lock.report.json') and L is not None else None,
           'fit': json.load(open(f'{out}.fit.report.json'))}
    json.dump(rep, open(f'{H}/out/{sid}.report.json', 'w'), indent=1)
    print('GAIT swap', rep['swap'], '| dump', rep['dump'])


if __name__ == '__main__':
    main()
