# Inspect a glb: nodes, skins, Spring_Hair joints and how much of each mesh is weighted to them.
import json, struct, sys, numpy as np
p = sys.argv[1]; b = open(p, 'rb').read()
jl = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + jl]); bin0 = 20 + jl + 8
def acc(i):
    a = g['accessors'][i]; bv = g['bufferViews'][a['bufferView']]
    n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
    dt = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}[a['componentType']]
    off = bin0 + bv.get('byteOffset', 0) + a.get('byteOffset', 0); st = bv.get('byteStride', 0)
    isz = np.dtype(dt).itemsize * n
    if st and st != isz:
        raw = np.frombuffer(b, np.uint8, a['count'] * st, off).reshape(a['count'], st)[:, :isz].copy()
        return raw.view(dt).reshape(a['count'], n)
    return np.frombuffer(b, dt, a['count'] * n, off).reshape(a['count'], n)
N = g['nodes']
print('anims', len(g.get('animations', [])), 'skins', len(g.get('skins', [])))
for si, s in enumerate(g.get('skins', [])):
    names = [N[j]['name'] for j in s['joints']]
    sp = [n for n in names if n.startswith('Spring_Hair')]
    print('skin', si, len(names), 'joints; spring', len(sp), names[:8])
for ni, n in enumerate(N):
    if 'mesh' not in n: continue
    m = g['meshes'][n['mesh']]; sk = n.get('skin')
    tot = 0; spw = 0
    for pr in m['primitives']:
        at = pr['attributes']
        if 'JOINTS_0' not in at or sk is None: continue
        J = acc(at['JOINTS_0']).astype(int); W = acc(at['WEIGHTS_0']).astype(float)
        if W.max() > 1.5: W = W / 255.0 if W.max() <= 255 else W / 65535.0
        jn = np.array([N[j]['name'] for j in g['skins'][sk]['joints']])
        isp = np.char.startswith(jn[J], 'Spring_Hair')
        tot += len(J); spw += ((W * isp).sum(1) > 0.01).sum()
    print(f"mesh {n['name']:30s} skin {sk} verts {tot} spring-weighted {spw}")
print('--- materials')
for ni, n in enumerate(N):
    if 'mesh' not in n: continue
    for pr in g['meshes'][n['mesh']]['primitives']:
        mt = g['materials'][pr['material']] if 'material' in pr else {}
        bc = mt.get('pbrMetallicRoughness', {}).get('baseColorTexture')
        img = None
        if bc: img = g['images'][g['textures'][bc['index']]['source']]
        print(n['name'], '|', mt.get('name'), '|', (img or {}).get('name'), (img or {}).get('mimeType'), (img or {}).get('bufferView'))
print('bones', [N[j]['name'] for j in g['skins'][0]['joints']])
