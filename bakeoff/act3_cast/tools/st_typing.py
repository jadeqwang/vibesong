# (bt) Jade's typing 111.24-111.705 (engine 'drum' keyed frames, retargeted): her hands move ~20 cm into place, then HOLD still
# 111.30-111.62 (no taps), then swing into ENTER. This writes a palm path per hand from a cast pose dump (playthru pose json):
# palm = mid(Hand, HandMiddle1) as dumped, plus small taps on the 16ths (down TAP_M and back, hands alternating), inside TAPS.
# st_cast.py adds it as reach layers (space track) when the file exists.     st_typing.py <pose.json> <out.json>
import json, sys
import numpy as np
D = json.load(open(sys.argv[1]))
x = D['characters']['jade']; t = np.array(x['t']); J = x['joints']; P = np.array(x['pos'])
TAPS = (111.30, 111.64); TAP_M = 0.025; TAP_S = 0.07; RATE = 120.0
T = json.load(open('/home/jade/Documents/vibesong/analysis/timing.json'))['beat_grid']['beats']
bt = np.array([b['t'] for b in T]); bi = np.array([b['i'] for b in T], float)
tt = np.arange(TAPS[0], TAPS[1] + 1e-6, 1 / RATE)
out = {'_doc': 'tools/st_typing.py', 'window': list(TAPS), 't0': TAPS[0], 'rate': RATE, 'tap_m': TAP_M, 'hands': {}}
s16 = np.interp(np.arange(np.floor(np.interp(TAPS[0], bt, bi) * 4), np.ceil(np.interp(TAPS[1], bt, bi) * 4) + 1) / 4, bi, bt)   # 16th times
for side, ph in (('Right', 0), ('Left', 1)):
    palm = 0.5 * (P[:, J.index(side + 'Hand')] + P[:, J.index(side + 'HandMiddle1')])
    p = np.stack([np.interp(tt, t, palm[:, k]) for k in range(3)], 1)
    dy = np.zeros(len(tt))
    for k, ts in enumerate(s16):
        if k % 2 != ph: continue
        u = (tt - ts) / TAP_S          # down onto the 16th, back up after: a short sine bump centred on the hit
        dy = np.minimum(dy, -TAP_M * np.where(np.abs(u) < 1, 0.5 + 0.5 * np.cos(np.pi * u), 0))
    p[:, 1] += dy
    out['hands'][side] = np.round(p, 4).tolist()
    print(side, 'taps', int(sum(1 for k in range(len(s16)) if k % 2 == ph)), 'depth cm', round(-100 * dy.min(), 1))
json.dump(out, open(sys.argv[2], 'w'))
