#!/usr/bin/env python3
"""(st) the r5 column-cull uniforms (r5cols.js registry: n, a, h) per stage shot, read from the world_st oracle glob (world data, constant
per shot: band keep R0,R1 | T1 the range's keep R0,R1,C108 | face/fire cull []) -> data/st/r5cull.json {band, t1, face, fire}."""
import json
d = json.load(open('../drop_oracle/world_st/tracks.json'))
cuts = [('band', 109.6, 110.45), ('t1', 110.466, 111.66), ('face', 111.666, 112.47)]
out = {}
for name, a, b in cuts:
    rs = [g['r5'] for t, g in zip(d['t'], d['glob']) if a <= t < b]
    assert all(r == rs[0] for r in rs), name
    out[name] = rs[0]; print(name, len(rs), 'n', rs[0]['n'])
out['fire'] = out['face']   # (cull [] too)
json.dump(out, open('data/st/r5cull.json', 'w'))
