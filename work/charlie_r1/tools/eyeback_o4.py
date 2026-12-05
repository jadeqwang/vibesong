# eyeback_o4.py (Opus cover 4): blender -b build/SRC.blend -P tools/eyeback_o4.py -- TAG [back=0.8] [scale=1.0] [side=both|r|l]
# Pushes each eyeball back (+y, mm) and/or scales it about its own centre so the sphere beyond the outer lid corner sinks behind the skin (q34_r far-corner patch).
import bpy, sys, numpy as np, pathlib
root = pathlib.Path('/home/jade/Documents/vibesong/work/charlie_r1')
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
back = float(o.get('back', .8)) / 1000; sc = float(o.get('scale', 1)); side = o.get('side', 'both')
ob = bpy.data.objects['Eyes']; P = np.array([v.co[:] for v in ob.data.vertices])
for s in (1, -1):
    if (side == 'l' and s < 0) or (side == 'r' and s > 0): continue
    m = P[:, 0] * s > 0; c = (P[m].min(0) + P[m].max(0)) / 2; Q = c + (P[m] - c) * sc; Q[:, 1] += back; P[m] = Q
for i, v in enumerate(ob.data.vertices): v.co = P[i]
print('EYEBACK', out, o, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root / f'build/{out}.glb'), export_morph=True, export_morph_normal=False,
                          export_animations=False, export_skins=True, export_def_bones=False)
