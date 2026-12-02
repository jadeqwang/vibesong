# frames.json (diffs) -> per-object timelines for the Godot loader: world/tracks.json
#   { t: [150 times], objs: { uuid: { v: [0/1 x150] | 1, m: [[16] x150] (only if it moves), mat: [ {uniforms} x150 ] (only if it changes) } },
#     glob: [ per-frame globals ], lights: { uuid: { m: [...], l: [...] } } }
import json, sys
W = sys.argv[1]; m = json.load(open(W + '/manifest.json')); fr = json.load(open(W + '/frames.json'))
import os; TMIN = float(os.environ.get('TMIN', '-1e9')); TMAX = float(os.environ.get('TMAX', '86.38'))
frames = [f for f in fr['frames'] if TMIN <= f['t'] < TMAX]
base = fr['base']['st']; ids = set(o['uuid'] for o in m['objs'] if o.get('use'))
tl = {}
for f in frames:
    # frames.json diffs are against the BASE snapshot (not the previous frame): state = base + this frame's diff
    cur = {u: dict(r) for u, r in base.items()}
    for u, x in f['d'].items():
        cur.setdefault(u, {}).update(x)
    for u, r in cur.items():
        if u not in ids and 'l' not in r: continue
        tl.setdefault(u, []).append(r.copy())
out = {'t': [f['t'] for f in frames], 'objs': {}, 'glob': [f['glob'] for f in frames], 'lights': {}}
F = len(frames)
for u, seq in tl.items():
    seq = ([{'v': 0}] * (F - len(seq))) + seq   # created late: invisible before
    rec = {}
    vs = [s.get('v', 0) for s in seq]; rec['v'] = vs if len(set(vs)) > 1 else vs[0]
    ms = [s.get('m') for s in seq]
    if len(set(x for x in ms if x)) > 1: rec['m'] = [[float(q) for q in x.split(',')] if x else None for x in ms]
    elif ms[-1]: rec['m0'] = [float(q) for q in ms[-1].split(',')]
    mats = [s.get('mat') for s in seq]
    if len(set(json.dumps(x) for x in mats)) > 1: rec['mat'] = [[json.loads(q) for q in x] if x else None for x in mats]
    elif mats[-1]: rec['mat0'] = [json.loads(q) for q in mats[-1]]
    avs = [s.get('av') for s in seq]
    if len(set(x for x in avs if x)) > 1: rec['av_changes'] = True
    if 'l' in seq[-1]:
        ls = [s.get('l') for s in seq]; out['lights'][u] = {'l': [json.loads(x) for x in ls], 'm': [[float(q) for q in x.split(',')] if x else None for x in ms], 'v': vs}
        continue
    out['objs'][u] = rec
json.dump(out, open(W + '/tracks.json', 'w'))
nv = sum(1 for r in out['objs'].values() if isinstance(r['v'], list)); nm = sum(1 for r in out['objs'].values() if 'm' in r); nmat = sum(1 for r in out['objs'].values() if 'mat' in r); nav = [u for u, r in out['objs'].items() if r.get('av_changes')]
print('frames', F, 'objs', len(out['objs']), 'vis-anim', nv, 'moving', nm, 'mat-anim', nmat, 'attr-anim', len(nav), 'lights', len(out['lights']))
byu = {o['uuid']: o for o in m['objs']}
for u in nav: print('  attr-anim', byu[u]['path'], byu[u]['nv'], byu[u]['matrix'][12:15])
for u, r in out['objs'].items():
    if isinstance(r['v'], list): o = byu[u]; print('  vis', o['path'][:30], o['nv'], [round(x) for x in o['matrix'][12:15]], ''.join(str(x) for x in r['v'][::5]))
