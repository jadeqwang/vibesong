#!/usr/bin/env python3
"""Particle-burst parity of the native fx behaviour (builders/act3/fx_bhv.gd -> tools/bhv_dump.gd --sub 1 -> out/bhv/<tag>_sub.json)
vs the oracle's world/bursts.json (props.js Burst instance matrices at every motion-blur sub-frame, rounded to 1e-3).
Per burst object and sub-frame: instance count match; instances matched in order (emitter order, then particle order: the
engine and the port emit identically) when the counts agree, else greedy nearest-neighbour; position error (matrix translation,
engine units u) + full-matrix error + colour error, broken down by the native emitter tag (landing, puff_<hero>, segment_dust,
tree_sparks, switch_sparks, hat_trail).
  bhv_burst_diff.py <tag> [--world ../godot_look/world] [--json out]"""
import json, os, argparse
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('tag'); ap.add_argument('--world', default='../godot_look/world'); ap.add_argument('--json'); a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
W = os.path.normpath(os.path.join(root, a.world))
D = json.load(open(os.path.join(root, 'out/bhv', a.tag + '_sub.json')))
BJ = json.load(open(os.path.join(W, 'bursts.json')))
man = json.load(open(os.path.join(W, 'manifest.json')))
id_of = D.get('id_of', {}); uu = {v: k for k, v in id_of.items()}
nt = np.array(D['t'], float)
res = {}
for nid in ['burst_burst', 'burst_sparks']:
    if nid not in uu or not any(s['uuid'] == uu[nid] for s in BJ['s'][0]): print(nid, 'not in this export'); continue   # (v2)
    u = uu[nid]; k = [i for i, s in enumerate(BJ['s'][0]) if s['uuid'] == u][0]
    R = {'steps': 0, 'count_bad': 0, 'count_bad_steps': [], 'v_bad': 0, 'pos_err': 0.0, 'mat_err': 0.0, 'col_err': 0.0, 'by_tag': {}, 'order_steps': 0, 'nn_steps': 0}
    for si, t in enumerate(BJ['t']):
        j = int(np.argmin(np.abs(nt - t)))
        if abs(nt[j] - t) > 1e-6: continue
        o = BJ['s'][si][k]; nat = D['frames'][j]['objs'].get(u, {}); ni = nat.get('inst', {'n': 0})
        R['steps'] += 1
        on, nn = int(o['n']), int(ni.get('n', 0))
        if int(bool(nat.get('v', False))) != int(o['v']): R['v_bad'] += 1
        if on != nn: R['count_bad'] += 1; R['count_bad_steps'].append([round(t, 5), on, nn])
        if not on or not nn: continue
        Mo = np.array(o['m'], float).reshape(on, 16); Mn = np.array(ni['m'], float).reshape(nn, 16)
        Co = np.array(o['c'], float).reshape(on, 3) if o.get('c') else None; Cn = np.array(ni['c'], float).reshape(nn, 3)
        tags = ni.get('tags', []); em = ni.get('e', [0] * nn)
        if on == nn: pairs = list(range(on)); R['order_steps'] += 1
        else:
            R['nn_steps'] += 1; used = set(); pairs = []
            for q in range(nn):
                d = np.linalg.norm(Mo[:, 12:15] - Mn[q, 12:15], axis=1)
                for x in used: d[x] = np.inf
                b = int(np.argmin(d)); used.add(b); pairs.append(b)
                if len(used) == on: break
        for q, p in enumerate(pairs):
            pe = float(np.linalg.norm(Mo[p, 12:15] - Mn[q, 12:15])); me = float(np.max(np.abs(Mo[p] - Mn[q])))
            ce = float(np.max(np.abs(Co[p] - Cn[q]))) if Co is not None else 0.0
            tg = tags[em[q]] if em and q < len(em) and em[q] < len(tags) else '?'
            B = R['by_tag'].setdefault(tg, {'n': 0, 'pos_err': 0.0, 'mat_err': 0.0})
            B['n'] += 1; B['pos_err'] = max(B['pos_err'], pe); B['mat_err'] = max(B['mat_err'], me)
            R['pos_err'] = max(R['pos_err'], pe); R['mat_err'] = max(R['mat_err'], me); R['col_err'] = max(R['col_err'], ce)
    res[nid] = R
    print(f"{nid} (oracle {man['objs'] and [i for i, x in enumerate(man['objs']) if x['uuid'] == u][0]}): {R['steps']} sub-frames, count mismatch {R['count_bad']}, "
          f"v mismatch {R['v_bad']}, max pos err {R['pos_err']:.4g} u, max matrix elem err {R['mat_err']:.4g}, max colour err {R['col_err']:.3g} "
          f"(in-order {R['order_steps']}, nearest-neighbour {R['nn_steps']})")
    for tg, B in sorted(R['by_tag'].items()): print(f"    {tg:16s} {B['n']:7d} instances  pos {B['pos_err']:.4g} u  matrix {B['mat_err']:.4g}")
    if R['count_bad_steps']: print('    count mismatches (t, oracle, native):', R['count_bad_steps'][:12], '...' if len(R['count_bad_steps']) > 12 else '')
if a.json: json.dump(res, open(a.json, 'w'), indent=1)
