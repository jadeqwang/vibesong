"""(dropfx) Map the drop FX native objects (dropfx_* + rooma_fx45_*) onto a drop oracle export (e.g. bakeoff/drop_oracle/world_a2), so
native_main replaces the export's own copies (--native_map <W's map>,<this map>). Matching by STATE: every candidate export object
(prebattle/* minus the r10 heroes, same kind) is scored against drop_fx_bhv's engine-anchor state (tools/dropfx_test.gd) at the export's
frame times: visibility agreement + matrix error where both are visible; greedy unique assignment, best first. Objects never visible
in either (e.g. the hidden rehit ring copies) fall back to signature order.
usage: .venv/bin/python tools/dropfx_map.py ../drop_oracle/world_a2 out/dropfx/state.json out/native_map_a2_fx.json"""
import json, sys
W, ST, OUT = sys.argv[1:4]
man = json.load(open(W + '/manifest.json')); T = json.load(open(W + '/tracks.json'))
G = {round(s['t'], 3): s['objs'] for s in json.load(open(ST))['samples']}
ts = [round(t, 3) for t in T['t']]
ids = sorted({k for s in G.values() for k in s if k.startswith('dropfx_') or k.startswith('rooma_fx45_')})
cands = [j for j, O in enumerate(man['objs']) if O['path'].startswith('prebattle') and '/r10_' not in O['path'] and 'carved_' not in O['path']]
def tr_at(tr, i):
    v = tr.get('v', 1); v = v[i] if isinstance(v, list) else v
    m = tr['m'][i] if 'm' in tr and tr['m'][i] is not None else tr.get('m0')
    return int(v) == 1, m
scores = []
for j in cands:
    tr = T['objs'].get(man['objs'][j]['uuid'], {})
    for nid in ids:
        vb = 0; err = 0.0; nboth = 0
        for i, t in enumerate(ts):
            g = G.get(t)
            if g is None: continue
            gv = bool(g.get(nid, {}).get('v', False)); ev, em = tr_at(tr, i)
            if gv != ev: vb += 1
            elif gv and em is not None:
                gm = g[nid]['m']; err = max(err, max(abs(a - b) for a, b in zip(gm, em))); nboth += 1
        if nboth: scores.append((vb, err, nid, j))
scores.sort()
res, used = {}, set()
for vb, err, nid, j in scores:
    if nid in res or j in used or vb > 2 or err > 2.0: continue
    res[nid] = [j, man['objs'][j]['uuid'], vb, round(err, 6)]; used.add(j)
# never-visible ones: same signature (path, ntri0, material type) as their mapped siblings, in export order
for pre in ['rooma_fx45_ring', 'rooma_fx45_hot', 'dropfx_beam_seg', 'dropfx_glow']:
    sib = [n for n in ids if n.startswith(pre)]; got = [res[n][0] for n in sib if n in res]
    if not got or len(got) == len(sib): continue
    O0 = man['objs'][got[0]]
    pool = [j for j in cands if j not in used and man['objs'][j]['path'] == O0['path'] and man['objs'][j]['ntri0'] == O0['ntri0'] and man['objs'][j]['mats'][0] == O0['mats'][0]]
    for n in sib:
        if n not in res and pool: j = pool.pop(0); res[n] = [j, man['objs'][j]['uuid'], -1, None]; used.add(j)
json.dump({k: v[:2] for k, v in res.items()}, open(OUT, 'w'), indent=0)
print('mapped', len(res), 'of', len(ids))
for n in ids: print(' ', n, res.get(n, 'UNMAPPED')[0:1] if n in res else 'UNMAPPED', res[n][2:] if n in res else '')
