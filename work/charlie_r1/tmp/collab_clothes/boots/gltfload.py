"""Minimal glTF (.gltf + .bin) reader for downloaded assets (data only, xcc). load(path) -> list of dict(V world, N, UV, F, mat, node)."""
import json, os, numpy as np
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def _mat(n):
    if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
    M = np.eye(4)
    if 'scale' in n: M = np.diag(list(n['scale'])+[1]) @ M
    if 'rotation' in n:
        x, y, z, w = n['rotation']
        R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
        R4 = np.eye(4); R4[:3, :3] = R; M = R4 @ M
    if 'translation' in n: T = np.eye(4); T[:3, 3] = n['translation']; M = T @ M
    return M
def load(path):
    g = json.load(open(path)); d = os.path.dirname(path)
    bins = [open(os.path.join(d, b['uri']), 'rb').read() for b in g['buffers']]
    def acc(i):
        a = g['accessors'][i]; bv = g['bufferViews'][a['bufferView']]; n = NC[a['type']]; dt = np.dtype(CT[a['componentType']])
        o = bv.get('byteOffset', 0)+a.get('byteOffset', 0); st = bv.get('byteStride', dt.itemsize*n)
        raw = np.frombuffer(bins[bv['buffer']], np.uint8, count=st*(a['count']-1)+dt.itemsize*n, offset=o)
        if st == dt.itemsize*n: return np.frombuffer(raw.tobytes(), dt).reshape(a['count'], n).astype(float)
        return np.stack([np.frombuffer(raw[k*st:k*st+dt.itemsize*n].tobytes(), dt) for k in range(a['count'])]).astype(float)
    out = []
    def walk(ni, P):
        n = g['nodes'][ni]; M = P @ _mat(n)
        if 'mesh' in n:
            for p in g['meshes'][n['mesh']]['primitives']:
                V = acc(p['attributes']['POSITION']); Vw = (M @ np.c_[V, np.ones(len(V))].T).T[:, :3]
                N = acc(p['attributes']['NORMAL']) @ np.linalg.inv(M[:3, :3]) if 'NORMAL' in p['attributes'] else None
                if N is not None: N /= np.linalg.norm(N, axis=1, keepdims=True)
                UV = acc(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else None
                F = acc(p['indices']).astype(int).reshape(-1, 3) if 'indices' in p else np.arange(len(V)).reshape(-1, 3)
                out.append(dict(V=Vw, N=N, UV=UV, F=F, mat=g['materials'][p['material']] if 'material' in p else None, node=n.get('name')))
        for c in n.get('children', []): walk(c, M)
    for r in g['scenes'][g.get('scene', 0)]['nodes']: walk(r, np.eye(4))
    return out, g
