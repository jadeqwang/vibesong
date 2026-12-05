# sbtip_o4.py (Opus cover 4): blender -b build/SRC.blend -P tools/sbtip_o4.py -- TAG [zt=1.465] [k=.5] [side=r|l|both] [ya=-.06] [yb=-.015] [xmin=.055]
# Shortens the sideburn 'dagger' in front of the ear: CharlieCurls verts below zt (and in front of the ear: y < yb, fading from ya) are lifted toward zt,
# z' = zt - k*(zt - z). side r = x < 0 (character's right, seen in q34_r). Every shape key.
import bpy, sys, numpy as np, pathlib
root = pathlib.Path('/home/jade/Documents/vibesong/work/charlie_r1')
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
zt, k, ya, yb, xmin = (float(o.get(a, d)) for a, d in (('zt', 1.465), ('k', .5), ('ya', -.06), ('yb', -.015), ('xmin', .055))); side = o.get('side', 'r')
def ss(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
ob = bpy.data.objects['CharlieCurls']; kbs = ob.data.shape_keys.key_blocks; P = np.array([q.co[:] for q in kbs['Basis'].data])
sx = (P[:, 0] < 0) if side == 'r' else ((P[:, 0] > 0) if side == 'l' else np.ones(len(P), bool))
w = ss((yb - P[:, 1]) / (yb - ya)) * ss((np.abs(P[:, 0]) - xmin) / .01) * sx * (P[:, 2] < zt)
D = np.zeros_like(P); D[:, 2] = w * (1 - k) * (zt - P[:, 2])
for kb in kbs:
    Q = np.array([q.co[:] for q in kb.data]) + D
    for i in np.nonzero(D[:, 2] > 1e-6)[0]: kb.data[i].co = Q[i]
for i in np.nonzero(D[:, 2] > 1e-6)[0]: ob.data.vertices[i].co = kbs['Basis'].data[i].co
print('SBTIP', out, o, 'verts lifted', int((D[:, 2] > 1e-4).sum()), 'max mm %.1f' % (D[:, 2].max() * 1000), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root / f'build/{out}.glb'), export_morph=True, export_morph_normal=False,
                          export_animations=False, export_skins=True, export_def_bones=False)
