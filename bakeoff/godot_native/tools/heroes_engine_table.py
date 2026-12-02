#!/usr/bin/env python3
"""Engine hero table for builders/act3/heroes_src.gd (HEADLESS fallback hero source of the native fx behaviour).
Reads the engine's own pose recording bakeoff/qa/dumps/raw_<cfg>.json.gz (tools/dump_engine.mjs: 120 Hz matrixWorld of every figure
joint + Max's / Charlie's guitar frame, engine units u; cfg r15_v2 = the oracle export's query &walk=mix&phys=r15) and the hero
timemaps (bakeoff/common/anim/timemap_<hero>.json contacts = the gait's planted intervals; their starts = footfalls, shared by the engine and the Godot cast) and
writes data/heroes_engine_82_86.json:
  {rate, t0, n, heroes: {jade|max|charlie: {hips: [[x,y,z]...], hx: [[x,z]...] (pelvis +x axis = walking forward), hand_r, hand_l,
   head, strum (guitar_strum: holder.localToWorld(userData.strum), = turn.js beam origin), footfalls: [{t, foot}]}}  (null = absent)
  heroes_engine_table.py [--cfg r15_v2]"""
import json, gzip, os, sys, argparse
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--cfg', default='r15_v2'); a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.normpath(os.path.join(here, '../../..'))
D = json.load(gzip.open(os.path.join(root, 'bakeoff/qa/dumps/raw_%s.json.gz' % a.cfg)))
M = lambda e: np.array(e, float).reshape(4, 4).T
S = sorted(D['samples'], key=lambda s: s['t']); rate = D['rate']; t0 = S[0]['t']
H = {}
r4 = lambda v: [round(float(x), 4) for x in v]
for n in ['jade', 'max', 'charlie']:
    rec = {k: [] for k in ['hips', 'hx', 'hand_r', 'hand_l', 'head', 'strum']}
    for s in S:
        e = s['h'].get(n)
        if not e:
            for k in rec: rec[k].append(None)
            continue
        J = e['J']; L = M(J['legs'])
        rec['hips'].append(r4(L[:3, 3])); rec['hx'].append(r4(L[[0, 2], 0] / max(1e-9, np.hypot(L[0, 0], L[2, 0]))))
        rec['hand_r'].append(r4(M(J['handR'])[:3, 3])); rec['hand_l'].append(r4(M(J['handL'])[:3, 3])); rec['head'].append(r4(M(J['head'])[:3, 3]))
        g = e.get('gtr')
        if g and g.get('g47'):
            G = g['g47']; u = g['u']; p = M(g['frame']) @ np.array([G['pick'][0] * u, G['pick'][1] * u, (G['face'] + G['over']) * u, 1.0])
            rec['strum'].append(r4(p[:3]))
        else: rec['strum'].append(None)
    tm = json.load(open(os.path.join(root, 'bakeoff/common/anim/timemap_%s.json' % n)))
    # footfalls = contact starts (MotionTrack.footfalls() of the walk-mix view; includes Jade's 84.793 re-plant after the hop,
    # which beats_used lacks)
    C = tm['contacts']; ev = sorted([(c[0], 'L') for c in C['left']] + [(c[0], 'R') for c in C['right']])
    rec['footfalls'] = [{'t': float(t), 'foot': f} for t, f in ev]
    H[n] = rec
out = {'format': 'vibesong-heroes-engine-v1', 'source': 'bakeoff/qa/dumps/raw_%s.json.gz (%s) + timemaps beats_used' % (a.cfg, D.get('q')), 'units': 'engine u (44.375 u/m)',
       'rate': rate, 't0': t0, 'n': len(S), 'heroes': H}
dst = os.path.join(here, '..', 'data', 'heroes_engine_82_86.json'); json.dump(out, open(dst, 'w'), separators=(',', ':'))
print('wrote', os.path.normpath(dst), len(S), 'samples', {n: len(H[n]['footfalls']) for n in H})
