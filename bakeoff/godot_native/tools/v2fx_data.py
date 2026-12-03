"""(v2fx) Canonical data for the verse-2 FX (builders/act3/v2fx_w.gd + v2_fx_bhv.gd) from the engine dump
bakeoff/drop_oracle/fx_v2/fx.json (tools/dump_fx_v2.mjs):
  data/v2fx/rigs.json           bug rigs (ladybug = Q.ladybug, beetle, moth, firefly): parts {name, parent, p (rest offset), mesh {geo, mat}}
  data/v2fx/glitch_tree.json    the cypress avenue[1] geometry + matrixWorld + its Box3.setFromObject box {c, r = treeR, ymin, ymax}
  data/v2fx/anchors_engine.json engine anchors 120 Hz (FALLBACK when no live smooth cast / no W tracks): per hero hR / hL / head / root
                                (+ Charlie capUp, h from W's tracks if present), camera q / p / fov, tripod crystal centre, receiver 2
                                centre, lit, open5 (beam reaches receiver 2); + lens0, stackHit, tLit (engine log), housing
usage: .venv/bin/python tools/v2fx_data.py [../drop_oracle/fx_v2/fx.json]"""
import json, sys, os, re, math
import numpy as np
D = sys.argv[1] if len(sys.argv) > 1 else '../drop_oracle/fx_v2/fx.json'
OUT = 'data/v2fx'; os.makedirs(OUT, exist_ok=True)
J = json.load(open(D)); st = J['static']; S = J['samples']

def r6(a): return [round(float(x), 6) for x in a]
def rgeo(g):   # float32 attribute data rounded (positions are voxel multiples, colours 8-bit): ~4x smaller files
    o = dict(g)
    for k, a in g.items():
        if isinstance(a, dict) and 'data' in a: o[k] = dict(a, data=[round(x, 5) if isinstance(x, float) else x for x in a['data']])
    return o
# ---- rigs
rigs = {}
for name, R in st['rigs'].items():
    parts = []
    for p in R['parts']:
        q = {'name': p['name'], 'parent': p['parent'], 'p': r6(p['p'])}
        assert max(abs(x) for x in p['q'][:3]) < 1e-9 and all(abs(x - 1) < 1e-9 for x in p['s']), ('non-identity rest rot/scale', name, p['name'])
        if p['mesh']:
            m = {'geo': rgeo(p['mesh']['geo']), 'mat': p['mesh']['mat']}
            loc = p['mesh']['local']
            if max(abs(a - b) for a, b in zip(loc, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1])) > 1e-9: m['local'] = loc
            q['mesh'] = m
        else: q['mesh'] = None
        parts.append(q)
    assert max(abs(x) for x in R['rootP']) < 1e-9 and max(abs(x) for x in R['rootQ'][:3]) < 1e-9, ('rig root offset', name)
    rigs[name] = {'s': R['s'], 'seed': R['seed'], 'stance': R['stance'], 'parts': parts}
json.dump(rigs, open(f'{OUT}/rigs.json', 'w'), separators=(',', ':'))
# ---- glitch tree (Box3.setFromObject: the geometry's bounding box corners through matrixWorld)
T = st['tree']; P = np.array(T['geo']['position']['data']).reshape(-1, 3); M = np.array(T['m']).reshape(4, 4).T
lo, hi = P.min(0), P.max(0); C8 = np.array([[x, y, z, 1] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) @ M.T
blo, bhi = C8[:, :3].min(0), C8[:, :3].max(0); c = (blo + bhi) / 2
box = {'c': r6(c), 'r': max(4.0, min(bhi[0] - blo[0], bhi[2] - blo[2]) / 2), 'ymin': float(blo[1]), 'ymax': float(bhi[1])}
json.dump({'k': T['k'], 'geo': rgeo(T['geo']), 'm': T['m'], 'box': box}, open(f'{OUT}/glitch_tree.json', 'w'))
print('tree box', box)
# ---- anchors
tLit = None
for l in J.get('logs', []):
    m = re.search(r'receiver 2 lit ([0-9.]+)', l)
    if m: tLit = float(m.group(1))
ht = None
for p in ('../drop_oracle/world_v2a/hero_tracks.json',):
    if os.path.exists(p):
        h = json.load(open(p))
        if 'room' in h: ht = h
recvC = None; lens0 = None
out = []
for s in S:
    e = {'t': s['t']}
    for hero in ('jade', 'max'):
        if hero in s['H']: e[hero] = {k: s['H'][hero][k] for k in ('hR', 'hL', 'head', 'root')}
    ch = s['H'].get('charlieNH') or s['H'].get('charlie')
    if ch:
        e['charlie'] = {k: ch[k] for k in ('hR', 'hL', 'head', 'root')}
        cu = s['H'].get('charlie', {}).get('capUp')
        if cu is not None: e['charlie']['capUp'] = cu
        e['charlie']['nh'] = 'charlieNH' in s['H']
    if ht:
        i = min(len(ht['t']) - 1, max(0, round((s['t'] - ht['from']) * ht['hz'])))
        for hero in ('jade', 'charlie', 'max'):
            if hero in e: e[hero]['h'] = ht['heroes'][hero][i][3]
    e['camq'] = s['cam']['q']; e['camp'] = s['cam']['p']; e['camfov'] = s['cam']['fov']
    if s['t'] >= 101.0 - 1e-9:
        e['crys'] = s['crys']['tripod']['c']; e['recvC'] = s['crys']['recv']['c']; recvC = recvC or e['recvC']; lens0 = lens0 or s.get('lens')
        e['lit'] = bool(s['glows'][4]['v'])
        segs = s['beam0']['segs']; op = False
        if s['beam0']['v'] and len(segs) > 1 and segs[1]['c']:
            m = segs[1]['mc']; end = [m[12] + m[4] / 2, m[13] + m[5] / 2, m[14] + m[6] / 2]
            op = math.dist(end, e['recvC']) < 1.0
        e['open5'] = op
    out.append(e)
# stackHit (verse2_r5.js): lens0 + (recvC - lens0) * (STACK.c.x - STACK.w / 2 - lens0.x) / sd.x
sd = [recvC[i] - lens0[i] for i in range(3)]; k = (1046 - 11 - lens0[0]) / sd[0]; stackHit = [lens0[i] + sd[i] * k for i in range(3)]
A = {'t0': S[0]['t'], 'rate': J['rate'], 'lens0': lens0, 'stackHit': stackHit, 'tLit': tLit, 'housing': S[0].get('housing'), 'samples': out}
json.dump(A, open(f'{OUT}/anchors_engine.json', 'w'))
print('anchors', len(out), 'tLit', tLit, 'lens0', lens0, 'stackHit', stackHit, 'W tracks' if ht else 'no W tracks')
for n, R in rigs.items(): print(n, R['s'], len(R['parts']), 'parts', sum(1 for p in R['parts'] if p['mesh']), 'meshes')
