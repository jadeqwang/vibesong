# act3 smooth cast, THE STAGE + T1 (native_stage port, engine battle.js r5 + RAP_V48 'face'): per-hero windows / layers / anchors for the
# segments st_band (engine dump 109.55-110.47, drives from 109.6: the card 05 video hides 107.233-109.6) and st_t1 (dump 110.43-112.5,
# drives from the T1 cut 110.45). Called by tools/make_cast.py when those segments are in the build (engine/checkpoints/native_stage_cast.md).
#
# Shots: s75-s99 109.633-110.433 THE BAND (BAND_CUT camera, front-on three-shot on the stage: Charlie 'chord' (acoustic ON HIS FRONT,
# strokes on the 8ths), Jade 'sing' into her pencil + bandJade (left arm flung up, held), Max 'chord' (strat, strokes on the 8ths, opposite
# phase to Charlie)); s100-s135 110.467-111.633 T1 over-the-shoulder (Jade sing + rapJade groove, typing with the pencils 111.24-111.705
# ('drum', 16ths), Max idle (right hand rests on the strat), Charlie idle + beat bounce, acoustic ON HIS BACK); s136-s159 111.667-112.433
# RAP_FACE front-on Jade (ENTER pose 111.705-112.005, then the rap groove), Charlie runs to the firefly spot 112.1-112.32.
#
# MOTION SOURCES (interim, as verse 2): the engine's evaluated voxel skeleton retargeted, swappable per segment (cast/motion_sources.json).
# CANONICAL REPLACEMENT LATER (motion_canon_act3.md: the stage is the ONE dance section = canonical idle + a procedural GROOVE layer
# (pelvis dip 2-3 cm + head nod on every beat), not a choreographed clip; battle = battle idle + groove; Jade's rap = an upper-body
# layer over planted legs):
#   Jade    109.6-110.45 stage idle (canon Elated idle) + GROOVE layer + sing layer (right hand pencil-mic at the mouth, left arm flung up:
#           dump upper body, ARMS ONLY relative to the thorax) | 110.45-111.24 battle idle + groove + rapJade layer (nod / chest bounce,
#           left arm pump on the 8ths) | 111.24-111.705 typing layer (both pencils drum the 16ths; arms only) | 111.705-112.005 ENTER
#           (draw_rainbow keyed pose: layer) | 112.005-112.47 battle idle + groove + rap layer (RAP_FACE close-up: subtext + one shift).
#   Max     109.6-110.45 stage playing idle (canon Proud idle, weight shift) + GROOVE + strum layer (instrument strum table, static chord)
#           | 110.45-112.47 battle idle + groove, right hand resting on the strat (reach layer); EH chords 112.28-113.1 = strum layer.
#   Charlie 109.6-110.45 stage playing idle (canon idle, upright calib) + GROOVE + strum layer (acoustic on the front, static chord)
#           | 110.45-112.1 battle idle + groove (the engine's 2 u beat bounce = the groove), acoustic slung on his back | 112.1-112.32 WALK /
#           JOG 2-3 steps to the firefly spot R5_C_T2 (canon run, 2 strikes on the 8ths) | 112.32-112.47 idle (throw wind-up 112.84 later).
import json, os
import numpy as np

UPM = 44.375
BAND = (109.6, 110.45)      # st_band drives [109.6, T1 cut 110.45); the BAND shot is 109.633-110.433
T1_CUT = 110.45
TYPE = (111.24, 111.705)    # Jade 'drum' (typing with the pencils)
ENTER = 111.705
RAP_FACE = 111.662
EH = [112.33, 112.56, 112.78]
C_RUN = (112.1, 112.32)     # Charlie steps up to the firefly (R5_C_T2)
STRUM_STROKE_S = 0.07       # stroke duration (ends on the 8th)
MIC_TIP = [0.0, 0.02, 0.14] # graphite tip in Jade's Head bone frame (m): ~4 cm in front of / under the lips


def beat_index(R):
    T = json.load(open(f'{R}/../../analysis/timing.json'))['beat_grid']['beats']
    return np.array([b['t'] for b in T]), np.array([b['i'] for b in T], float)


def strum_8ths(tt, R, phase, t0, t1):
    """stroke value on the 8th grid (the engine's 'chord' frames toggle every 8th: frame = (e8 + phase) % 2): a stroke of STRUM_STROKE_S
    ending on each 8th, alternating down / up (+1 / -1); frame 0 = +1. Values only inside [t0, t1], NaN elsewhere."""
    bt, bi = beat_index(R)
    z = np.full(len(tt), np.nan)
    m = (tt >= t0) & (tt <= t1)
    b = np.interp(tt[m], bt, bi)                         # fractional beat index (engine T.beatAt)
    e8 = np.floor(b * 2)
    fr = (e8 + phase) % 2
    cur = np.where(fr == 0, 1.0, -1.0)
    # time to the NEXT 8th: ease from cur to -cur over the last STRUM_STROKE_S before it
    nxt_b = (e8 + 1) / 2.0
    nxt_t = np.interp(nxt_b, bi, bt)
    u = np.clip(1.0 - (nxt_t - tt[m]) / STRUM_STROKE_S, 0.0, 1.0); u = u * u * (3 - 2 * u)
    z[m] = cur * (1 - u) + (-cur) * u
    return z


# (bt) GROOVE (Jade 2026-12-03: subtle on-beat groove, hip dip + head nod, as a layer over the planted motion, on the stage and the
# battle line): playthru layer "groove" (groove.gd, runs before the feet IK). Per-hero windows skip the stretches where the dump already
# moves on the beat or the hero acts (Jade's rap nods from the engine's rapJade groove, typing, ENTER; Charlie's engine beat bounce).
GROOVE = dict(dip_m=0.02, nod_deg=4.0, chest_deg=1.0, lag_beats=0.08, sharpness=2.0, every_beats=1)
GROOVE_HERO = {
    'jade':    dict(phase_beats=0.0, windows=[(109.6, 110.45, {}), (110.45, 111.24, {'nod_deg': 0.0}), (112.005, 112.6, {'nod_deg': 0.0})]),
    'max':     dict(phase_beats=0.04, windows=[(109.6, 112.6, {})]),
    'charlie': dict(phase_beats=-0.04, windows=[(109.6, 110.45, {})]),
}


def groove_layers(h, R):
    """all groove layers for a hero: the base windows + one layer per override set"""
    gh = GROOVE_HERO.get(h)
    if not gh: return []
    bt, _ = beat_index(R); out = []
    for k, (a, b, ov) in enumerate(gh['windows']):
        p = dict(GROOVE, phase_beats=gh['phase_beats']); p.update(ov)
        out.append(dict(type='groove', id=f'st_groove_{h}_{k}', windows=[dict(window=[a, b], blend_in_s=0.001 if a in (109.6, 110.45) else 0.25,
                    blend_out_s=0.001 if b == 110.45 else 0.25)], beats=[round(float(x), 4) for x in bt], **p))
    return out


def _cut_window(ws, at, key='window'):
    """windows that run past `at` (a hard switch: the BAND starts) end there"""
    for w in ws:
        if w[key][1] > at and w[key][0] < at: w[key] = [w[key][0], at]


def apply(h, c, tm, R, tt):
    st = {'_doc': 'stage + T1 (tools/st_cast.py): windows in song time; engine refs battle.js (BAND_T, T1_CUT, RAP_FACE, ENTER)'}
    # the feet's rest / planted ankle references are clip-wide (playthru character.gd): measured over the segments before the stage only,
    # so appending st_* cannot move the drop / verse-2 feet (regression found 2-5 cm leg differences without this)
    stage_ref = os.environ.get('ST_REF') == 'stage'
    c['feet_ik']['ref_range'] = [109.6, 1e9] if stage_ref else [-1e9, 'end_before:st_band']   # (st) ST_REF=stage: stage-only ankle refs (independent of earlier swaps)
    if h in ('max', 'charlie'):
        ins = c['instrument']
        # the placement / carry / elbow-hinge solves sample poses over solve_range: pinned to the drop + verse-2 span so their numbers don't move;
        # (bt) ST_REF=stage: pinned to the stage window instead (a stage-only review cast: its numbers don't depend on earlier swaps; the
        # drop / verse 2 are rendered from their own approved cast)
        ins['solve_range'] = [109.6, 112.47] if stage_ref else [ins['solve_range'][0], 107.2]
        if stage_ref: ins['push_continuous'] = True   # (bt) playthru: no whole-step elbow jumps (Max's single-frame forearm flips 109.84 / 110.25)
        phase = 1 if h == 'max' else 0                      # engine: Charlie frame = e8 % 2, Max = (e8 + 1) % 2
        z = strum_8ths(tt, R, phase, BAND[0] - 0.05, BAND[1] + 0.05)
        if h == 'charlie' or 'strum' not in tm:
            base = np.zeros(len(tt))
        else:
            base = np.array(tm['strum']['z'], float)
        tm['strum'] = {'t0': float(tt[0]), 'rate': 120.0, 'z': np.round(np.where(np.isnan(z), base, z), 4).tolist()}
        st['strum'] = {'window': list(BAND), 'grid': '8ths, stroke %.2f s ending on the 8th' % STRUM_STROKE_S, 'phase': phase}
    if h == 'max':
        ins = c['instrument']
        # right hand: instrument-driven (strum) in the band shot; free (clip) + the rest-on-the-body reach before / after
        _cut_window([f for f in ins['free_hands'] if f['hand'] == 'Right'], BAND[0])
        ins['free_hands'].append({'hand': 'Right', 'window': [BAND[1], 999], 'blend_s': 0.001})
        reach = next(L for L in c['layers'] if L['type'] == 'reach' and L['hand'] == 'Right')
        _cut_window(reach['windows'], BAND[0])
        rest = {k: v for k, v in reach['windows'][0].items() if k not in ('window', 'blend_in_s', 'blend_out_s')}
        reach['windows'].append(dict(window=[BAND[1], 999], blend_in_s=0.001, blend_out_s=0.001, **rest))   # T1: hand back on the body (cut)
    if h == 'charlie':
        ins = c['instrument']
        # acoustic: slung on his back, hands free (clip) everywhere EXCEPT the band shot, where he plays it on his front (hard cuts both sides)
        for key in ('carry', 'free_hands'):
            new = []
            for w in ins[key]:
                if w['window'][0] < BAND[0] < w['window'][1]:
                    a = dict(w, window=[w['window'][0], BAND[0]]); b = dict(w, window=[BAND[1], w['window'][1]]); new += [a, b]
                else: new.append(w)
            ins[key] = new
        ins['fret_hold'] = {'pose': '../../common/fret/pose_charlie_acoustic_A5.json', 'apply': True}   # one held chord (game world)
        ins['strum_amplitude_m'] = 0.05
        # the playing placement was solved on drop / verse-2 poses only (he never played there): QA st1 found the acoustic 8.4 cm into his
        # torso in the band -> its distance is also solved on band poses (playthru place_solve_times; the carry keeps solve_range)
        ins['place_solve_times'] = [round(BAND[0] + 0.05 + k * (BAND[1] - BAND[0] - 0.1) / 7, 3) for k in range(8)]
        st['playing'] = list(BAND)
    if h == 'jade':
        st['sing'] = list(BAND); st['typing'] = list(TYPE); st['enter'] = ENTER
        # SINGING INTO THE PENCIL (master: the pencil at her mouth in the band shot + the RAP_FACE close-up; the retargeted voxel hand left
        # the pink pencil's end 27 cm from the mouth, QA st1): a right-hand reach in the HEAD bone's frame (y up, z forward, x her left) so
        # the graphite tip sits 4 cm in front of / under the lips and the pencil rises to it from a fist at the chin (palm medial, held
        # like a mic). The hand follows the head (sing / nod) - the dump's own arm drives the elbow.
        tip = np.array(json.load(open(f'{R}/cast/v2_poke_tip.json'))['tip_in_palm']) if os.path.exists(f'{R}/cast/v2_poke_tip.json') else np.array([0.128, 0.016, 0.127])
        n = np.array([1.0, 0.0, 0.0]); u = np.array([0.0, 0.8, -0.6]); u /= np.linalg.norm(u)
        phi = np.arctan2(tip[2], tip[0])
        for e2 in (np.cross(n, u), np.cross(u, n)):
            d = np.cos(phi) * u - np.sin(phi) * e2; a = np.sin(phi) * u + np.cos(phi) * e2
            if np.dot(np.cross(d, n), a) > 0.99: break
        F = np.stack([d, n, a], 1); tip_t = np.array(MIC_TIP); palm = tip_t - F @ tip
        tgt = {'space': 'bone', 'bone': 'Head', 'point': list(np.round(palm, 4)), 'd': list(np.round(d, 4)), 'n': list(np.round(n, 4))}
        c['layers'].append({'type': 'reach', 'hand': 'Right', 'id': 'st_mic', 'windows': [
            dict(window=list(BAND), blend_in_s=0.001, blend_out_s=0.001, target=tgt, max_wrist_deg=60, lean_deg=0),
            dict(window=[ENTER + 0.3, 112.6], blend_in_s=0.15, blend_out_s=0.001, target=tgt, max_wrist_deg=60, lean_deg=0)]})
        st['mic'] = {'tip_in_head_m': MIC_TIP, 'windows': [list(BAND), [ENTER + 0.3, 112.6]]}
        tp = os.environ.get('ST_TYPING_TRACK') or f'{R}/out/st/typing_track.json'   # (fm2) gated: a review cast's own typing track (free_mocap clip)
        if os.environ.get('ST_REF') == 'stage' and os.path.exists(tp):
            # (bt) typing taps on the 16ths (tools/st_typing.py): the dumped hold + 2.5 cm taps, hands alternating; palm only (the hand keeps
            # its clip orientation, the pencils ride along). Inserted before the hand props so the pencils follow the tapping hand.
            TY = json.load(open(tp)); i0 = next((k for k, L in enumerate(c['layers']) if L['type'] != 'groove'), len(c['layers']))
            for side in ('Right', 'Left'):
                c['layers'].insert(i0, {'type': 'reach', 'hand': side, 'id': f'st_typing_{side}', 'windows': [dict(window=TY['window'], blend_in_s=0.05,
                    blend_out_s=0.05, target={'space': 'track', 'track': {'t0': TY['t0'], 'rate': TY['rate'], 'p': TY['hands'][side]}}, max_wrist_deg=60, lean_deg=0)]})
            st['typing_taps'] = {'window': TY['window'], 'tap_m': TY['tap_m']}
    if os.environ.get('ST_GROOVE', '1') == '1':
        gl = groove_layers(h, R)
        c['layers'] = gl + c['layers']; st['groove'] = [{k: g[k] for k in g if k != 'beats'} for g in gl]
    tm['_st'] = st
