"""Minimal GLB reader (no deps beyond numpy): nodes, skins, animation channels, world rest matrices."""
import json, struct, numpy as np
CT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8, 5122: np.int16, 5120: np.int8}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def load(path):
    b = open(path, 'rb').read(); assert b[:4] == b'glTF'
    jl = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + jl]); off = 20 + jl
    bin_ = b[off + 8:] if len(b) > off else b''
    g['_bin'] = bin_; return g
def acc(g, i):
    a = g['accessors'][i]; bv = g['bufferViews'][a['bufferView']]
    n = NC[a['type']]; dt = CT[a['componentType']]
    st = bv.get('byteStride', 0); o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    cnt = a['count']; isz = np.dtype(dt).itemsize * n
    if st and st != isz:
        raw = np.frombuffer(g['_bin'], np.uint8, count=st * (cnt - 1) + isz, offset=o)
        arr = np.stack([np.frombuffer(raw[k * st:k * st + isz].tobytes(), dt) for k in range(cnt)])
    else:
        arr = np.frombuffer(g['_bin'], dt, count=cnt * n, offset=o).reshape(cnt, n) if n > 1 else np.frombuffer(g['_bin'], dt, count=cnt, offset=o)
    return np.array(arr)
def qmat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def local(n):
    M = np.eye(4)
    if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
    s = n.get('scale', [1, 1, 1]); M[:3, :3] = qmat(n.get('rotation', [0, 0, 0, 1])) @ np.diag(s); M[:3, 3] = n.get('translation', [0, 0, 0])
    return M
def world(g):
    N = g['nodes']; par = {}
    for i, n in enumerate(N):
        for c in n.get('children', []): par[c] = i
    W = {}
    def w(i):
        if i not in W: W[i] = local(N[i]) if i not in par else w(par[i]) @ local(N[i])
        return W[i]
    return {N[i].get('name', str(i)): w(i) for i in range(len(N))}, par
