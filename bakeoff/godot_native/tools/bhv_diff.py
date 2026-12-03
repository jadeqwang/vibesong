#!/usr/bin/env python3
"""State parity of the native act-3 behaviour (tools/bhv_dump.gd -> out/bhv/<tag>.json) vs the oracle recording
(world/tracks.json objects + maps.json texture swaps), frame by frame (30 fps, 150 frames 81.40-86.37).
  bhv_diff.py <tag> [--world ../godot_look/world] [--json out/bhv/<tag>_diff.json] [--all]
Per object and channel: v = frames whose visibility differs; m = max |matrix element diff| (translation in engine units u,
44.375 u = 1 m) over VISIBLE frames; mat = max |uniform diff| per key over visible frames; map = frames whose texture differs
(native texture keys are matched to the oracle's texture uuids by order of first use). DYNAMIC = an object whose oracle track
changes within the window; 'covered' = the native behaviour writes that channel for it."""
import json, sys, os, argparse
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('tag'); ap.add_argument('--world', default='../godot_look/world'); ap.add_argument('--json'); ap.add_argument('--all', action='store_true'); ap.add_argument('--tmax', type=float, default=1e9)   # (a2) world_a2: no 3D frames from 93.0
a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
W = os.path.normpath(os.path.join(root, a.world))
D = json.load(open(os.path.join(root, 'out/bhv', a.tag + '.json')))
T = json.load(open(os.path.join(W, 'tracks.json'))); M = json.load(open(os.path.join(W, 'maps.json')))
man = json.load(open(os.path.join(W, 'manifest.json'))); idx = {o['uuid']: i for i, o in enumerate(man['objs'])}
id_of = D.get('id_of', {})
N = len(T['t']); assert len(D['frames']) == N, 'dump must be at the tracks frame times (no --sub)'
N = sum(1 for t in T['t'] if t <= a.tmax)

def ch_dyn(tr):
    out = []
    if isinstance(tr.get('v'), list) and len(set(tr['v'])) > 1: out.append('v')
    if 'm' in tr and any(x != tr['m'][0] for x in tr['m']): out.append('m')
    if 'mat' in tr and any(x != tr['mat'][0] for x in tr['mat']): out.append('mat')
    return out

def orc(tr, k, f):
    if k == 'v': v = tr.get('v', 1); return int(v[f]) if isinstance(v, list) else int(v)
    if k == 'm': return tr['m'][f] if 'm' in tr else tr.get('m0')
    if k == 'mat': return (tr['mat'][f][0] if tr['mat'][f] else None) if 'mat' in tr else (tr['mat0'][0] if tr.get('mat0') else None)

rows = []; texmap = {}
for u, tr in T['objs'].items():
    dyn = ch_dyn(tr); dynmap = u in M['objs']
    nat = [fr['objs'].get(u) for fr in D['frames'][:N]]
    wrote = set(k for x in nat if x for k in x)
    if not dyn and not dynmap and not wrote and not a.all: continue
    r = {'uuid': u, 'k': idx[u], 'id': id_of.get(u, ''), 'dyn': dyn + (['map'] if dynmap else []), 'covered': sorted(wrote)}
    if 'v' in wrote:
        r['v_bad'] = sum(1 for f in range(N) if nat[f] and 'v' in nat[f] and int(bool(nat[f]['v'])) != orc(tr, 'v', f))
    if 'm' in wrote:
        e = 0.0
        for f in range(N):
            if not nat[f] or 'm' not in nat[f] or orc(tr, 'v', f) != 1: continue
            o = orc(tr, 'm', f)
            if o is None: continue
            e = max(e, float(np.max(np.abs(np.array(nat[f]['m'], float) - np.array(o, float)))))
        r['m_err'] = e
    if 'mat' in wrote:
        es = {}
        for f in range(N):
            if not nat[f] or 'mat' not in nat[f] or orc(tr, 'v', f) != 1: continue
            o = orc(tr, 'mat', f) or {}
            for kk, vv in nat[f]['mat'].items():
                if kk not in o: es.setdefault(kk, None); continue
                d = float(np.max(np.abs(np.array(vv, float).ravel() - np.array(o[kk], float).ravel())))
                es[kk] = max(es.get(kk) or 0.0, d)
        r['mat_err'] = es
    if 'map' in wrote and dynmap:
        seq = M['objs'][u]; bad = 0
        for f in range(N):
            if not nat[f] or 'map' not in nat[f]: continue
            nk = nat[f]['map']; ok = seq[f]
            if nk not in texmap and ok not in texmap.values(): texmap[nk] = ok
            if texmap.get(nk) != ok: bad += 1
        r['map_bad'] = bad
    rows.append(r)

dyn_rows = [r for r in rows if r['dyn']]
cov = [r for r in dyn_rows if all((c in r['covered']) for c in r['dyn'])]
print(f"dynamic oracle objects: {len(dyn_rows)}; fully covered by native behaviour: {len(cov)}; partly: {sum(1 for r in dyn_rows if r['covered'] and r not in cov)}")
worst = {'v_bad': 0, 'm_err': 0.0, 'map_bad': 0, 'mat_err': 0.0}
for r in rows:
    flag = ''
    if r.get('v_bad'): flag += f" v_bad={r['v_bad']}"; worst['v_bad'] += r['v_bad']
    if 'm_err' in r: flag += f" m_err={r['m_err']:.4g}"; worst['m_err'] = max(worst['m_err'], r['m_err'])
    if r.get('map_bad') is not None: flag += f" map_bad={r['map_bad']}"; worst['map_bad'] += r['map_bad']
    if r.get('mat_err'):
        me = {k: v for k, v in r['mat_err'].items()}
        flag += ' mat=' + ','.join(f"{k}:{'n/a' if v is None else format(v, '.3g')}" for k, v in me.items())
        worst['mat_err'] = max([worst['mat_err']] + [v for v in me.values() if v is not None])
    print(f"  {r['k']:5d} {r['id'][:28]:28s} dyn={','.join(r['dyn']) or '-':10s} cov={','.join(r['covered']) or '-':12s}{flag}")
print('WORST', json.dumps(worst))
if a.json: json.dump({'rows': rows, 'worst': worst, 'n_dyn': len(dyn_rows), 'n_cov': len(cov)}, open(a.json, 'w'), indent=1)
