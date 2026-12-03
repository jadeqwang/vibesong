"""(bt fxp) Canonical data for the battle's non-bug FX props (builders/act3/btfxp_w.gd + bt_fxp_bhv.gd) from the engine dump
bakeoff/drop_oracle/fxp_bt/fx.json (tools/dump_fxp_bt.mjs):
  data/btfxp/static.json   cap {geo, mat} (battle_fx F.caps capGeo()), tip {geo, mat} (k09 rainbowTip), push (the k09 pencil's lean
                           direction pushDir(), from the dumped tip matrix), cap_w (capGeo width along its brim axis, engine units)
  data/btfxp/anchors.json  engine anchor table (60 Hz): t, per hero {p (root), hR, hL}, per bug {g (group position), a (cast.anchor)}
usage: .venv/bin/python tools/btfxp_data.py [../drop_oracle/fxp_bt/fx.json]"""
import json, sys, os, math
D = sys.argv[1] if len(sys.argv) > 1 else '../drop_oracle/fxp_bt/fx.json'
OUT = 'data/btfxp'; os.makedirs(OUT, exist_ok=True)
J = json.load(open(D)); st = J['static']; S = J['samples']
def rgeo(g):
    o = {}
    for k, a in g.items():
        if k == 'voxEdge': continue
        if isinstance(a, dict) and 'data' in a: o[k] = dict(a, data=[round(x, 5) if isinstance(x, float) else x for x in a['data']])
        else: o[k] = a
    return o
capm = next(f for f in st['fx'] if f['i'] == 7)['mat']
bb = next(f for f in st['fx'] if f['i'] == 7)['bbox']
# push direction: tip y axis = (pd.x sin tilt, cos tilt, pd.z sin tilt), tilt = -0.25 (1 - u), u = (t - 118.40) / 0.34
push = None
for s in S:
    if s['tip'] and 118.41 < s['t'] < 118.6:
        u = (s['t'] - 118.40) / 0.34; tl = -0.25 * (1 - u); m = s['tip']
        push = [m[4] / math.sin(tl), m[6] / math.sin(tl)]; break
stat = {'cap': {'geo': rgeo(st['cap']), 'mat': capm}, 'tip': {'geo': rgeo(st['tip']['geo']), 'mat': st['tip']['mat']} if st['tip'] else None,
        'push': push, 'cap_w': bb[3] - bb[0], 'cap_bbox': bb}
json.dump(stat, open(f'{OUT}/static.json', 'w'), separators=(',', ':'))
A = []
for s in S:
    e = {'t': round(s['t'], 6), 'H': {n: {k: h[k] for k in ('p', 'hR', 'hL') if k in h} for n, h in s['H'].items()}, 'B': {n: {'g': b['g'], 'a': b['a'], 'v': b['v']} for n, b in s['B'].items()}}
    A.append(e)
json.dump({'rate': J['rate'], 't0': S[0]['t'], 'samples': A}, open(f'{OUT}/anchors.json', 'w'), separators=(',', ':'))
print('static: cap verts', len(st['cap']['position']['data']) // 3, 'cap_w', stat['cap_w'], 'push', push, '| anchors', len(A))
