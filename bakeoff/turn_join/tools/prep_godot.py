# world/ (engine export) -> world/gd/*.bin + world/gd/index.json + world/png/*.png: Godot-ready arrays.
# Per object bin: [pos f32x3][nrm f32x3][col f32x4][uv f32x2][custom0 f32x4][custom1 f32x4][custom2 f32x4][idx i32 (CW order)] for meshes,
# + multimesh buffer (12 transform + 4 colour + 4 custom floats per instance) for instanced ones. Units stay engine units (the Godot
# world root is scaled by 1/44.375).
import json, sys, os, numpy as np
from PIL import Image
W = sys.argv[1]; m = json.load(open(W + '/manifest.json')); tr = json.load(open(W + '/tracks.json'))
os.makedirs(W + '/gd', exist_ok=True); os.makedirs(W + '/png', exist_ok=True)
idx = {'objs': [], 'mats': m['mats'], 'textures': []}
for t in m['textures']:
    raw = np.fromfile(f"{W}/tex/{t['id']}.rgba", dtype=np.uint8).reshape(t['h'], t['w'], 4)
    if t.get('flipY') and not t.get('data'): raw = raw[::-1]
    Image.fromarray(raw, 'RGBA').save(f"{W}/png/{t['id']}.png"); idx['textures'].append(t)
for k, o in enumerate(m['objs']):
    if not o.get('use'): continue
    b = np.fromfile(f"{W}/{o['bin']}", dtype=np.uint8)
    A = {n: (a['n'], a['off'], a['instanced']) for n, a in o['attrs'].items()}
    def arr(name, cnt):
        n, off, _ = A[name]; return np.frombuffer(b[off:off + 4 * n * cnt].tobytes(), dtype=np.float32).reshape(cnt, n)
    nv = o['nv']; I = np.frombuffer(b[o['idx']['off']:o['idx']['off'] + 4 * o['idx']['n']].tobytes(), dtype=np.uint32).astype(np.int32).reshape(-1, 3)
    out = {'pos': arr('position', nv)}
    out['nrm'] = arr('normal', nv) if 'normal' in A and not A['normal'][2] else None
    if 'color' in A: c = arr('color', nv); out['col'] = np.concatenate([c[:, :3], np.ones((nv, 1), np.float32) if c.shape[1] == 3 else c[:, 3:4]], 1)
    if 'uv' in A: out['uv'] = arr('uv', nv)
    rec = {'uuid': o['uuid'], 'name': o['name'], 'path': o['path'], 'kind': o['kind'], 'mat': o['mats'][0], 'cast': o['castShadow'], 'recv': o['receiveShadow'],
           'matrix': o['matrix'], 'noAO': o['noAO'], 'ro': o['renderOrder'], 'followsCam': o['followsCam']}
    if 'aC' in A:   # the VOID wall: instanced quads with the shatter attributes -> explicit quads with CUSTOM0..2
        ninst = len(np.frombuffer(b[A['aDelay'][1]:A['aDelay'][1] + 4 * 100000].tobytes(), dtype=np.float32)) if False else None
        aDel = np.frombuffer(b[A['aDelay'][1]:A['aC'][1] if A['aC'][1] > A['aDelay'][1] else len(b)].tobytes(), dtype=np.float32)
        # sizes: derive instance count from aC block (3 floats each): find from attribute offsets ordering
        offs = sorted([(a[1], n) for n, a in A.items()]); ends = {n: (offs[i + 1][0] if i + 1 < len(offs) else o['idx']['off']) for i, (_, n) in enumerate(offs)}
        get = lambda n: np.frombuffer(b[A[n][1]:ends[n]].tobytes(), dtype=np.float32).reshape(-1, A[n][0])
        aC, aDelay, aAxis, aVel = get('aC'), get('aDelay'), get('aAxis'), get('aVel'); ni = len(aC)
        P0 = out['pos']; U0 = out['uv']; nb = len(P0)
        pos = np.tile(P0, (ni, 1)); uv = np.tile(U0, (ni, 1))
        c0 = np.concatenate([np.repeat(aC, nb, 0), np.repeat(aDelay, nb, 0)], 1); c1 = np.concatenate([np.repeat(aAxis, nb, 0), np.zeros((ni * nb, 1), np.float32)], 1)
        c2 = np.concatenate([np.repeat(aVel, nb, 0), np.zeros((ni * nb, 1), np.float32)], 1)
        I = (I[None, :, :] + (np.arange(ni) * nb)[:, None, None]).reshape(-1, 3)
        out = {'pos': pos, 'nrm': np.tile(np.array([[0, 0, 1]], np.float32), (ni * nb, 1)), 'uv': uv, 'c0': c0, 'c1': c1, 'c2': c2}; nv = ni * nb; rec['voidwall'] = ni
    if out.get('nrm') is None: out['nrm'] = np.tile(np.array([[0, 1, 0]], np.float32), (nv, 1))
    I = I[:, [0, 2, 1]]   # three CCW -> Godot CW front faces
    blob = []; sec = {}; off = 0
    for nme in ['pos', 'nrm', 'col', 'uv', 'c0', 'c1', 'c2']:
        if nme in out and out[nme] is not None:
            a = np.ascontiguousarray(out[nme], dtype=np.float32); sec[nme] = [off, a.nbytes]; blob.append(a.tobytes()); off += a.nbytes
    a = np.ascontiguousarray(I, dtype=np.int32); sec['idx'] = [off, a.nbytes]; blob.append(a.tobytes()); off += a.nbytes
    if o['kind'] == 'inst' and o.get('inst') and o['inst']['n'] > 0:
        n = o['inst']['n']; M = np.frombuffer(b[o['inst']['off']:o['inst']['off'] + 64 * n].tobytes(), dtype=np.float32).reshape(n, 4, 4)   # column-major 4x4 per instance
        T = np.zeros((n, 16), np.float32)   # 12 transform + 4 custom (INSTANCE_CUSTOM = instance colour rgb, hanzi aP)
        for r in range(3): T[:, r * 4:r * 4 + 4] = M[:, :, r]   # row r of the 3x4: [m0r, m1r, m2r, m3r] (column-major storage: M[i, col, row])
        if 'colOff' in o['inst'] and o['inst']['colOff'] is not None and o['inst']['colOff'] + 12 * n <= len(b):
            C = np.frombuffer(b[o['inst']['colOff']:o['inst']['colOff'] + 12 * n].tobytes(), dtype=np.float32).reshape(n, 3); T[:, 12:15] = C
        else: T[:, 12:15] = 1
        if 'aP' in A: T[:, 15] = np.frombuffer(b[A['aP'][1]:A['aP'][1] + 4 * n].tobytes(), dtype=np.float32)
        sec['mm'] = [off, T.nbytes]; blob.append(T.tobytes()); off += T.nbytes; rec['ninst'] = n
    fn = f'gd/o{k}.bin'; open(f'{W}/{fn}', 'wb').write(b''.join(blob)); rec['bin'] = fn; rec['sec'] = sec; rec['nv'] = nv
    idx['objs'].append(rec)
json.dump(idx, open(W + '/gd/index.json', 'w'))
print('objs', len(idx['objs']), 'tex', len(idx['textures']), 'MB', sum(os.path.getsize(f"{W}/{r['bin']}") for r in idx['objs']) / 1e6)
# texture-swap timelines (tools/dump_maps.mjs): world/tex2/<key>.rgba -> world/png/tex2_<key>.png
if os.path.exists(W + '/maps.json'):
    mp = json.load(open(W + '/maps.json'))
    for key, t in mp['tex'].items():
        raw = np.fromfile(f"{W}/tex2/{key}.rgba", dtype=np.uint8).reshape(t['h'], t['w'], 4)
        if t.get('flipY') and not t.get('isData'): raw = raw[::-1]
        Image.fromarray(raw, 'RGBA').save(f"{W}/png/tex2_{key}.png")
    ids = set(r['uuid'] for r in idx['objs']); print('map-swap objects found in export:', sum(u in ids for u in mp['objs']), 'of', len(mp['objs']))
# 2D overlay plates (tools/dump_ui.mjs): world/ui/u%04d.rgba -> world/ui/u%04d.png (rgb premultiplied, a = coverage)
if os.path.isdir(W + '/ui'):
    n = 0
    for fn in sorted(os.listdir(W + '/ui')):
        if fn.endswith('.rgba'):
            raw = np.fromfile(f'{W}/ui/{fn}', dtype=np.uint8).reshape(540, 960, 4); Image.fromarray(raw, 'RGBA').save(f"{W}/ui/{fn[:-5]}.png"); n += 1
    print('ui plates', n)
