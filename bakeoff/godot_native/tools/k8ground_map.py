# k8ground (k08b ground layer) oracle map + geometry parity: native dump (tools/build_world.gd --groups k8ground --dump <d>)
# vs the drop export (bakeoff/drop_oracle/world: k08b_ground/<layer>/Mesh InstancedMeshes, instances culled to the export
# cameras = inst.keep). The export holds the subset of chunk meshes that were ever visible, in the engine's creation order;
# native objects are in the same order, so each export record is aligned to the next native object of the same layer whose
# variant geometry + full instance list match (signature: nv, total instance count, kept instance matrices).
# Writes builders/act3/k8ground_oracle.json {native id: [drop manifest index, its uuid]} (read by k8ground_w.gd -> oracle_drop) unless --no-write.
# usage: .venv/bin/python tools/k8ground_map.py out/geo/k8g [--world ../drop_oracle/world] [--no-write] [--json out.json]
import json, sys, collections, numpy as np
args = sys.argv[1:]; dump = args[0]
W = args[args.index('--world') + 1] if '--world' in args else '../drop_oracle/world'
man = json.load(open(W + '/manifest.json'))
D = json.load(open(dump + '.json')); B = np.fromfile(dump + '.bin', dtype=np.uint8)
def sec(o, k, dt=np.float32, n=None):
    if k not in o['sec']: return None
    a, b = o['sec'][k]; r = np.frombuffer(B[a:a + b].tobytes(), dtype=dt)
    return r.reshape(-1, n) if n else r
def oattr(O, ob, name, n):
    a = O['attrs'][name]; cnt = O['nv']; return np.frombuffer(ob[a['off']:a['off'] + 4 * a['n'] * cnt].tobytes(), dtype=np.float32).reshape(cnt, a['n'])[:, :n]
nat = collections.defaultdict(list)
for o in D['objs']:
    if o['id'].startswith('k8g_'): nat[o['k8']['layer']].append(o)
exp = collections.defaultdict(list)
for i, O in enumerate(man['objs']):
    if O['path'].startswith('k08b_ground/') and 'inst' in O: exp[O['path'].split('/')[1]].append(i)   # (a2) k08b_ground/Mesh = the sunbeam cone (not a chunk)
# tie-break for records with no kept instance (n == 0: nothing to compare but the variant + count): the per-frame visibility
# track must equal the k08b chunk rule (k8ground_bhv.gd chunk_visible) at the engine's rendered cameras (frames.json 'final')
TR = json.load(open(W + '/tracks.json')); FR = json.load(open(W + '/frames.json'))
CAMS = {round(x['t'], 4): x['cam']['p'] for c in FR['calls'] for x in c['log'] if x['k'] == 'final'}
CAMS = [CAMS.get(round(t, 4)) for t in TR['t']]   # (a2) None = no 3D pass that frame (world_a2: the dance video insert from 93.0)
def rule(k8, p):
    import math
    d = math.hypot(k8['cx'] - p[0], k8['cz'] - p[2]) - k8['chunk'] * 0.72; dd = math.hypot(max(0.0, d), abs(p[1]) * 0.5)
    return int(dd < k8['far'] and (k8['near'] <= 0 or dd >= k8['near'] - k8['chunk']))
def vis_ok(o, O):
    v = TR['objs'][O['uuid']].get('v', 1); v = v if isinstance(v, list) else [v] * len(CAMS)
    return all(rule(o['k8'], p) == int(x) for p, x in zip(CAMS, v) if p is not None)
omap = {}; rows = []; ok_all = True
for layer in sorted(set(nat) | set(exp)):
    N = nat[layer]; E = exp[layer]; j = 0
    st = dict(layer=layer, native=len(N), exported=len(E), matched=0, unmatched_export=0, pos=0.0, nrm=0.0, col=0.0, inst=0.0, ntri_bad=0, mat_bad=0)
    gcache = {}
    for k in E:
        O = man['objs'][k]; ob = np.fromfile(W + '/' + O['bin'], dtype=np.uint8); inst = O['inst']
        n = inst['n']; keep = inst.get('keep') or list(range(n))
        OM = np.frombuffer(ob[inst['off']:inst['off'] + 64 * n].tobytes(), dtype=np.float32).reshape(n, 16)
        found = None
        while j < len(N):
            o = N[j]; j += 1
            xf = sec(o, 'inst_xf', n=16)
            if len(xf) != inst['total'] or len(sec(o, 'pos', n=3)) != O['ntri0'] * 3: continue
            if (vis_ok(o, O) if n == 0 else np.abs(OM - xf[keep]).max() < 1e-3) and np.abs(oattr(O, ob, 'position', 3) - sec(o, 'pos', n=3)).max() < 1e-3: found = o; break
        if found is None: st['unmatched_export'] += 1; continue
        o = found; omap[o['id']] = [k, O['uuid']]; st['matched'] += 1
        if n: st['inst'] = max(st['inst'], float(np.abs(OM - sec(o, 'inst_xf', n=16)[keep]).max()))
        else: st['zero_kept'] = st.get('zero_kept', 0) + 1
        pos = sec(o, 'pos', n=3); nrm = sec(o, 'nrm', n=3); col = sec(o, 'col', n=3)
        if len(pos) != O['nv']: st['ntri_bad'] += 1; continue
        st['pos'] = max(st['pos'], float(np.abs(oattr(O, ob, 'position', 3) - pos).max()))
        st['nrm'] = max(st['nrm'], float(np.abs(oattr(O, ob, 'normal', 3) - nrm).max()))
        st['col'] = max(st['col'], float(np.abs(oattr(O, ob, 'color', 3) - col).max()))
        M = man['mats'][O['mats'][0]]; m = o['mat']
        if (M['key'].split('|', 1)[1] != m['key'].split('|', 1)[1] or M.get('k8kind') != m.get('k8kind') or abs(M['roughness'] - m['roughness']) > 1e-6
                or M['vertexColors'] != m['vertexColors'] or np.abs(np.array(M['paint']['uPlaster']) - np.array(m['paint']['uPlaster'])).max() > 1e-6
                or M['paint']['uNoPaint'] != m['paint']['uNoPaint']): st['mat_bad'] += 1
    st['ok'] = st['unmatched_export'] == 0 and st['pos'] < 1e-6 and st['nrm'] < 1e-6 and st['col'] < 1e-6 and st['inst'] < 1e-6 and st['ntri_bad'] == 0 and st['mat_bad'] == 0
    ok_all &= st['ok']; rows.append(st); print(json.dumps(st))
print('ALL OK' if ok_all else 'DIFFERENCES FOUND', '| mapped', len(omap), 'of', sum(len(v) for v in exp.values()), 'exported chunk meshes;', sum(len(v) for v in nat.values()), 'native')
if '--no-write' not in args:
    json.dump(dict(sorted(omap.items())), open('builders/act3/k8ground_oracle.json', 'w'), indent=0); print('wrote builders/act3/k8ground_oracle.json')
if '--map' in args: json.dump(dict(sorted(omap.items())), open(args[args.index('--map') + 1], 'w'), indent=0)   # (a2) the map for another export (native_main --native_map)
if '--json' in args: json.dump(rows, open(args[args.index('--json') + 1], 'w'), indent=1)
