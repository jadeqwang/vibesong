"""(v2fx) State parity: v2_fx_bhv.gd dump (tools/v2fx_test.gd) vs the engine dump bakeoff/drop_oracle/fx_v2/fx.json.
Per effect: visibility mismatches (count), worst matrix element error (engine units) / opacity / sprite size + position.
usage: .venv/bin/python tools/v2fx_diff.py out/v2fx/state.json [../drop_oracle/fx_v2/fx.json] [--t0 94.204 --t1 107.15]"""
import json, math, argparse
ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('eng', nargs='?', default='../drop_oracle/fx_v2/fx.json')
ap.add_argument('--t0', type=float, default=94.204); ap.add_argument('--t1', type=float, default=107.15)
a = ap.parse_args()
G = json.load(open(a.state))['samples']; EJ = json.load(open(a.eng)); E = {round(s['t'], 4): s for s in EJ['samples']}
rig_parts = {n: [p['name'] for p in R['parts'] if p['mesh']] for n, R in EJ['static']['rigs'].items()}
R = {}
def acc(name, vbad, merr=0.0, oerr=0.0, t=None):
    r = R.setdefault(name, {'n': 0, 'vbad': 0, 'm': 0.0, 'o': 0.0, 'tm': None, 'tv': []})
    r['n'] += 1; r['vbad'] += vbad
    if vbad and len(r['tv']) < 4: r['tv'].append(round(t, 4))
    if merr > r['m']: r['m'] = merr; r['tm'] = round(t, 4)
    r['o'] = max(r['o'], oerr)
def mdiff(x, y): return max(abs(p - q) for p, q in zip(x, y))
for g in G:
    t = g['t']
    if t < a.t0 - 1e-6 or t > a.t1 + 1e-6: continue
    e = E.get(round(t, 4))
    if e is None: continue
    O = g['objs']
    gv = lambda id: bool(O.get(id, {}).get('v', False)); gm = lambda id: O.get(id, {}).get('m'); gmat = lambda id: O.get(id, {}).get('mat', {})
    def mat_cmp(name, id, ev, em):
        acc(name, int(ev != gv(id)), mdiff(em, gm(id)) if ev and gv(id) else 0, 0, t)
    for k in range(2):
        for part, key in (('core', 'c'), ('glow', 'g')):
            id = f'dropfx_beam_seg{k}_{part}'; segs = e['beam0']['segs']
            ev = e['beam0']['v'] and k < len(segs) and segs[k][key]
            mat_cmp(f'beam_{part}', id, ev, segs[k]['m' + key] if ev else None)
    def sprite(name, id, ev, p, s, o):
        if ev and gv(id):
            m = gm(id); pe = max(abs(m[12] - p[0]), abs(m[13] - p[1]), abs(m[14] - p[2])); se = abs(math.hypot(m[0], m[1], m[2]) - s)
            acc(name, 0, max(pe, se), abs(gmat(id).get('opacity', 1) - o), t)
        else: acc(name, int(bool(ev) != gv(id)), t=t)
    for k in range(8):
        ee = e['glows'][k]; sprite(f'glow{k}', f'dropfx_glow{k}', ee['v'], ee['p'], ee['s'], ee['o'])
    rc = e['crys']['recv']; sprite('cglow_recv', 'v2fx_cglow_recv', rc['gv'], rc['gp'], rc['gs'], rc['go'])
    id = 'roomb_recv_pulse'
    acc('recv_ring', int(rc['rv'] != gv(id)), mdiff(rc['rm'], gm(id)) if rc['rv'] and gv(id) else 0, abs(rc['ro'] - gmat(id).get('opacity', 0)) if rc['rv'] and gv(id) else 0, t)
    mat_cmp('cap', 'dropfx_cap', e['cap']['v'], e['cap']['m'])
    mat_cmp('cap2', 'v2fx_cap2', e['cap2']['v'], e['cap2']['m'])
    for bug, pre in (('ladybug', 'v2fx_lb_'), ('beetle', 'v2fx_bt_'), ('moth', 'v2fx_mo_'), ('firefly', 'dropfx_ff_')):
        b = e['bugs'][bug]
        for n in rig_parts[bug]: mat_cmp(bug, pre + n, b['v'], b['J'][n] if b['v'] else None)
    gl = e['glitch']; id = 'v2fx_glitch'
    acc('glitch', int(gl['v'] != gv(id)), max(mdiff(gl['c'], gmat(id).get('uC', [0, 0, 0])), abs(gl['r'] - gmat(id).get('uR', 0))) if gl['v'] and gv(id) else 0, 0, t)
    if gl['v'] and gv(id): acc('glitch_m', 0, mdiff(EJ['static']['tree']['m'], gm(id)), 0, t)
    c = g.get('cross', {}); ce = e['cross']
    if c.get('on'):
        acc('cross', 0, max(abs(c['x'] - ce['g'][0]), abs(c['y'] - ce['g'][1]), abs(c['ring_scale'] - ce['rs'][1])), max(abs(c['ring_op'] - ce['ro']), abs(c['dot_op'] - ce['dop'])), t)
print(f'{"effect":12s} {"states":>7s} {"v_bad":>6s} {"max err (u)":>12s} {"opacity":>8s}  worst t / first bad-vis t')
for k, r in R.items():
    print(f'{k:12s} {r["n"]:7d} {r["vbad"]:6d} {r["m"]:12.2e} {r["o"]:8.1e}  {r["tm"]} {r["tv"]}')
