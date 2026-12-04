# fm3 MAX: post-edit an fm3 review cast's max.json (never cast/) for the restaged FUNCTIONS plug (89.39-89.78, LZ.plug 89.69):
#   noplug: the cable is already in the amp (render with --max_plug pre): right-hand plug reach removed, the hand rests on the strat to 89.80
#   side:   he stands with the jack beside his LEFT hip: the plug reach moves to the LEFT hand (render with --max_plug hand_l), the left hand
#           stays free of the chord grip until 89.82 then back on the neck for the hit; the right hand rests on the strat to 89.80
#   .venv/bin/python bakeoff/free_mocap/tools/fm3_max_cast.py <cast dir> noplug|side
import json, sys
d, mode = sys.argv[1], sys.argv[2]; p = f'{d}/max.json'; c = json.load(open(p))
for L in c['layers']:
    if L.get('type') != 'reach' or L.get('hand') != 'Right': continue
    plug = [w for w in L['windows'] if abs(w['window'][0] - 89.39) < 1e-3]
    L['windows'] = [w for w in L['windows'] if w not in plug]
    for w in L['windows']:
        if abs(w['window'][1] - 89.64) < 1e-3: w['window'][1] = 89.80; w['blend_out_s'] = 0.06
    if mode == 'side' and plug:
        w = dict(plug[0]); w['lean_deg'] = 8; w['blend_in_s'] = 0.22
        c['layers'].append({'type': 'reach', 'hand': 'Left', 'windows': [w]})
        c['anchors']['plug_l'] = {'palm': 'Left', 'offset': [0.09, 0.0, 0.0]}
for e in c['instrument']['free_hands']:
    if mode == 'side' and e['hand'] == 'Left' and abs(e['window'][1] - 89.45) < 1e-3: e['window'][1] = 89.82; e['blend_s'] = 0.08
c['_fm3'] = f'fm3 plug staging: {mode}'; json.dump(c, open(p, 'w'), indent=1); print('FM3_MAX_CAST', d, mode)
