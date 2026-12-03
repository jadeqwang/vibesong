"""(stfx) Canonical data for the stage / T1 / RAP_FACE FX (builders/act3/stfx_w.gd + stage_fx_bhv.gd) from the engine dump
bakeoff/drop_oracle/fx_st/fx.json (tools/dump_fx_st.mjs):
  data/stfx/rigs.json   the five battle bugs (battle_cast.js cast.C[n].bug: creatures makeBug, s = CAST_S = VOXEL * 2): per bug {s, seed,
                        parts [{name, parent, pivot (voxels), mat (material key), p (rest offset, world units), mesh {geo, mi (index in
                        cast.C[n].meshes = the glitch hash order), local?}}], chain (cast_<n> -> morph -> bug -> inner -> rig.root, only
                        if not identity), mats {key: material}}
  data/stfx/static.json spot cone / pool materials, battle_fx children (checker) params, top (mesa B top from the bug row), CAST_S
usage: .venv/bin/python tools/stfx_data.py [../drop_oracle/fx_st/fx.json]"""
import json, sys, os
D = sys.argv[1] if len(sys.argv) > 1 else '../drop_oracle/fx_st/fx.json'
OUT = 'data/stfx'; os.makedirs(OUT, exist_ok=True)
J = json.load(open(D)); st = J['static']; S = J['samples']
I16 = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
def r6(a): return [round(float(x), 6) for x in a]
def ident(m): return max(abs(a - b) for a, b in zip(m, I16)) < 1e-9
def rgeo(g):
    o = dict(g)
    for k, a in g.items():
        if isinstance(a, dict) and 'data' in a: o[k] = dict(a, data=[round(x, 5) if isinstance(x, float) else x for x in a['data']])
    return o
rigs = {}
for name, R in st['rigs'].items():
    parts = []
    for p in R['parts']:
        q = {'name': p['name'], 'parent': p['parent'], 'pivot': p['pivot'], 'mat': p['mat'], 'p': r6(p['p'])}
        if p['mesh']:
            m = {'geo': rgeo(p['mesh']['geo']), 'mi': p['mesh']['mi'], 'matKey': p['mesh']['matKey']}
            if not ident(p['mesh']['local']): m['local'] = p['mesh']['local']
            q['mesh'] = m
        else: q['mesh'] = None
        parts.append(q)
    chain = {k: v for k, v in R['chain'].items() if not ident(v)}
    rigs[name] = {'s': R['s'], 'seed': R['seed'], 'stance': R['stance'], 'parts': parts, 'chain': chain, 'mats': R['mats'], 'nmesh': len(R['meshNames'])}
json.dump(rigs, open(f'{OUT}/rigs.json', 'w'), separators=(',', ':'))
fx = {k: st[k] for k in ('fx', 'spots', 'CAST_S')}
json.dump(fx, open(f'{OUT}/static.json', 'w'), indent=0)
for n, R in rigs.items():
    print(n, 's', R['s'], 'seed', R['seed'], len(R['parts']), 'parts', sum(1 for p in R['parts'] if p['mesh']), 'meshes', 'chain', list(R['chain']), 'mats', list(R['mats']))
    print('   ', ' '.join(f"{p['name']}<{p['parent']}>{p['mat'][0]}" for p in R['parts']))
