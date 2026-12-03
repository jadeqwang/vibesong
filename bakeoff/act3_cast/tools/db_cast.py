# (db) act3 smooth cast, THE DANCE BATTLE 110.45-119.0 (bakeoff/godot_native/out/db/DANCE_BRIEF.md; engine/checkpoints/native_battle_cast.md
# "DANCE"). Called by tools/make_cast.py after tools/st_cast.py when DB=1 (with ST_REF=stage, as the stage review cast cast_st2):
#   DB=1 ST_REF=stage CAST_OUT=cast_db1 MOTION_SOURCES=<act3_cast>/db/motion_sources_db1.json .venv/bin/python bakeoff/act3_cast/tools/make_cast.py
# Everything before 110.45 stays as the stage cast: layer windows that start at / after 110.45 are dropped, windows running past it end
# there (only when their blend-out starts after 110.45, so earlier weights are unchanged); the feet use the stage's reference values
# (db/stage_refs.json, measured on cast_st2) before 110.45 and their own (measured over the dance segments) from 110.45 (playthru
# feet_ik.ref_ranges).
# MOTION (motion_sources entries, the hooks for better takes later; tools/db_motion_sources.py writes them):
#   st_t1 (override, from 110.45, hard: the T1 cut) = db idle: canonical 100STYLE ID (Jade Elated, Max Proud, Charlie Neutral) at the band
#           spot (db/spots.json), gaze at the bug row (bakeoff/motion_swap/specs/db_idle_<hero>.json) + the GROOVE layer below
#   db_dance_c (from 113.65, hard: just before the shot-C cut s196, bar 69) = own CMU dance, tempo-locked (tools/db_dance.py): Jade 55_27, Max 93_08
#           Charleston, Charlie 141_12 Twist
#   db_dance_d (from 116.885, hard: just before the shot-D cut s293, bar 71) = UNISON CMU 143_35 Macarena for all three (one move per beat)
# Props: Jade's pencils stay in hand (hand_prop windows unchanged); Charlie's acoustic stays slung on his back (carry); Max's strat stays
# strapped, his right hand rests on the body in the idle, both hands leave it while dancing (free hands from 113.65).
import json, os
import numpy as np
import st_cast

DBA = 110.45            # the T1 cut: the dance-battle window starts
C0, D0 = 113.65, 116.885      # switches between the frames around W's cuts s195|s196 and s292|s293 (bar lines 113.683 / 116.915)


def _cut(ws, key='window'):
    out = []
    for w in ws:
        a, b = float(w[key][0]), float(w[key][1])
        if a >= DBA - 1e-6: continue
        if b > DBA:
            bo = float(w.get('blend_out_s', w.get('blend_s', 0.0)))
            if b - bo >= DBA: w = dict(w, **{key: [a, DBA]}); w['blend_out_s'] = 0.001
        out.append(w)
    return out


def apply(h, c, tm, R, tt):
    db = {'_doc': 'dance battle (tools/db_cast.py): windows in song time', 'idle': [DBA, C0], 'dance_c': [C0, D0], 'dance_d': [D0, 119.1]}
    refs = json.load(open(f'{R}/db/stage_refs.json'))[h]
    c['feet_ik'].pop('ref_range', None)
    c['feet_ik']['ref_ranges'] = [{'from': -1e9, 'rest': refs['rest'], 'planted': refs['planted']}, [DBA, 1e9]]
    # layers: the stage's windows end at the cut
    keep = []
    for L in c['layers']:
        if 'windows' in L and L['type'] in ('reach', 'groove'):
            L['windows'] = _cut(L['windows'])
            if not L['windows']: continue
        keep.append(L)
    c['layers'] = keep
    if h in ('max', 'charlie'):
        ins = c['instrument']
        # placement / carry / hinge solves on the stage poses only (110.45+ is ours)
        ins['solve_range'] = [109.6, DBA]
    if h == 'max':
        ins = c['instrument']
        ins['free_hands'] = [f for f in ins['free_hands'] if f['window'][0] < DBA - 1e-6] + [
            {'hand': 'Right', 'window': [DBA, 999], 'blend_s': 0.001}, {'hand': 'Left', 'window': [C0, 999], 'blend_s': 0.001}]
        reach = next(L for L in c['layers'] if L['type'] == 'reach' and L['hand'] == 'Right' and not L.get('id'))
        rest = next(w for w in reach['windows'] if 'target' in w and w['target'].get('space') == 'instrument')
        rest = {k: v for k, v in rest.items() if k not in ('window', 'blend_in_s', 'blend_out_s', 'blend_s', 'press')}
        reach['windows'].append(dict(window=[DBA, C0], blend_in_s=0.001, blend_out_s=0.001, **rest))   # idle: right hand rests on the strat
        db['max_rest'] = [DBA, C0]; db['max_hands_free'] = [C0, 119.1]
    # GROOVE over the idle (the coordinator's stage values, tools/st_cast.py GROOVE / GROOVE_HERO phases)
    gh = st_cast.GROOVE_HERO.get(h, {'phase_beats': 0.0}); bt, _ = st_cast.beat_index(R)
    g = dict(type='groove', id=f'db_groove_{h}', windows=[dict(window=[DBA, C0], blend_in_s=0.001, blend_out_s=0.001)],
             beats=[round(float(x), 4) for x in bt if 109.0 < x < 121.0], **dict(st_cast.GROOVE, phase_beats=gh['phase_beats']))
    c['layers'] = [g] + c['layers']; db['groove'] = {k: v for k, v in g.items() if k != 'beats'}
    # anchors for the rating pops / FX (OVL projects them with W's cameras)
    c['anchors'].update({'head_top': {'bone': 'Head', 'offset': [0.0, 0.24, 0.0]}, 'hand_r': {'palm': 'Right', 'offset': [0.0, 0.0, 0.0]},
                         'hand_l': {'palm': 'Left', 'offset': [0.0, 0.0, 0.0]}})
    tm['_db'] = db
