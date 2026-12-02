# (rooma) Geometry + material parity of the Room A builders (builders/act3/rooma_w.gd, groups rooma / rooma_carve) vs the drop export
# (bakeoff/drop_oracle/world, objects by "oracle_drop") and the carved-face oracle (bakeoff/drop_oracle/world_carve/carve.json).
# Exported meshes keep only the triangles the export cameras saw (and only referenced vertices), so each ORACLE vertex is matched
# to its nearest native vertex in OBJECT-LOCAL space; matrices are compared separately (rest matrix vs the export's frame-0 track
# and end-of-export matrixWorld: objects the scene moves per frame differ by design).
#   ../../.venv/bin/python tools/rooma_geodiff.py out/geo/rooma [--json out.json]
import json, sys, base64, numpy as np
from scipy.spatial import cKDTree
from PIL import Image
args = sys.argv[1:]; dump = args[0]; W = '../drop_oracle/world'; WC = '../drop_oracle/world_carve/carve.json'
man = json.load(open(W + '/manifest.json')); tracks = json.load(open(W + '/tracks.json'))['objs']; gidx = json.load(open(W + '/gd/index.json'))
D = json.load(open(dump + '.json')); B = np.fromfile(dump + '.bin', dtype=np.uint8)
def sec(o, k, dt=np.float32, n=None):
    if k not in o['sec']: return None
    a, b = o['sec'][k]; r = np.frombuffer(B[a:a + b].tobytes(), dtype=dt)
    return r.reshape(-1, n) if n else r
def mat4(e): return np.array(e, dtype=np.float64).reshape(4, 4).T
def oattr(O, b, name, n):
    if name not in O['attrs']: return None
    a = O['attrs'][name]; cnt = O['nv']; return np.frombuffer(b[a['off']:a['off'] + 4 * a['n'] * cnt].tobytes(), dtype=np.float32).reshape(cnt, a['n'])[:, :n]
def local_cmp(pos, nrm, uv, opos, onrm, ouv):
    r = {}; tree = cKDTree(pos.astype(np.float64)); d, j = tree.query(opos.astype(np.float64))
    r['pos_max'] = float(d.max())
    if onrm is not None and nrm is not None and len(nrm):
        dn = np.abs(onrm - nrm[j]).max(1)
        for t in np.nonzero(dn > 1e-3)[0]:   # coincident vertices of different faces: best candidate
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
def png(path): return np.array(Image.open(path).convert('RGBA')).astype(int)
TEXN = {'tex2': 'marble'}
def mat_cmp(M, OM, ocast, cast):
    bad = {}
    for f in ['type', 'side', 'transparent', 'opacity', 'blending', 'alphaTest', 'vertexColors', 'key', 'color', 'emissive', 'emissiveIntensity', 'roughness', 'metalness', 'toneMapped', 'depthWrite', 'k8kind']:
        if f not in OM: continue
        mv = M.get(f)
        if mv is None and f in ('emissive', 'emissiveIntensity', 'metalness', 'roughness') and M.get('type') != 'MeshStandardMaterial': continue
        if not close(mv, OM[f]): bad[f] = [mv, OM[f]]
    if 'tri' in OM or 'tri' in M:
        t0 = dict(OM.get('tri') or {}); t0['tex'] = TEXN.get(t0.get('tex'), t0.get('tex'))
        if not close([t0.get(x) for x in ('tex', 'scale', 'bump', 'roughVar')], [(M.get('tri') or {}).get(x) for x in ('tex', 'scale', 'bump', 'roughVar')]): bad['tri'] = [M.get('tri'), OM.get('tri')]
    if 'paint' in OM:
        for f in OM['paint']:
            if not close((M.get('paint') or {}).get(f), OM['paint'][f]): bad['paint.' + f] = [(M.get('paint') or {}).get(f), OM['paint'][f]]
    for f in ('map', 'alphaMap'):   # textures: compare pixels (native cache/tex/<name>.png vs the export's png/<id>.png) + uv matrix
        if f in OM or f in M:
            if f not in OM or f not in M: bad[f] = [M.get(f), OM.get(f)]; continue
            a = png('cache/tex/%s.png' % M[f]); b = png(W + '/png/%s.png' % OM[f]); trec = next(t for t in gidx['textures'] if t['id'] == OM[f])
            nrec = json.load(open('cache/tex/%s.json' % M[f]))
            px = int(np.abs(a - b).max()) if a.shape == b.shape else 'shape %s vs %s' % (a.shape, b.shape)
            if px != 0 or not close(nrec.get('matrix'), trec['matrix']) or nrec.get('mag') != trec['mag']: bad[f] = {'px_maxdiff': px, 'matrix': [nrec.get('matrix'), trec['matrix']], 'mag': [nrec.get('mag'), trec['mag']]}
    if 'uniforms' in OM:
        for u, v in OM['uniforms'].items():
            if u == 'uT': continue   # per frame
            if not close((M.get('uniforms') or {}).get(u), v): bad['uniform.' + u] = [(M.get('uniforms') or {}).get(u), v]
    if bool(ocast) != bool(cast): bad['castShadow'] = [cast, ocast]
    return bad
rows = []; ok_all = True
for o in D['objs']:
    k = int(o.get('oracle_drop', -1)); r = {'id': o['id'], 'oracle_drop': k}
    pos = sec(o, 'pos', n=3); nrm = sec(o, 'nrm', n=3); uv = sec(o, 'uv', n=2); idx = sec(o, 'idx', np.int32)
    r['ntri'] = (len(idx) if o['indexed'] else len(pos)) // 3; r['nv'] = len(pos)
    if k < 0: r['note'] = 'no export oracle' + (' (hidden)' if o.get('hidden') else ''); rows.append(r); continue
    O = man['objs'][k]; ob = np.fromfile(W + '/' + O['bin'], dtype=np.uint8); tr = tracks.get(O['uuid'], {})
    r.update(ntri0_oracle=O['ntri0'], ntri_kept=O['ntri'], nv_oracle=O['nv'])
    MN = mat4(o['matrix']); MO = mat4(O['matrix']); M0 = mat4(tr['m0']) if 'm0' in tr else None
    r['matrix_vs_end'] = float(np.abs(MN - MO).max()); r['matrix_vs_f0'] = float(np.abs(MN - M0).max()) if M0 is not None else None
    if 'm' in tr:   # per-frame matrices: best frame
        r['matrix_vs_bestframe'] = float(min(np.abs(MN - mat4(m)).max() for m in tr['m']))
    if o['kind'] == 'inst':
        opos = oattr(O, ob, 'position', 3); r.update(local_cmp(pos, nrm, uv, opos, oattr(O, ob, 'normal', 3), oattr(O, ob, 'uv', 2)))
        xf = sec(o, 'inst_xf', n=16); inst = O['inst']; n = inst['n']; keep = inst.get('keep') or list(range(n))
        OI = np.frombuffer(ob[inst['off']:inst['off'] + 64 * n].tobytes(), dtype=np.float32).reshape(n, 16)
        r.update(ninst=len(xf), ninst_oracle=inst['total'])
        r['inst_xf_max'] = float(np.abs(OI - xf[keep]).max()) if len(xf) == inst['total'] else 'count differs'
        geo_ok = r['pos_max'] < 1e-4 and r['inst_xf_max'] != 'count differs' and r['inst_xf_max'] < 1e-4
    else:
        r.update(local_cmp(pos, nrm, uv, oattr(O, ob, 'position', 3), oattr(O, ob, 'normal', 3), oattr(O, ob, 'uv', 2)))
        geo_ok = r['pos_max'] < 1e-4 and r.get('nrm_max', 0) < 2e-3 and r.get('uv_max', 0) < 1e-4 and r['ntri'] == O['ntri0']
    mats = man['mats'][O['mats'][0]]; bad = mat_cmp(o['mat'], mats, O['castShadow'], o.get('cast', True))
    r['mat_ok'] = not bad
    if bad: r['mat_diff'] = bad
    mok = min(x for x in [r['matrix_vs_end'], r['matrix_vs_f0'], r.get('matrix_vs_bestframe')] if x is not None) < 1e-4
    r['matrix_ok'] = bool(mok); r['ok'] = bool(geo_ok and not bad); ok_all &= r['ok']
    rows.append(r)
# ---- the carved faces vs the engine dump (world space at the dump time: the leaf is at rest then)
try: C = json.load(open(WC))
except FileNotFoundError: C = None
if C:
    by = {o['id']: o for o in D['objs']}
    for g in C['groups']:
        word = g['name'].split('_')[1].lower(); m = g['meshes'][0]; A = {k: np.frombuffer(base64.b64decode(v['data']), np.float32).reshape(-1, v['n']) for k, v in m['attrs'].items()}
        I = np.frombuffer(base64.b64decode(m['index']), np.uint32).astype(np.int64); MM = mat4(m['matrix'])
        parts = [('rooma_carve_' + word, [q for q in m['groups'] if q['materialIndex'] == 0] or [{'start': 0, 'count': len(I)}])]
        if len(m['groups']) > 1: parts.append(('rooma_carve_' + word + '_floor', [q for q in m['groups'] if q['materialIndex'] == 1]))
        for nid, grs in parts:
            o = by.get(nid); r = {'id': nid, 'oracle': 'world_carve ' + g['name']}
            if o is None: r['missing'] = True; rows.append(r); ok_all = False; continue
            sel = np.concatenate([I[q['start']:q['start'] + q['count']] for q in grs]); used = np.unique(sel)
            pos = sec(o, 'pos', n=3); nrm = sec(o, 'nrm', n=3); uv = sec(o, 'uv', n=2); idx = sec(o, 'idx', np.int32)
            r.update(nv=len(pos), nv_oracle=len(used), ntri=len(idx) // 3, ntri_oracle=len(sel) // 3, matrix_max=float(np.abs(mat4(o['matrix']) - MM).max()))
            r.update(local_cmp(pos, nrm, uv, A['position'][used], A['normal'][used], A['uv'][used]))
            # triangle set identity (sorted vertex positions per triangle)
            def tris(P, II): T = np.sort(P[II.reshape(-1, 3)].round(4).reshape(-1, 9), axis=0); return T
            r['tri_layout_same'] = bool(len(idx) == len(sel) and np.array_equal(np.sort(np.round(pos[idx.reshape(-1, 3)], 3).reshape(len(idx) // 3, 9), axis=0), np.sort(np.round(A['position'][sel.reshape(-1, 3)], 3).reshape(len(sel) // 3, 9), axis=0)))
            mt = m['mats'][0 if not nid.endswith('_floor') else 1]; M = o['mat']; bad = {}
            if not nid.endswith('_floor'):
                for f in ('key', 'color', 'roughness', 'metalness', 'k8kind'):
                    if not close(M.get(f), mt.get(f)): bad[f] = [M.get(f), mt.get(f)]
                for f, v in mt['paint'].items():
                    if not close(M['paint'].get(f), v): bad['paint.' + f] = [M['paint'].get(f), v]
                U = M['carveU']
                for f, v in mt['carveU'].items():
                    if isinstance(v, dict):   # textures
                        a = png('cache/tex/%s.png' % U[f]); t = v['tex']; raw = np.frombuffer(base64.b64decode(t['data']), np.uint8).reshape(t['h'], t['w'], 4).astype(int)
                        if f == 'uCvHatch': raw = raw[::-1]   # canvas (flipY) vs png rows
                        px = int(np.abs(a - raw).max()) if a.shape == raw.shape else 'shape'
                        if px != 0: bad['carveU.' + f] = {'px_maxdiff': px, 'n_px_diff': int((np.abs(a - raw).max(-1) > 0).sum()) if a.shape == raw.shape else None}
                    elif f not in ('uCvGlow', 'uCvGain') and not close(U.get(f), v): bad['carveU.' + f] = [U.get(f), v]
            else:
                for f, v in mt['uniforms'].items():
                    if isinstance(v, dict): continue
                    if f in ('uGlow', 'uGain'): continue
                    if not close(M['uniforms'].get(f), v): bad['uniform.' + f] = [M['uniforms'].get(f), v]
            r['mat_ok'] = not bad
            if bad: r['mat_diff'] = bad
            r['ok'] = bool(r['pos_max'] < 1e-4 and r.get('nrm_max', 0) < 1e-4 and r.get('uv_max', 0) < 1e-4 and r['tri_layout_same'] and not bad and r['matrix_max'] < 1e-4)
            ok_all &= r['ok']; rows.append(r)
for r in rows: print(json.dumps(r))
print('ALL OK' if ok_all else 'DIFFERENCES FOUND')
if '--json' in args: json.dump(rows, open(args[args.index('--json') + 1], 'w'), indent=1)
