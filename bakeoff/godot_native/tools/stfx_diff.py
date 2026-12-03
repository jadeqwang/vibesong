"""(stfx) State parity: stage_fx_bhv.gd dump (tools/stfx_test.gd) vs the engine dump bakeoff/drop_oracle/fx_st/fx.json (tools/dump_fx_st.mjs).
Per effect: visibility mismatches, worst matrix element error (engine units), opacity / colour error; bugs: per-part matrix (whichever
of the normal / glitch id is shown), glitch-class mismatches (engine mesh material '.' / 'g' vs the id shown), emissive; spots; checker.
usage: .venv/bin/python tools/stfx_diff.py out/st_fx/state.json [../drop_oracle/fx_st/fx.json]"""
import json, sys
G = json.load(open(sys.argv[1]))['samples']; EJ = json.load(open(sys.argv[2] if len(sys.argv) > 2 else '../drop_oracle/fx_st/fx.json'))
E = {round(s['t'], 4): s for s in EJ['samples'] if 'bugs' in s}
RIG = EJ['static']['rigs']; BK = {'ladybug': 'lb', 'beetle': 'bt', 'moth': 'mo', 'caterpillar': 'cp', 'firefly': 'ff'}
R = {}
def acc(name, vbad, merr=0.0, oerr=0.0, t=None):
    r = R.setdefault(name, {'n': 0, 'vbad': 0, 'm': 0.0, 'o': 0.0, 'tm': None, 'tv': []})
    r['n'] += 1; r['vbad'] += vbad
    if vbad and len(r['tv']) < 4: r['tv'].append(round(t, 4))
    if merr > r['m']: r['m'] = merr; r['tm'] = round(t, 4)
    r['o'] = max(r['o'], oerr)
def md(x, y): return max(abs(p - q) for p, q in zip(x, y))
nsamp = 0
for g in G:
    t = g['t']; e = E.get(round(t, 4))
    if e is None: continue
    nsamp += 1; O = g['objs']
    gv = lambda id: bool(O.get(id, {}).get('v', False)); gm = lambda id: O.get(id, {}).get('m'); gmat = lambda id: O.get(id, {}).get('mat', {})
    for b, pre in BK.items():
        eb = e['bugs'][b]; parts = [p for p in RIG[b]['parts'] if p['mesh']]
        for p in parts:
            n = p['name']; mi = p['mesh']['mi']; idn = f'stfx_{pre}_{n}'; idg = idn + '_g'
            ev = eb['v'] and eb['mv'][mi] == '1'; nv = gv(idn) or gv(idg)
            if ev != nv: acc(b, 1, t=t); continue
            if not ev: acc(b, 0, t=t); continue
            eg = eb['mc'][mi] == 'g'; ng = gv(idg)
            acc(b + '_glitch', int(eg != ng), t=t)
            acc(b, 0, md(eb['J'][n], gm(idg if ng else idn)), 0, t)
            if not ng and p['mat'] == 'glow' and eb['emi']['tail'] is not None:
                em = gmat(idn).get('emissive'); 
                if em: acc(b + '_emi', 0, 0, abs(em[0] - eb['emi']['tail']), t)
            if not ng and p['mat'] == 'flash' and eb['emi']['spotsL'] is not None:
                em = gmat(idn).get('emissive', [0, 0, 0]); acc(b + '_emi', 0, 0, abs(em[0] - 2.2 * 0 - eb['emi']['spotsL']), t)
    # checker = battle_fx child 0
    ec = next((f for f in e['fx'] if f['i'] == 0), None)
    acc('checker', int((ec is not None) != gv('stfx_checker')), md(ec['m'], gm('stfx_checker')) if ec and gv('stfx_checker') else 0,
        abs(ec['o'] - gmat('stfx_checker').get('opacity', 1)) if ec and gv('stfx_checker') else 0, t)
    for i in range(3):
        er = next((f for f in e['fx'] if f['i'] == 12 + i), None); id = f'stfx_ring{i}'
        acc(f'ring{i}', int((er is not None) != gv(id)), md(er['m'], gm(id)) if er and gv(id) else 0, abs(er['o'] - gmat(id).get('opacity', 1)) if er and gv(id) else 0, t)
    others = [f['i'] for f in e['fx'] if f['i'] not in (0, 12, 13, 14)]
    if others: acc('fx_other_visible', 1, t=t)
    for i, sp in enumerate(e['spots']):
        for kind, v, m, c, o in (('cone', sp['cv'], sp['cm'], sp['cc'], sp['co']), ('pool', sp['pv'], sp['pm'], sp['pc'], sp['po'])):
            id = f'stfx_{kind}{i}'; vis = v and o > 0
            if vis != gv(id): acc(f'{kind}{i}', 1, t=t); continue
            if vis: acc(f'{kind}{i}', 0, md(m, gm(id)), max(abs(o - gmat(id).get('opacity', 1)), md(c, gmat(id).get('color', [0, 0, 0]))), t)
    for k, v in e['counts'].items():
        if v: acc('count_' + k, 1, t=t)
print(f'{nsamp} samples')
print(f'{"effect":20s} {"states":>7s} {"v_bad":>6s} {"max err (u)":>12s} {"op/col":>8s}  worst t / first bad t')
for k, r in R.items(): print(f'{k:20s} {r["n"]:7d} {r["vbad"]:6d} {r["m"]:12.2e} {r["o"]:8.1e}  {r["tm"]} {r["tv"]}')
