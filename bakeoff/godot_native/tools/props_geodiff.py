# geodiff for props_w dumps: objects flagged "dyn" (positioned per frame by the engine's scene code, so their build-time matrix
# differs from the oracle's end-of-export matrixWorld) are compared with the oracle matrix substituted (local-space parity);
# also checks per-instance attributes (inst_attrs: VOID wall aC/aDelay/aAxis/aVel, BlockHanzi aS/aP) against the oracle bin.
#   ../../.venv/bin/python tools/props_geodiff.py out/geo/<dump>
import json, sys, os, shutil, subprocess, base64, numpy as np
dump = sys.argv[1]; W = '../godot_look/world'
here = os.path.dirname(os.path.abspath(__file__))
man = json.load(open(W + '/manifest.json')); D = json.load(open(dump + '.json'))
for o in D['objs']:
    if o.get('dyn') and int(o.get('oracle', -1)) >= 0: o['matrix_built'] = o['matrix']; o['matrix'] = man['objs'][int(o['oracle'])]['matrix']
tmp = dump + '_dynsub'; json.dump(D, open(tmp + '.json', 'w')); shutil.copyfile(dump + '.bin', tmp + '.bin')
subprocess.run([sys.executable, here + '/geodiff.py', tmp])
for o in D['objs']:
    ia = o.get('inst_attrs'); k = int(o.get('oracle', -1))
    if not ia or k < 0: continue
    O = man['objs'][k]; ob = np.fromfile(W + '/' + O['bin'], dtype=np.uint8)
    offs = sorted([(a['off'], n) for n, a in O['attrs'].items()]); end = {n: (offs[i + 1][0] if i + 1 < len(offs) else O['idx']['off']) for i, (_, n) in enumerate(offs)}
    res = {}
    for n, b64 in ia.items():
        mine = np.frombuffer(base64.b64decode(b64), dtype=np.float32)
        if n not in O['attrs']: res[n] = 'not in oracle'; continue
        a = O['attrs'][n]; orc = np.frombuffer(ob[a['off']:end[n]].tobytes(), dtype=np.float32)
        if O['kind'] == 'inst' and O['inst'].get('keep'): res[n] = 'keep list: skipped'; continue
        res[n] = float(np.abs(orc - mine).max()) if len(orc) == len(mine) else 'len %d vs oracle %d' % (len(mine), len(orc))
    print(json.dumps({'id': o['id'], 'oracle': k, 'inst_attrs_maxdiff': res}))
# material specs vs the oracle material record (keys normalised: 'onBeforeCompile( ... ) {}' == 'obc'; textures by name:
# oracle tex2 = the marble DataTexture)
TEXN = {'tex2': 'marble'}
def norm(v):
    if isinstance(v, str): return v.replace('onBeforeCompile( /* shaderobject, renderer */ ) {}', 'obc')
    return v
def close(a, b):
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)): return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool): return abs(a - b) < 1e-6
    return norm(a) == norm(b)
for o in D['objs']:
    k = int(o.get('oracle', -1))
    if k < 0: continue
    OM = man['mats'][man['objs'][k]['mats'][0]]; M = o['mat']; bad = {}
    for f in ['type', 'side', 'transparent', 'opacity', 'blending', 'alphaTest', 'vertexColors', 'key', 'color', 'emissive', 'emissiveIntensity', 'roughness', 'metalness', 'toneMapped', 'depthWrite']:
        if f not in OM: continue
        mv = M.get(f, {'toneMapped': True, 'depthWrite': True}.get(f))
        if mv is None and f in ('emissive', 'emissiveIntensity', 'metalness') and M.get('type') == 'MeshBasicMaterial': continue
        if not close(mv, OM[f]): bad[f] = [mv, OM[f]]
    if 'tri' in OM or 'tri' in M:
        t0 = dict(OM.get('tri') or {}); t0['tex'] = TEXN.get(t0.get('tex'), t0.get('tex'))
        if not close([t0.get(x) for x in ('tex', 'scale', 'bump', 'roughVar')], [(M.get('tri') or {}).get(x) for x in ('tex', 'scale', 'bump', 'roughVar')]): bad['tri'] = [M.get('tri'), OM.get('tri')]
    for f in ['uPlaster', 'uNoPaint']:
        if 'paint' in OM and not close((M.get('paint') or {}).get(f), OM['paint'][f]): bad['paint.' + f] = [(M.get('paint') or {}).get(f), OM['paint'][f]]
    if 'uniforms' in OM:
        for u, v in (M.get('uniforms') or {}).items():
            if not close(v, OM['uniforms'].get(u)): bad['uniform.' + u] = [v, OM['uniforms'].get(u)]
    print(json.dumps({'id': o['id'], 'oracle': k, 'mat_ok': not bad, 'mat_diff': bad}))
