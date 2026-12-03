"""(dropfx) State parity: drop_fx_bhv.gd dump (tools/dropfx_test.gd) vs the engine dump bakeoff/drop_oracle/fx_a2/fx.json.
Per effect: visibility mismatches (count), worst matrix element error (u) / opacity / sprite size + position error over all samples.
usage: .venv/bin/python tools/dropfx_diff.py out/dropfx/state.json [../drop_oracle/fx_a2/fx.json] [--t0 88.05 --t1 93.0] [--rate 120]"""
import json, sys, math, argparse
ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('eng', nargs='?', default='../drop_oracle/fx_a2/fx.json')
ap.add_argument('--t0', type=float, default=88.05); ap.add_argument('--t1', type=float, default=93.0); ap.add_argument('--worst', type=int, default=0)
a = ap.parse_args()
G = json.load(open(a.state))['samples']; E = {round(s['t'], 4): s for s in json.load(open(a.eng))['samples']}
R = {}
def acc(name, vbad, merr=0.0, oerr=0.0, t=None, extra=None):
    r = R.setdefault(name, {'n': 0, 'vbad': 0, 'm': 0.0, 'o': 0.0, 'tm': None, 'tv': []})
    r['n'] += 1; r['vbad'] += vbad
    if vbad and len(r['tv']) < 6: r['tv'].append(t)
    if merr > r['m']: r['m'] = merr; r['tm'] = t
    r['o'] = max(r['o'], oerr)
def mdiff(a, b): return max(abs(x - y) for x, y in zip(a, b))
for g in G:
    t = g['t']
    if t < a.t0 - 1e-6 or t > a.t1 + 1e-6: continue
    e = E.get(round(t, 4))
    if e is None: continue
    O = g['objs']
    def gv(id): return bool(O.get(id, {}).get('v', False))
    def gm(id): return O.get(id, {}).get('m')
    def go(id): return O.get(id, {}).get('mat', {}).get('opacity')
    # beam segments
    for k in range(2):
        for part, key in (('core', 'c'), ('glow', 'g')):
            id = f'dropfx_beam_seg{k}_{part}'
            ev = e['beam0']['v'] and k < len(e['beam0']['segs']) and e['beam0']['segs'][k][key]
            vb = int(ev != gv(id)); acc(f'beam_{part}', vb, mdiff(e['beam0']['segs'][k]['m' + key], gm(id)) if ev and gv(id) else 0, 0, t)
    # glow sprites (position = matrix translation, size = column 0 length)
    for k in range(8):
        id = f'dropfx_glow{k}'; ee = e['glows'][k]; vb = int(ee['v'] != gv(id))
        if ee['v'] and gv(id):
            m = gm(id); pe = max(abs(m[12] - ee['p'][0]), abs(m[13] - ee['p'][1]), abs(m[14] - ee['p'][2])); se = abs(math.hypot(m[0], m[1], m[2]) - ee['s'])
            acc(f'glow{k}', 0, max(pe, se), abs(go(id) - ee['o']), t)
        else: acc(f'glow{k}', vb, t=t)
    for k, w in enumerate(('strut', 'recv')):
        id = f'dropfx_cglow_{w}'; ee = e['cglows'][k]; vb = int(ee['v'] != gv(id))
        if ee['v'] and gv(id):
            m = gm(id); pe = max(abs(m[12] - ee['p'][0]), abs(m[13] - ee['p'][1]), abs(m[14] - ee['p'][2])); se = abs(math.hypot(m[0], m[1], m[2]) - ee['s'])
            acc(f'cglow_{w}', 0, max(pe, se), abs(go(id) - ee['o']), t)
        else: acc(f'cglow_{w}', vb, t=t)
    for k in range(14):
        id = f'rooma_cable{k}'; ev = e['cable']['v']; acc('cable', int(ev != gv(id)), mdiff(e['cable']['m'][k], gm(id)) if ev and gv(id) else 0, 0, t)
    for k in range(4):
        id = f'rooma_string{k}'; ev = e['strings'][k]['v']; acc('strings', int(ev != gv(id)), mdiff(e['strings'][k]['m'], gm(id)) if ev and gv(id) else 0, 0, t)
    for n in ('cap', 'canopy'):
        id = 'dropfx_' + n; ev = e[n]['v']; acc(n, int(ev != gv(id)), mdiff(e[n]['m'], gm(id)) if ev and gv(id) else 0, 0, t)
    for n, M in e['ff']['J'].items():
        id = 'dropfx_ff_' + n
        if id not in O: continue
        ev = e['ff']['v']; acc('firefly', int(ev != gv(id)), mdiff(M, gm(id)) if ev and gv(id) else 0, 0, t)
    if e['fx45']:
        for k, r in enumerate(e['fx45']['rings']):
            id = f'rooma_fx45_ring{k}'; acc('fx45_rings', int(r['v'] != gv(id)), mdiff(r['m'], gm(id)) if r['v'] and gv(id) else 0, abs(r['o'] - go(id)) if r['v'] and gv(id) else 0, t)
        for k, r in enumerate(e['fx45']['hot']):
            id = f'rooma_fx45_hot{k}'; acc('fx45_hot', int(r['v'] != gv(id)), mdiff(r['m'], gm(id)) if r['v'] and gv(id) else 0, abs(r['o'] - go(id)) if r['v'] and gv(id) else 0, t)
print(f'{"effect":12s} {"states":>7s} {"v_bad":>6s} {"max err (u)":>12s} {"opacity":>8s}  worst t / first bad-vis t')
for k, r in R.items():
    print(f'{k:12s} {r["n"]:7d} {r["vbad"]:6d} {r["m"]:12.2e} {r["o"]:8.1e}  {r["tm"]} {r["tv"]}')
