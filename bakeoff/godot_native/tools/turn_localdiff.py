# Local-space parity for module turn_w (act3.turn props): turn.js moves / raises / scales most of these objects per frame, so the
# oracle matrixWorld (export time) differs from the native BUILD-TIME matrix by design. This compares, per object:
#   geometry in LOCAL space, vertex by vertex (positions, normals, uvs, index buffer), the matrix (reported; 'moved' when different),
#   the material spec vs the oracle material record, and the map texture bytes vs the oracle texture (world/tex/<id>.rgba, flipped
#   like prep_godot.py), plus the sampler (size, mag, mip, wrap, uv matrix).
#   (vertices renumbered in first-use order, as the exporter compacts them)
# usage: .venv/bin/python tools/turn_localdiff.py out/geo/turn [--world ../godot_look/world] [--verbose]
import json, sys, os, numpy as np
from PIL import Image
args = sys.argv[1:]; dump = args[0]
W = args[args.index('--world') + 1] if '--world' in args else '../godot_look/world'
CACHE = os.path.join(os.path.dirname(__file__), '..', 'cache', 'tex')
man = json.load(open(W + '/manifest.json')); TEX = {t['id']: t for t in man['textures']}
D = json.load(open(dump + '.json')); B = np.fromfile(dump + '.bin', dtype=np.uint8)
def sec(o, k, dt=np.float32, n=None):
    a, b = o['sec'][k]; r = np.frombuffer(B[a:a + b].tobytes(), dtype=dt)
    return r.reshape(-1, n) if n else r
def oattr(O, ob, name):
    a = O['attrs'].get(name)
    return None if a is None else np.frombuffer(ob[a['off']:a['off'] + 4 * a['n'] * O['nv']].tobytes(), dtype=np.float32).reshape(O['nv'], a['n'])
def flags(key): return {f for f in ('drawnstrip', 'act3paint', 'k8', 'r5cull', 'hero', 'blockhanzi', 'csTag') if '|' + f in '|' + key}
def oracle_tex(tid):
    t = TEX[tid]; raw = np.fromfile(f"{W}/tex/{tid}.rgba", dtype=np.uint8).reshape(t['h'], t['w'], 4)
    return (raw[::-1] if t.get('flipY') and not t.get('data') else raw), t
def tex_cmp(nname, tid):
    p = os.path.join(CACHE, nname + '.png')
    if not os.path.exists(p): return 'native texture missing'
    N = np.array(Image.open(p).convert('RGBA')); O, t = oracle_tex(tid)
    rec = {'mag': 'linear', 'mip': True, 'matrix': [1, 0, 0, 0, 1, 0, 0, 0, 1]}
    jp = p[:-4] + '.json'
    if os.path.exists(jp): rec.update(json.load(open(jp)))
    errs = []
    if N.shape != O.shape: return f'size {N.shape[1]}x{N.shape[0]} vs {t["w"]}x{t["h"]}'
    nd = int((N != O).any(2).sum())
    if nd: errs.append(f'{nd} px differ')
    if rec['mag'] != t['mag']: errs.append(f"mag {rec['mag']}/{t['mag']}")
    if bool(rec['mip']) != bool(t['mip']): errs.append(f"mip {rec['mip']}/{t['mip']}")
    if rec.get('wrap', 'clamp') != t['wrapS']: errs.append(f"wrap {rec.get('wrap')}/{t['wrapS']}")
    if np.abs(np.array(rec['matrix'], float) - np.array(t['matrix'], float)).max() > 1e-9: errs.append('uv matrix')
    return '; '.join(errs)
def mat_cmp(N, O):
    e = []
    if N['type'] != O['type']: e.append('type')
    if N['type'] == 'MeshBasicMaterial' and N.get('transparent') and abs(float(N.get('opacity', 1)) - float(O['opacity'])) > 1e-6 and float(N.get('opacity', 1)) == 1.0:
        SCENE.append(f"opacity {N.get('opacity')} -> {O['opacity']} at export (scene fade)"); O = dict(O, opacity=N.get('opacity', 1))
    for k in ('roughness', 'metalness', 'opacity', 'alphaTest'):
        if k in O and abs(float(N.get(k, {'opacity': 1, 'alphaTest': 0}.get(k, 0))) - float(O[k])) > 1e-6: e.append(f'{k} {N.get(k)}/{O[k]}')
    for k in ('transparent', 'vertexColors', 'side', 'blending'):
        if k in O and N.get(k, {'blending': 1, 'side': 0}.get(k, False)) != O[k]: e.append(f'{k} {N.get(k)}/{O[k]}')
    if 'depthWrite' in N and N['depthWrite'] != O['depthWrite']: e.append('depthWrite')
    if 'toneMapped' in N and N['toneMapped'] != O['toneMapped']: e.append('toneMapped')
    if np.abs(np.array(N['color'], float) - np.array(O['color'], float)).max() > 1e-6: e.append(f"color {N['color']}/{O['color']}")
    if flags(N.get('key', '')) != flags(O.get('key', '')): e.append(f"key {sorted(flags(N.get('key','')))}/{sorted(flags(O.get('key','')))}")
    if 'paint' in O:
        P = N.get('paint', {})
        if np.abs(np.array(P.get('uPlaster', [9, 9, 9])) - np.array(O['paint']['uPlaster'])).max() > 1e-6: e.append('uPlaster')
        if int(P.get('uNoPaint', -1)) != int(O['paint']['uNoPaint']): e.append('uNoPaint')
    if ('map' in N) != ('map' in O and O['map'] is not None): e.append('map presence')
    elif 'map' in N:
        t = tex_cmp(N['map'], O['map'])
        if t:
            # scene state swaps (switch faces off / hit / on): accept a sibling state texture, reported as the export-time state
            alt = [N['map'].rsplit('_', 1)[0] + '_' + s for s in ('off', 'hit', 'on')] if N['map'].rsplit('_', 1)[-1] in ('off', 'hit', 'on') else []
            hit = [a for a in alt if not tex_cmp(a, O['map'])]
            if hit: SCENE.append(f"{N['map']}: oracle {O['map']} = {hit[0]} (scene state at export)")
            else: e.append(f"map {N['map']} vs {O['map']}: {t}")
    return e
ok_all = True; nmoved = 0; SCENE = []
for o in D['objs']:
    k = int(o.get('oracle', -1))
    if k < 0: continue
    O = man['objs'][k]; ob = np.fromfile(W + '/' + O['bin'], dtype=np.uint8); r = {'id': o['id'], 'oracle': k}
    pos = sec(o, 'pos', n=3); nrm = sec(o, 'nrm', n=3); uv = sec(o, 'uv', n=2); idx = sec(o, 'idx', np.int32)
    opos = oattr(O, ob, 'position'); onrm = oattr(O, ob, 'normal'); ouv = oattr(O, ob, 'uv')
    oidx = np.frombuffer(ob[O['idx']['off']:O['idx']['off'] + 4 * O['idx']['n']].tobytes(), dtype=np.uint32).astype(np.int32)
    # the exporter compacts vertices in order of first use by the kept triangles: renumber the native mesh the same way
    if not len(idx): idx = np.arange(len(pos), dtype=np.int32)   # non-indexed (polyhedra): the exporter writes 0..n-1
    if O['ntri'] == O['ntri0'] and len(idx):
        order = list(dict.fromkeys(idx.tolist())); remap = np.empty(len(pos), np.int64); remap[order] = np.arange(len(order))
        pos, nrm = pos[order], nrm[order]; uv = uv[order] if len(uv) else uv; idx = remap[idx].astype(np.int32)
    geo_ok = len(pos) == len(opos) and O['ntri'] == O['ntri0']
    if len(pos) == len(opos):
        r['pos'] = float(np.abs(pos - opos).max()); r['nrm'] = float(np.abs(nrm - onrm).max()) if onrm is not None else 0.0
        r['uv'] = float(np.abs(uv - ouv).max()) if ouv is not None and len(uv) else 0.0
        r['idx_eq'] = bool(len(idx) == len(oidx) and (idx == oidx).all())
        geo_ok = geo_ok and r['pos'] < 1e-6 and r['nrm'] < 1e-6 and r['uv'] < 1e-6 and r['idx_eq']
    else: r['nv'] = f'{len(pos)} vs {len(opos)}'
    MN = np.array(o['matrix'], float); MO = np.array(O['matrix'], float); r['matrix_diff'] = float(np.abs(MN - MO).max())
    r['moved'] = r['matrix_diff'] > 1e-6; nmoved += r['moved']
    me = mat_cmp(o['mat'], man['mats'][O['mats'][0]])
    if o.get('cast') != O['castShadow'] or o.get('recv') != O['receiveShadow']: me.append(f"shadow {o.get('cast')},{o.get('recv')}/{O['castShadow']},{O['receiveShadow']}")
    r['mat'] = me or 'ok'; r['geo_ok'] = bool(geo_ok); ok_all &= geo_ok and not me
    print(json.dumps(r))
for x in SCENE: print('scene-state:', x)
print(f'{len(D["objs"])} objects, {nmoved} scene-moved (local-space compared); ' + ('ALL GEO+MAT+TEX OK' if ok_all else 'DIFFERENCES FOUND'))
