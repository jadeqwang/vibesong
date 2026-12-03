# (v2) native-object map + geometry / material parity for the verse-2 builders (room2_w.gd, roomb_w.gd; engine/checkpoints/
# native_verse2_world.md) against a verse-2 oracle export (bakeoff/drop_oracle/world_v2a or _v2b). Each native object is matched to the
# export record with the same kind + original triangle count whose OBJECT-LOCAL geometry matches (every oracle vertex within 1e-4 of a
# native vertex) and whose matrix (rest vs the export's per-frame track, best frame) is closest; one record per native object.
# Writes {native id: [manifest index, uuid]} for native_main --native_map, and prints the parity table (pos / nrm / uv / instances /
# matrices / materials, rooma_geodiff.py rules).
#   ../../.venv/bin/python tools/v2_map.py out/geo/v2w ../drop_oracle/world_v2a out/native_map_world_v2a_w.json [--json out/geo/v2w_diff_a.json]
import json, sys, numpy as np
from scipy.spatial import cKDTree
args = sys.argv[1:]; dump, W, OUT = args[:3]; JS = args[args.index('--json') + 1] if '--json' in args else None
man = json.load(open(W + '/manifest.json'))
try: tracks = json.load(open(W + '/tracks.json'))['objs']
except FileNotFoundError: tracks = {}
D = json.load(open(dump + '.json')); B = np.fromfile(dump + '.bin', dtype=np.uint8)
def sec(o, k, dt=np.float32, n=None):
    if k not in o['sec']: return None
    a, b = o['sec'][k]; r = np.frombuffer(B[a:a + b].tobytes(), dtype=dt)
    return r.reshape(-1, n) if n else r
def mat4(e): return np.array(e, dtype=np.float64).reshape(4, 4).T
_bins = {}
def obin(O):
    if O['bin'] not in _bins: _bins[O['bin']] = np.fromfile(W + '/' + O['bin'], dtype=np.uint8)
    return _bins[O['bin']]
def oattr(O, name, n):
    if name not in O['attrs']: return None
    a = O['attrs'][name]; b = obin(O); return np.frombuffer(b[a['off']:a['off'] + 4 * a['n'] * O['nv']].tobytes(), dtype=np.float32).reshape(O['nv'], a['n'])[:, :n]
def local_cmp(pos, nrm, uv, O):
    r = {}; opos = oattr(O, 'position', 3); onrm = oattr(O, 'normal', 3); ouv = oattr(O, 'uv', 2)
    tree = cKDTree(pos.astype(np.float64)); d, j = tree.query(opos.astype(np.float64)); r['pos_max'] = float(d.max())
    if onrm is not None and nrm is not None and len(nrm):
        dn = np.abs(onrm - nrm[j]).max(1)
        for t in np.nonzero(dn > 1e-3)[0]:
            c = tree.query_ball_point(opos[t].astype(np.float64), 1e-4)
            if c: dn[t] = min(np.abs(onrm[t] - nrm[q]).max() for q in c)
        r['nrm_max'] = float(dn.max())
    if ouv is not None and uv is not None and len(uv):
        du = np.abs(ouv - uv[j]).max(1)
        for t in np.nonzero(du > 1e-4)[0]:
            c = tree.query_ball_point(opos[t].astype(np.float64), 1e-4)
            if c: du[t] = min(np.abs(ouv[t] - uv[q]).max() for q in c)
        r['uv_max'] = float(du.max())
    return r
NORM = 'onBeforeCompile( /* shaderobject, renderer */ ) {}'
def close(a, b):
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)): return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool): return abs(a - b) < 1e-6
    if isinstance(a, str) and isinstance(b, str): return a.replace(NORM, 'obc') == b.replace(NORM, 'obc')
    return a == b
def mat_cmp(M, OM):
    bad = {}
    for f in ['type', 'side', 'transparent', 'opacity', 'blending', 'vertexColors', 'key', 'color', 'emissive', 'emissiveIntensity', 'roughness', 'metalness', 'toneMapped', 'depthWrite', 'k8kind']:
        if f not in OM: continue
        mv = M.get(f)
        if mv is None and f in ('emissive', 'emissiveIntensity', 'metalness', 'roughness') and M.get('type') != 'MeshStandardMaterial': continue
        if f == 'key' and (OM.get(f) or '').startswith('onBeforeCompile') and M.get('type') == 'ShaderMaterial': continue
        if f == 'type' and M.get('type') == 'ShaderMaterial' and OM.get('type') == 'MeshBasicMaterial': continue   # builder shader for an onBeforeCompile basic (the checker)
        if not close(mv, OM[f]): bad[f] = [mv, OM[f]]
    if 'tri' in OM or 'tri' in M:
        t0 = dict(OM.get('tri') or {}); t0['tex'] = {'tex2': 'marble'}.get(t0.get('tex'), t0.get('tex'))
        if not close([t0.get(x) for x in ('tex', 'scale', 'bump', 'roughVar')], [(M.get('tri') or {}).get(x) for x in ('tex', 'scale', 'bump', 'roughVar')]): bad['tri'] = [M.get('tri'), OM.get('tri')]
    if 'paint' in OM:
        for f in OM['paint']:
            if f in ('uLS', 'uCapA', 'uCapB'): continue   # per-frame paint spheres / capsule
            if not close((M.get('paint') or {}).get(f), OM['paint'][f]): bad['paint.' + f] = [(M.get('paint') or {}).get(f), OM['paint'][f]]
    return bad
def mats_of(O):
    tr = tracks.get(O['uuid'], {}); L = []
    if 'm' in tr: L += [mat4(m) for m in tr['m'] if m]
    if 'm0' in tr: L.append(mat4(tr['m0']))
    L.append(mat4(O['matrix'])); return L
rows = []; res = {}; used = set(); ok_all = True
for o in D['objs']:
    pos = sec(o, 'pos', n=3); nrm = sec(o, 'nrm', n=3); uv = sec(o, 'uv', n=2); idx = sec(o, 'idx', np.int32)
    ntri = (len(idx) if o['indexed'] else len(pos)) // 3; MN = mat4(o['matrix'])
    best = None
    for k, O in enumerate(man['objs']):
        if k in used or O['kind'] != o['kind'] or O['ntri0'] != ntri or not O['path'].startswith(('prebattle', 'Group', 'Mesh', 'inkStrokes')): continue
        if O['path'].startswith('prebattle/') and ('ladybug' in O['path'] or 'beetle' in O['path'] or 'firefly' in O['path'] or 'moth' in O['path']): continue
        if o['kind'] == 'inst' and (O.get('inst') or {}).get('total') != len(sec(o, 'inst_xf', n=16)): continue
        lc = local_cmp(pos, nrm, uv, O)
        if lc['pos_max'] > 1e-3: continue
        dm = min(float(np.abs(MN - M).max()) for M in mats_of(O))
        if o.get('pivot') not in (None, 'world') and o['id'].split('_', 1)[0] in ('roomb', 'room2'): pass
        if o.get('hidden') and dm > 100: continue   # a hidden-at-rest prop (e.g. the tripod crystal's pulse ring) only maps to a record at its own place
        sc = lc['pos_max'] + dm if dm < 100 else 1000 + k * 1e-3   # a prop the scene moves away from its rest pose (the tripod): same-geometry parts in export (= creation) order
        if best is None or sc < best[0]: best = (sc, k, lc, dm)
    r = {'id': o['id'], 'nv': len(pos), 'ntri': ntri}
    if best is None: r['note'] = 'no export record' + (' (hidden)' if o.get('hidden') else ''); rows.append(r); continue
    _, k, lc, dm = best; O = man['objs'][k]; used.add(k); res[o['id']] = [k, O['uuid']]
    r.update(oracle=k, path=O['path'], matrix_best=dm, **lc)
    if o['kind'] == 'inst':
        xf = sec(o, 'inst_xf', n=16); inst = O['inst']; n = inst['n']; keep = inst.get('keep') or list(range(n)); b = obin(O)
        OI = np.frombuffer(b[inst['off']:inst['off'] + 64 * n].tobytes(), dtype=np.float32).reshape(n, 16)
        r['inst_xf_max'] = float(np.abs(OI - xf[keep]).max())
    bad = mat_cmp(o['mat'], man['mats'][O['mats'][0]])
    if bool(O['castShadow']) != bool(o.get('cast', True)): bad['castShadow'] = [o.get('cast', True), O['castShadow']]
    r['mat_ok'] = not bad
    if bad: r['mat_diff'] = bad
    r['ok'] = bool(lc['pos_max'] < 1e-4 and lc.get('nrm_max', 0) < 2e-3 and lc.get('uv_max', 0) < 1e-4 and not bad and r.get('inst_xf_max', 0) < 1e-4)
    rows.append(r)
json.dump(res, open(OUT, 'w'), indent=0)
if JS: json.dump(rows, open(JS, 'w'), indent=1)
nm = [r for r in rows if 'oracle' in r]; bad = [r for r in nm if not r['ok']]
print('%s: %d native objects, %d matched, %d unmatched (%s)' % (W, len(rows), len(nm), len(rows) - len(nm), ', '.join(r['id'] for r in rows if 'oracle' not in r)))
for key in ('pos_max', 'nrm_max', 'uv_max', 'inst_xf_max', 'matrix_best'):
    v = [r[key] for r in nm if key in r]
    if v: print('  %-12s max %.3g' % (key, max(v)))
for r in bad: print('  NOT OK', r['id'], {k: r[k] for k in r if k in ('pos_max', 'nrm_max', 'uv_max', 'inst_xf_max', 'mat_diff', 'matrix_best')})
for r in nm:
    if r['matrix_best'] > 1e-3: print('  matrix', r['id'], 'best %.4g' % r['matrix_best'])
