# collab_ear/dbgglb.py SRC OUT.glb what : debug glbs (not for delivery): nocap (cap alpha 0), nomass (mass collapsed), nolock (locks collapsed)
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/r10/c'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/r8/s')
import hlib, numpy as np; from skintail_io import write_glb
src, out, what = sys.argv[1:4]; j, v, p, H = hlib.load(src); UV = H['UV'].copy(); P = H['P'].copy(); cls = H['cls']
if 'nocap' in what: UV[cls == 2, 1] = 1.0
for k, c in (('nomass', 1), ('nolock', 3)):
    if k in what: P[cls == c] = np.array([0, 1.6, 0], np.float32)
hlib.put(j, v, p['attributes']['TEXCOORD_0'], UV.astype(np.float32))
a = j['accessors'][p['attributes']['POSITION']]; v[a['bufferView']] = np.ascontiguousarray(P.astype(np.float32)).tobytes()
write_glb(out, j, v)
