# Own glTF (JSON + .bin) loader for the downloaded Strat (dl/ is untrusted data: parsed, never executed).
# Returns world-space parts: list of dict(mesh, material, V, N, UV, F).
import json, numpy as np, os
CT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
SRC = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/dl/guitar/strat/x/scene.gltf'
def load(path=SRC):
    j = json.load(open(path)); assert j['buffers'][0]['uri'] == 'scene.bin'
    b = open(os.path.join(os.path.dirname(path), 'scene.bin'), 'rb').read()
    def acc(i):
        a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]; dt = np.dtype(CT[a['componentType']]); n = NC[a['type']]
        o = bv.get('byteOffset', 0) + a.get('byteOffset', 0); st = bv.get('byteStride', dt.itemsize * n)
        if st == dt.itemsize * n: return np.frombuffer(b, dt, a['count'] * n, o).reshape(a['count'], n).copy()
        raw = np.frombuffer(b, np.uint8, st * (a['count'] - 1) + dt.itemsize * n, o)
        return np.stack([np.frombuffer(raw[k * st:k * st + dt.itemsize * n].tobytes(), dt) for k in range(a['count'])])
    N = j['nodes']; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
    def M(i):
        n = N[i]; m = np.array(n['matrix']).reshape(4, 4).T if 'matrix' in n else np.eye(4)
        assert 'rotation' not in n and 'translation' not in n
        return (M(par[i]) @ m) if i in par else m
    parts = []
    for i, n in enumerate(N):
        if 'mesh' not in n: continue
        W = M(i); R = W[:3, :3]; Ninv = np.linalg.inv(R).T
        for p in j['meshes'][n['mesh']]['primitives']:
            A = p['attributes']; V = acc(A['POSITION']).astype(float) @ R.T + W[:3, 3]
            Nn = acc(A['NORMAL']).astype(float) @ Ninv.T; Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-12)
            F = acc(p['indices']).reshape(-1, 3).astype(np.int64) if 'indices' in p else np.arange(len(V)).reshape(-1, 3)
            if np.linalg.det(R) < 0: F = F[:, ::-1]
            mat = j['materials'][p['material']]
            parts.append(dict(node=n['name'], mesh=n['mesh'], material=mat['name'], color=mat.get('pbrMetallicRoughness', {}).get('baseColorFactor'),
                              V=V, N=Nn, UV=acc(A['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in A else None, F=F))
    return parts
if __name__ == '__main__':
    P = load(); allv = np.concatenate([p['V'] for p in P])
    print('ALL bbox', allv.min(0).round(3), allv.max(0).round(3), 'ext', (allv.max(0) - allv.min(0)).round(3))
    for p in P: print(p['mesh'], p['material'], p['color'], len(p['V']), len(p['F']), p['V'].min(0).round(2), p['V'].max(0).round(2))
