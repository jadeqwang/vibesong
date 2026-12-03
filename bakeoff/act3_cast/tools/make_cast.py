# act3 smooth cast: per-hero playthru-character-v1 configs (several motion segments joined in time) + one timemap per hero
# (contacts, per-foot ground track, Max's strum table) for the drop (engine/checkpoints/smooth_cast_act3.md, native_drop_a2_cast.md).
#   .venv/bin/python tools/make_cast.py [seg ...]        (default: drop_a1 drop_a2; each needs takes/<seg>_<hero>.json + anim/<seg>_<hero>.glb)
# MOTION SOURCES (swappable per segment): every hero config lists clips.segments [{id, song, song_t0, from, blend_s, source}];
# segment i takes over from `from` with a blend_s cross-fade. The default clip of a segment is anim/<seg>_<hero>.glb (the engine-dump
# retarget). To swap one stretch (e.g. a new mocap walk from the motion-design unit), put an override in cast/motion_sources.json:
#   {"max": {"drop_a2": {"song": "../anim/new_walk_max.glb", "song_t0": 88.0, "from": 88.0, "blend_s": 0.15,
#                        "contacts": "../anim/new_walk_max.contacts.json" (optional: {left: [[t0, t1]...], right: [...]}, song time)}}}
# and re-run this script (paths relative to cast/). A clip may also be ADDED as a new segment id (it takes over from its `from`).
#   (v2cast) VERSE 2 (94.2333-107.15): segments v2_room2 (dump 94.204-100.996) + v2_roomB (101.0-107.2), default when their takes
#   exist; the per-hero v2 layers / windows / anchors live in tools/v2_cast.py. CANONICAL LOCOMOTION SWAP POINTS (where Jade's picks
#   Elated / Proud / Charlie TBD replace the dump's walk / run / idle, per hero with times): see the header of tools/v2_cast.py and
#   engine/checkpoints/native_verse2_cast.md. The swap = a motion_sources.json override (or added segment) per stretch, the actions
#   (vault, throw / bounce, hop, poke, nod, pickup, point, cap tricks, e-test, duck) layered back from the dump (playthru take_layer.py).
# Hands / props (song time; Jade's drop2 answers, docs/decisions.md):
#   Max: right hand RESTS ON THE STRAT (reach layer, instrument space) while walking / standing; plugs the jack into the amp (reach
#        along the engine's own dumped hand path, pushed home at LZ.plug 89.69); wind-up / fling = the engine arm (free); the strokes
#        (power chord 89.933 / 90.05, re-hit 16ths 91.11-91.40, the three hey chords 92.56 / 93.18 / 93.58) = instrument strum IK
#        driven by a strum table from the dumped hand (stroke axis of the engine guitar); fretting hand = the static A5 chord (fret
#        hold vB2) from 89.40, the clip arm before.
#   Charlie: acoustic slung on his back from the drop (carry); cap = worn_prop: in his right hand POP-0.24..POP (88.06-88.30), the
#        canopy (FX unit owns it, external) 88.30-89.025, back on the head; hat tip lift at TIP 93.85 (inside the dance insert).
#   Jade: hands = clip (the JADE unit's pencil grip layer plugs in here: cast/jade_extra.json is merged into jade.json if present).
import sys, json, os
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEGS = sys.argv[1:] or ['drop_a1', 'drop_a2'] + [s for s in ('v2_room2', 'v2_roomB', 'st_band', 'st_t1') if os.path.exists(f'{R}/takes/{s}_jade.json')]   # (v2cast) (st)
SEG_JOIN = {'drop_a2': {'from': 87.95, 'blend_s': 0.08},      # a2 (dump 87.9-93.0) fades in 87.95-88.03 over a1 (ends 88.05)
            'v2_room2': {'blend_s': 0.001},                   # (v2cast) verse 2 Room 2 (dump 94.204-100.996): a hard switch inside the dance.s1 insert
            'v2_roomB': {'from': 101.0, 'blend_s': 0.001},    # (v2cast) Room B (dump 101.0-107.2): the C4 -> F cut at 101.0
            'st_band': {'from': 109.6, 'blend_s': 0.001},     # (st) the band shot (dump 109.55-110.47): hard switch under the card 05 video
            'st_t1': {'from': 110.45, 'blend_s': 0.001}}      # (st) T1 + RAP_FACE (dump 110.43-112.5): the T1 cut 110.45
V2 = any(s.startswith('v2_') for s in SEGS)                   # (v2cast) verse 2 in the build: tools/v2_cast.py adds its windows; drop windows
                                                              # that ran to 999 stop at v2_cast.CUT (inside the insert, t < 93.0 unchanged)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2_cast
import st_cast                                                # (st) the stage + T1 windows (tools/st_cast.py)
ST = any(s.startswith('st_') for s in SEGS)
OUT = os.environ.get('CAST_OUT', 'cast')   # (st) write the configs to <act3_cast>/<CAST_OUT>/ (same depth as cast/: relative paths hold), e.g. a regression build
os.makedirs(f'{R}/{OUT}', exist_ok=True)
HEIGHT = {'jade': 1.6088, 'max': 1.5891, 'charlie': 1.582}
UPM = 44.375
POP, LAND_T, TIP = 88.3, 88.86, 93.85
LZ = dict(plug=89.69, up=89.86, hit=89.933, up2=90.0, hit2=90.05, fling=90.1, rehit=91.11, end=91.4)
HEY = [92.56, 93.18, 93.58]
JACK = [671.426018, 37.0, 7.884345]          # engine amp jack (world_a2/hero_tracks.json room.jack at 89.69), engine units
AMP_C = [670.0, 18.0]                        # RA5.AMP (x, z): the jack faces away from the amp centre -> plug pushes toward it

def runs(fl, t0, fps):
    out = []; i = 0
    while i < len(fl):
        if fl[i]:
            j = i
            while j + 1 < len(fl) and fl[j + 1]: j += 1
            out.append([round(t0 + i / fps, 5), round(t0 + j / fps, 5)]); i = j
        i += 1
    return out

def runs_mask(m, tt):   # (v2cast) [t0, t1] runs of a boolean mask over times tt
    out = []; i = 0
    while i < len(m):
        if m[i]:
            j = i
            while j + 1 < len(m) and m[j + 1]: j += 1
            out.append([round(float(tt[i]), 5), round(float(tt[j]), 5)]); i = j
        i += 1
    return out

def ms_take(o):   # (ms) motion-swap unit (engine/checkpoints/motion_swap_act3.md): the segment's own take, path relative to cast/
    return json.load(open(os.path.normpath(os.path.join(R, 'cast', o['take']))))

def seg_list(h, src):
    out = []
    for k, seg in enumerate(SEGS):
        T = json.load(open(f'{R}/takes/{seg}_{h}.json')); t0 = T['t0']; n = len(T['P']); fps = T['fps']
        e = {'id': seg, 'song': f'../anim/{seg}_{h}.glb', 'song_t0': t0, 'from': SEG_JOIN.get(seg, {}).get('from', t0) if k else t0,
             'blend_s': SEG_JOIN.get(seg, {}).get('blend_s', 0.1), 'source': f'engine dump retarget (takes/{seg}_{h}.json)', '_take': T,
             '_end': t0 + (n - 1) / fps}
        o = src.get(h, {}).get(seg)
        if o: e.update({k2: v for k2, v in o.items() if k2 not in ('contacts', 'take')}); e['source'] = 'override cast/motion_sources.json'; e['_ov'] = o
        if o and o.get('take'): e['_take'] = ms_take(o); e['_end'] = e['_take']['t0'] + (len(e['_take']['P']) - 1) / e['_take']['fps']   # (ms)
        out.append(e)
    for sid, o in src.get(h, {}).items():   # added segments
        if sid not in SEGS:
            T2 = ms_take(o) if o.get('take') else None   # (ms) an override / added segment may carry its own take (contacts + per-foot ground track)
            out.append({'id': sid, **{k2: v for k2, v in o.items() if k2 not in ('contacts', 'take')}, 'source': 'added (motion_sources.json)', '_ov': o, '_take': T2,
                        **({'_end': T2['t0'] + (len(T2['P']) - 1) / T2['fps']} if T2 else {})})
    out.sort(key=lambda e: e['from'])
    return out

def merged_timemap(h, segs):
    """contacts / ground track / strum of each segment where it drives (from its `from` to the next segment's `from`)"""
    rate = 120.0; t0 = segs[0]['song_t0']; t1 = max(e.get('_end', e['from']) for e in segs)
    tt = t0 + np.arange(int(round((t1 - t0) * rate)) + 1) / rate
    gL = np.zeros(len(tt)); gR = np.zeros(len(tt)); con = {'left': [], 'right': []}
    for i, e in enumerate(segs):
        a = e['from'] if i else -1e9; b = segs[i + 1]['from'] + segs[i + 1].get('blend_s', 0.1) * 0.5 if i + 1 < len(segs) else 1e9
        T = e.get('_take')
        if e.get('_ov', {}).get('contacts'):
            C = json.load(open(os.path.join(R, 'cast', e['_ov']['contacts'])))
            cl = {'left': C['left'], 'right': C['right']}
        elif T is not None:
            cl = {'left': runs(T['contact']['L']['flag'], T['t0'], T['fps']), 'right': runs(T['contact']['R']['flag'], T['t0'], T['fps'])}
            if T.get('ground_track'):
                ts = T['t0'] + np.arange(len(T['P'])) / T['fps']; m = (tt >= a) & (tt < b)
                gL[m] = np.interp(tt[m], ts, T['ground_track']['L']); gR[m] = np.interp(tt[m], ts, T['ground_track']['R'])
        else: cl = {'left': [], 'right': []}
        for s in ('left', 'right'):
            for c0, c1 in cl[s]:
                c0, c1 = max(c0, a), min(c1, b)
                if c1 - c0 > 1e-3: con[s].append([round(c0, 5), round(c1, 5)])
    # (v2cast) no foot lock on MOVING ground (Max's lift 95.9-97.2: the lock holds its engage height while the pad rises -> 23 cm sinks,
    # knee hyperextension): contact frames where that foot's ground moves faster than 3 cm/s are dropped (the clip rides the lift itself)
    for s, gg in (('left', gL), ('right', gR)):
        mv = np.abs(np.gradient(gg) * rate) > 0.03; r2 = []
        for c0, c1 in con[s]:
            m = (tt >= c0) & (tt <= c1)
            if not mv[m].any(): r2.append([c0, c1]); continue
            for q0, q1 in runs_mask(~mv & m, tt): r2.append([q0, q1])
        con[s] = [c for c in r2 if c[1] - c[0] > 0.04]
    hard = [e['from'] for e in segs[1:] if e.get('blend_s', 0.1) < 0.01]   # (v2cast) hard switches (a cut / a room change): never join runs across
    for s in ('left', 'right'):   # join runs that touch at a segment boundary
        r = []
        for c0, c1 in sorted(con[s]):
            for hb in hard:
                if c0 < hb <= c1: c1 = round(hb - 1 / 120.0, 5)   # (v2cast) a run ends before a hard switch
            if c1 - c0 > 1e-3: r.append([c0, c1])
        out = []
        for c in r:
            if out and c[0] - out[-1][1] < 0.02 and not any(out[-1][1] < hb + 1e-6 and c[0] >= hb - 1e-3 for hb in hard): out[-1][1] = max(out[-1][1], c[1])
            else: out.append(c)
        con[s] = out
    tm = {'format': 'playthru-timemap-v1', '_doc': f'{h}: merged segments {[e["id"] for e in segs]} (tools/make_cast.py), song time',
          'tA': t0, 'song_range': [t0, t1], 'contacts': con,
          'ground_track': {'t0': t0, 'rate': rate, 'L': np.round(gL, 4).tolist(), 'R': np.round(gR, 4).tolist()}}
    return tm, tt

def max_strum(tt):
    """stroke value from the dumped engine hand: right hand in the engine guitar's frame, local y (the stroke axis), 2.5 u = 1"""
    z = np.zeros(len(tt))
    for seg in SEGS:
        p = f'{R}/skel/{seg}.json'
        if not os.path.exists(p): continue
        D = json.load(open(p)); ts = []; zs = []
        for s in D['samples']:
            e = s['h'].get('max')
            if not e or 'gtr' not in e: continue
            g = np.array(e['gtr']['m']).reshape(4, 4).T; hpos = np.append(np.array(e['J']['handR'][12:15]), 1.0)
            ts.append(s['t']); zs.append((np.linalg.inv(g) @ hpos)[1] / 2.5)
        m = (tt >= ts[0]) & (tt <= ts[-1]); z[m] = np.interp(tt[m], ts, zs)
    return np.clip(z, -1.6, 1.6)

def max_hand_track(t0, t1):
    """the engine's dumped right-hand path (world m) over [t0, t1] for the plug reach"""
    D = json.load(open(f'{R}/skel/drop_a2.json')); P = []; ts = []
    for s in D['samples']:
        if t0 - 1e-6 <= s['t'] <= t1 + 1e-6: ts.append(s['t']); P.append([v / UPM for v in s['h']['max']['J']['handR'][12:15]])
    return ts, P

_MS = os.environ.get('MOTION_SOURCES', f'{R}/cast/motion_sources.json')   # (st) frozen sources for a race-free build (e.g. cast_cur/motion_sources.json)
src = json.load(open(_MS)) if os.path.exists(_MS) else {}
for h in ('jade', 'max', 'charlie'):
    segs = seg_list(h, src)
    tm, tt = merged_timemap(h, segs)
    if h == 'max': tm['strum'] = {'t0': float(tt[0]), 'rate': 120.0, 'z': np.round(max_strum(tt), 4).tolist()}
    json.dump(tm, open(f'{R}/{OUT}/tm_drop_{h}.json', 'w'))
    t0 = segs[0]['song_t0']; t1 = tm['song_range'][1]
    c = {'format': 'playthru-character-v1', '_doc': f'{h}, act 3 smooth cast, drop segments (tools/make_cast.py; native_drop_a2_cast.md). Paths relative to this file.',
         'id': h, 'model': f'../../common/characters/{h}.glb', 'height_m': HEIGHT[h], 'timemap': f'tm_drop_{h}.json', 'ground_y': 0.0,
         'clips': {'song_t0': t0, 'segments': [{k: v for k, v in e.items() if not k.startswith('_')} for e in segs]},
         'start_t': t0, 'present_from': -1e9, 'active_range': [t0, t1],
         'placement': {'mode': 'none'}, 'feet_ik': {'enabled': True, 'blend': True, 'release_lift_m': 0.03}, 'springs': {'overrides': [{'contains': 'Hem', 'stiffness': 2.0}]},
         'surface_exclude': ['hair_hatless'], 'hidden_meshes': ['hair_hatless'] if h == 'charlie' else [], 'layers': [], 'anchors': {}}
    if h in ('max', 'charlie'):
        g = json.load(open(f'{R}/../godot2/cast/{h}.json'))['instrument']
        c['instrument'] = {'config': '../../godot2/instruments/' + os.path.basename(g['config']), 'placement': g['placement'], 'strap': {'mode': 'ribbon'},
                           'solve_range': [t0, t1]}
    if h == 'jade':
        c['feet_ik'].update({'drift_m': [0.12, 0.2]})   # her A1F turn-on-the-spot skates the clip foot ~6 cm: hold the lock longer (QA slide 3.0 cm WARN)
    if h == 'jade':
        c['hidden'] = [[89.284, 90.105]]
        # at GLAM beside the amp she stands 0.6 m from Max: the smooth Max (x1.21) + his strat headstock reach into her (QA 8.9 cm, 90.1-91.4);
        # 15 cm further from him, eased in while she is hidden (LZ insert) and out as she sprints off (feet mostly airborne)
        d = np.array([674 - 648, 0.0, -8 + 16]); d /= np.linalg.norm(d)
        c['offsets'] = [{'vector': list(np.round(d * 0.15, 4)), 'window': [89.6, 92.25], 'blend_s': 0.35}]   # drop_r5 inIns: she is kept out of the LZ insert on Max (the engine hides her)
    if h == 'charlie':
        c['instrument']['free_hands'] = [{'hand': 'Left', 'window': [t0 - 1, 999], 'blend_s': 0.001}, {'hand': 'Right', 'window': [t0 - 1, 999], 'blend_s': 0.001}]
        c['instrument']['carry'] = [{'mode': 'slung', 'window': [t0 - 1, 999], 'blend_s': 0.001, 'x_dir': [0.55, 0.83, 0.0], 'z_dir': [0.0, 0.0, -1.0], 'pos': [-0.05, 0.16], 'clearance_m': 0.03}]
        c['hidden_meshes'] = []
        c['layers'].append({'type': 'worn_prop', 'bone': 'Spring_Cap1', 'parent_bone': 'Head', 'hair_prefix': 'hair_hatless', 'hair_node': 'hair_hatless_P13',
                            'off': [[POP - 0.24, LAND_T + 0.165]], 'held': [{'window': [POP - 0.24, POP], 'hand': 'Right', 'offset': [0.0, 0.09, 0.03], 'rot_deg': [0, 0, 0]}],
                            'external': [[POP, LAND_T + 0.165]], 'lift': [{'t': TIP, 'dur_s': 0.34, 'height_m': 0.07, 'tilt_deg': -17}]})
        c['anchors'] = {'cap': {'layer': 'worn_prop'}}
    if h == 'max':
        ins = c['instrument']
        ins['placement'] = dict(ins['placement'], cy=float(os.environ.get('MAX_CY', 0.14)))   # worn higher (real band photos: short straps) -> clear of his thighs while walking
        ins['fret_hold'] = {'pose': '../../common/fret/pose_max_strat_A5_vB2.json', 'apply': True}
        # (v2cast) cast-fix mc2 (engine/checkpoints/cast_fix_mc2_max.md, settings as bakeoff/motion_canon/cast/max_proud_fix.json): taut strap
        # (playthru instrument/strap_taut.gd, per-frame fit, no springs) + the right elbow's hinge axis (resting hand on the body: no upper-arm roll flips)
        ins['strap'] = {'mode': 'taut', 'width_m': 0.05}
        ins['elbow_hinge'] = {'mode': 'auto', 'blend_deg': [179.0, 180.0], 'axis': {'Right': [0.778728, 0.0, 0.627361]}}
        ins['strum_amplitude_m'] = 0.045
        # instrument hands: Left = clip until the chord at the amp; Right = clip except the strokes (rest / plug = the reach layer on top)
        # (the power chord: the engine slams the hand from the wind-up onto the strings over 89.903-89.933; ours lands at 89.945 after an
        # 0.085 s slam, the hand's top speed ~5 m/s)
        strokes = [[LZ['hit'] + 0.012, LZ['fling'] - 0.01, 0.085], [LZ['rehit'] + 0.01, LZ['end'], 0.07], [HEY[0] - 0.12, v2_cast.CUT if V2 else 999, 0.07]]
        if V2: strokes.append([v2_cast.RB['amp'] - 0.06, v2_cast.RB['cross'] + 0.03, 0.12])   # (v2cast) Room B: plays at the amp (plugged in 101.28) until the crossing
        free_r = []; a = t0 - 1
        for s0, s1, bl in strokes: free_r.append({'hand': 'Right', 'window': [a, s0], 'blend_s': bl}); a = s1
        ins['free_hands'] = [{'hand': 'Left', 'window': [t0 - 1, LZ['plug'] - 0.24], 'blend_s': 0.2}] + free_r
        # the reach layer: rest on the body (palm on the strings over the pickups, fingers down the body, elbow over the top edge)
        rest_t = {'space': 'instrument', 'point': [-0.02, -0.03, 0.054], 'd': [0.25, -0.92, -0.12], 'n': [0.0, 0.0, -1.0]}
        rest = dict(target=rest_t, pole=[-0.10, 0.28, -0.12], pole_space='instrument', curl=[[18, 22, 12], [20, 24, 12], [22, 26, 14], [24, 28, 14]], thumb=[18, 12], max_wrist_deg=50)
        jack = np.array(JACK) / UPM; pdir = np.array([AMP_C[0] - JACK[0], 0.0, AMP_C[1] - JACK[2]]); pdir /= np.linalg.norm(pdir)
        tp0, tp1 = LZ['plug'] - 0.30, LZ['plug'] + 0.09
        ts, P = max_hand_track(tp0, tp1)
        hk = np.array(P[int(np.argmin(np.abs(np.array(ts) - LZ['plug'])))])
        grip = 0.09   # palm centre -> plug tip: pinch grip, the plug along the fingers (palm x), tip past the fingertips
        off = (jack - pdir * grip) - hk
        # the engine's own hand path snaps 30 u in 0.04 s as its press IK engages (89.46): reach a FIXED point instead (the jack, minus
        # the plug), the approach = the blend-in from the resting hand, pushed home along the socket axis at LZ.plug
        plug_t = {'space': 'world', 'point': list(np.round(jack - pdir * grip, 5)), 'd': list(np.round(pdir, 4)), 'n': [0.0, -1.0, 0.0]}
        c['layers'].append({'type': 'reach', 'hand': 'Right', 'windows': [
            dict(window=[t0 - 1, tp0 + 0.25], blend_in_s=0.001, blend_out_s=0.001, **rest),
            dict(window=[tp0, tp1], blend_in_s=0.25, blend_out_s=0.07, target=plug_t, press={'t': LZ['plug'], 'dir': list(np.round(pdir, 4)), 'depth_m': 0.03, 'dur_s': 0.1},
                 curl=[[40, 50, 30], [46, 56, 34], [55, 62, 40], [60, 66, 42]], thumb=[30, 36], max_wrist_deg=55, lean_deg=22),
            dict(window=[LZ['end'] + 0.02, HEY[0] - 0.12], blend_in_s=0.15, blend_out_s=0.1, **rest)]})
        c['anchors'] = {'plug_r': {'palm': 'Right', 'offset': [grip, 0.0, 0.0]}, 'strum': {'instrument_point': 'strum'}}
        tm['_plug'] = {'jack_m': list(np.round(jack, 5)), 'dir': list(np.round(pdir, 4)), 'plug_t': LZ['plug']}
        json.dump(tm, open(f'{R}/{OUT}/tm_drop_{h}.json', 'w'))
    if V2:   # (v2cast) verse-2 layers / windows / anchors (before the JADE fragment: its hand_prop layer stays LAST)
        v2_cast.apply(h, c, tm, R); json.dump(tm, open(f'{R}/{OUT}/tm_drop_{h}.json', 'w'))
    if ST:   # (st) stage + T1: Charlie plays on his front in the band shot, both strum tables on the 8ths, Max's rest windows
        st_cast.apply(h, c, tm, R, tt); json.dump(tm, open(f'{R}/{OUT}/tm_drop_{h}.json', 'w'))
    if ST and os.environ.get('DB') == '1':   # (db) the dance battle 110.45-119.0 (tools/db_cast.py; DB=1, off by default)
        import db_cast; db_cast.apply(h, c, tm, R, tt); json.dump(tm, open(f'{R}/{OUT}/tm_drop_{h}.json', 'w'))
    fr = f'{R}/../act3_jade/{h}_cast_fragment.json'   # the JADE unit's fragment (hair-down glb + hand-held pencils; act3_jade/tools/merge_fragment.py
    if os.path.exists(fr) and os.environ.get('NO_FRAGMENT') != '1':   # semantics, paths relative to cast/). NO_FRAGMENT=1 skips it.
        F = json.load(open(fr)); c['model'] = F.get('model', c['model'])
        ov = c['springs']['overrides']
        for o in F.get('springs_overrides_add', []): ov[:] = [x for x in ov if x.get('contains') != o['contains']] + [o]
        if 'springs_colliders' in F: c['springs']['colliders'] = F['springs_colliders']; c['springs']['collide_chains'] = F.get('springs_collide_chains', [])   # (jade) hair-vs-back capsules
        for se in F.get('surface_exclude_add', []):
            if se not in c['surface_exclude']: c['surface_exclude'].append(se)
        for l in F.get('layers_add', []): c['layers'] = [x for x in c['layers'] if not (x.get('type') == l['type'] and x.get('id') == l.get('id'))] + [l]
        c['_fragment'] = os.path.relpath(fr, f'{R}/cast')
    if V2: v2_cast.post(h, c, R)   # (v2cast) pencils pinned along the tripod legs (prop_pin, after hand_prop)
    ex = f'{R}/cast/{h}_extra.json'   # other units' fragments, merged last
    if os.path.exists(ex):
        X = json.load(open(ex))
        for k, v in X.items():
            if k == 'layers': c['layers'] += v
            elif k == 'anchors': c['anchors'].update(v)
            else: c[k] = v
    json.dump(c, open(f'{R}/{OUT}/{h}.json', 'w'), indent=1)
    print(h, 'segments', [(e['id'], round(e['from'], 3), os.path.basename(str(e['song']))) for e in segs], 'contacts', {k: len(v) for k, v in tm['contacts'].items()})
