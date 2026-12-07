# Minimal GLB read/patch helpers (numpy, no re-export): patch accessor data in place, keep every other byte.
import json, struct, numpy as np
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
class GLB:
    def __init__(s, path):
        f = open(path, 'rb').read(); L = struct.unpack('<I', f[12:16])[0]
        s.J = json.loads(f[20:20 + L]); BL = struct.unpack('<I', f[20 + L:24 + L])[0]
        s.bin = bytearray(f[28 + L:28 + L + BL])
    def _loc(s, ai):
        a = s.J['accessors'][ai]; bv = s.J['bufferViews'][a['bufferView']]
        assert bv.get('byteStride') in (None, np.dtype(CT[a['componentType']]).itemsize * NC[a['type']]), 'strided'
        return a, bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    def get(s, ai):
        a, o = s._loc(ai); n = NC[a['type']]
        return np.frombuffer(bytes(s.bin[o:o + a['count'] * n * np.dtype(CT[a['componentType']]).itemsize]), CT[a['componentType']]).reshape(a['count'], n).copy()
    def put(s, ai, arr):
        a, o = s._loc(ai); arr = np.ascontiguousarray(arr.astype(CT[a['componentType']])); b = arr.tobytes()
        s.bin[o:o + len(b)] = b
        if 'min' in a: a['min'] = [float(x) for x in arr.min(0)]; a['max'] = [float(x) for x in arr.max(0)]
    def save(s, path):
        js = json.dumps(s.J, separators=(',', ':')).encode(); js += b' ' * ((4 - len(js) % 4) % 4)
        bn = bytes(s.bin) + b'\0' * ((4 - len(s.bin) % 4) % 4)
        out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bn)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bn), 0x004E4942) + bn
        open(path, 'wb').write(out)
