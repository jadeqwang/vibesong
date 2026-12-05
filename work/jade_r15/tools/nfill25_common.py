# common.py : r23 nfill: scene setup shared by probe.py and tools/nfill25.py = the head of tools/skinclean.py (lines 15-57: fit, uv raster of the spherical skin island, helpers), without touching any file
import sys, os
_src = open('/home/jade/Documents/vibesong/work/jade_r15/tools/skinclean.py').read().split('\n')
_code = '\n'.join(l for l in _src[14:57] if not l.startswith('if \'again\'') and not l.startswith('else: tex0 = cv2.imread(pt)'))
def setup(tag, g):
    av = sys.argv; sys.argv = ['skinclean.py', tag]
    g['__name__'] = 'nfill_setup'
    exec(compile(_code.replace("H, W = tex0.shape[:2]; tex0 = tex0.astype(np.float32) / 255.0", "tex0 = cv2.imread(pt); H, W = tex0.shape[:2]; tex0 = tex0.astype(np.float32) / 255.0"), 'skinclean_head', 'exec'), g)
    sys.argv = av
