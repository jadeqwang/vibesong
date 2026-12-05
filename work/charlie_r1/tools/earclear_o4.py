# earclear_o4.py (Opus cover 4): blender -b build/SRC.blend -P tools/earclear_o4.py -- TAG [xl=.076] [ya=-.02] [yb=.03] [yf=.015] [za=1.44] [zb=1.505] [zf=.012]
# 'Hair slab over the ear' (profile; ear top in 3/4): curls beside the ear sit OUTSIDE it (|x| up to .13 vs ear .098). Tuck them behind the ear: CharlieCurls verts
# in the ear's y/z window get |x| pulled towards xl (ear root) by weight w (smoothstep falloff yf / zf outside the window). Every shape key.
import bpy, sys, numpy as np, pathlib
root = pathlib.Path('/home/jade/Documents/vibesong/work/charlie_r1')
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
g = lambda k, d: float(o.get(k, d)); xl, ya, yb, yf, za, zb, zf = g('xl', .076), g('ya', -.02), g('yb', .03), g('yf', .015), g('za', 1.44), g('zb', 1.505), g('zf', .012)
def ss(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
ob = bpy.data.objects['CharlieCurls']; kbs = ob.data.shape_keys.key_blocks; P = np.array([q.co[:] for q in kbs['Basis'].data])
w = ss((P[:, 1] - (ya - yf)) / yf) * ss(((yb + yf) - P[:, 1]) / yf) * ss((P[:, 2] - (za - zf)) / zf) * ss(((zb + zf) - P[:, 2]) / zf)
ax = np.abs(P[:, 0]); D = np.zeros_like(P); D[:, 0] = -np.sign(P[:, 0]) * w * np.maximum(0, ax - xl)
for kb in kbs:
    Q = np.array([q.co[:] for q in kb.data]) + D
    for i in np.nonzero(np.abs(D[:, 0]) > 1e-6)[0]: kb.data[i].co = Q[i]
for i in np.nonzero(np.abs(D[:, 0]) > 1e-6)[0]: ob.data.vertices[i].co = kbs['Basis'].data[i].co
print('EARCLEAR', out, o, 'verts moved', int((np.abs(D[:, 0]) > 1e-4).sum()), 'max mm %.1f' % (np.abs(D[:, 0]).max() * 1000), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root / f'build/{out}.glb'), export_morph=True, export_morph_normal=False,
                          export_animations=False, export_skins=True, export_def_bones=False)
