"""GLB splice helpers for Opus J5: every oj* tag is an exact delta on a source GLB.
Unchanged accessors/bufferViews/images keep their bytes; new data is appended to the BIN chunk.

    from splice import Splice
    s = Splice('build/aj12.glb')
    s.put_attr('JadeBody', 'POSITION', P)            # same count -> written in place
    s.replace_prim('JadeShoeSole', POSITION=P, NORMAL=N, TEXCOORD_0=UV, indices=F)   # any count -> appended
    s.replace_image('JadeJacket2_tex', png_bytes)
    s.save('build/ojX.glb')
"""
import sys, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools')
from xmc_glb import GLB, NC, CT
NC['MAT4'] = 16
CTYPE = {np.dtype('<f4'): 5126, np.dtype('<u2'): 5123, np.dtype('u1'): 5121, np.dtype('<u4'): 5125}
TYPE = {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4', 16: 'MAT4'}


class Splice(GLB):
    def mesh(s, name):
        return next(m for m in s.J['meshes'] if m['name'] == name)

    def prim(s, name, i=0):
        return s.mesh(name)['primitives'][i]

    def attr(s, name, key, i=0):
        p = s.prim(name, i)
        return s.get(p['indices']).reshape(-1, 3) if key == 'indices' else s.get(p['attributes'][key])

    def put_attr(s, name, key, arr, i=0):
        p = s.prim(name, i); ai = p['indices'] if key == 'indices' else p['attributes'][key]
        assert s.J['accessors'][ai]['count'] == len(arr), 'count differs: use replace_prim'
        s.put(ai, np.asarray(arr).reshape(len(arr), -1))

    def _append(s, data, target=None):
        while len(s.bin) % 4: s.bin.append(0)
        off = len(s.bin); s.bin += data
        bv = dict(buffer=0, byteOffset=off, byteLength=len(data))
        if target: bv['target'] = target
        s.J['bufferViews'].append(bv); s.J['buffers'][0]['byteLength'] = len(s.bin)
        return len(s.J['bufferViews']) - 1

    def new_accessor(s, arr, dtype, index=False):
        arr = np.ascontiguousarray(np.asarray(arr).astype(dtype)); n = 1 if arr.ndim == 1 else arr.shape[1]
        bv = s._append(arr.tobytes(), 34963 if index else 34962)
        a = dict(bufferView=bv, componentType=CTYPE[arr.dtype], count=int(len(arr) if not index else arr.size), type=TYPE[1 if index else n])
        if not index and a['componentType'] == 5126 and n <= 4:
            a['min'] = [float(x) for x in arr.reshape(len(arr), n).min(0)]; a['max'] = [float(x) for x in arr.reshape(len(arr), n).max(0)]
        if a['componentType'] in (5121, 5123) and not index and n == 4 and 'WEIGHTS' in str(dtype): a['normalized'] = True
        s.J['accessors'].append(a); return len(s.J['accessors']) - 1

    def replace_prim(s, name, i=0, **arrays):
        """arrays: POSITION, NORMAL, TEXCOORD_0, JOINTS_0, WEIGHTS_0 (vertex arrays), indices (F,3). Keeps the same dtypes as the old accessors. Drops morph targets."""
        p = s.prim(name, i)
        for k, v in arrays.items():
            old = s.J['accessors'][p['indices'] if k == 'indices' else p['attributes'][k]]
            dt = np.dtype(CT[old['componentType']])
            if k == 'indices':
                if v.max() > 65535: dt = np.dtype('<u4')
                p['indices'] = s.new_accessor(np.asarray(v).reshape(-1), dt, index=True)
            else:
                ai = s.new_accessor(v, dt);
                if old.get('normalized'): s.J['accessors'][ai]['normalized'] = True
                p['attributes'][k] = ai
        n = {s.J['accessors'][a]['count'] for a in p['attributes'].values()}
        assert len(n) == 1, ('attribute counts differ', n, list(p['attributes']))
        p.pop('targets', None)

    def image_index(s, name):
        return next(i for i, im in enumerate(s.J['images']) if im.get('name') == name)

    def image_bytes(s, name):
        bv = s.J['bufferViews'][s.J['images'][s.image_index(name)]['bufferView']]; o = bv.get('byteOffset', 0)
        return bytes(s.bin[o:o + bv['byteLength']])

    def replace_image(s, name, png):
        s.J['images'][s.image_index(name)]['bufferView'] = s._append(bytes(png))


def png_bytes(im):
    import cv2
    ok, b = cv2.imencode('.png', im); assert ok; return b.tobytes()


def decode(b):
    import cv2
    return cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_UNCHANGED)
