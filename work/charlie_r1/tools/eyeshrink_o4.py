# eyeshrink_o4.py (Opus cover 4): blender -b build/SRC.blend -P tools/eyeshrink_o4.py -- TAG [a0=55] [a1=75] [k=3]
# The flat skin-coloured patch beyond the outer eye corners in 3/4 (q34_r near AND far eye) is the EYEBALL's skin band (eyetex colour 204,132,91 RGB)
# poking through the skin (UV-coded probe render: those pixels sample the eyeball, not Body). Fit a sphere per eye (r 21.5 mm) and pull the vertices
# beyond a0 deg from the eye's forward axis (-y; sclera ends ~50 deg, band starts ~60) radially inward by k mm * smoothstep(a0..a1). Iris/sclera untouched.
import bpy, sys, numpy as np, pathlib
root = pathlib.Path('/home/jade/Documents/vibesong/work/charlie_r1')
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
a0, a1, k = float(o.get('a0', 55)), float(o.get('a1', 75)), float(o.get('k', 3)) / 1000
ob = bpy.data.objects['Eyes']; P = np.array([v.co[:] for v in ob.data.vertices]); n = 0
for s in (1, -1):
    m = np.nonzero(P[:, 0] * s > 0)[0]; Q = P[m]
    c = np.linalg.lstsq(np.c_[2 * Q, np.ones(len(Q))], (Q ** 2).sum(1), rcond=None)[0]; ctr = c[:3]
    d = Q - ctr; rr = np.linalg.norm(d, axis=1); ang = np.degrees(np.arccos(np.clip(-d[:, 1] / rr, -1, 1)))
    t = np.clip((ang - a0) / (a1 - a0), 0, 1); w = t * t * (3 - 2 * t)
    P[m] = ctr + d * ((rr - k * w) / rr)[:, None]; n += int((w > .01).sum())
for i, v in enumerate(ob.data.vertices): v.co = P[i]
print('EYESHRINK', out, o, 'verts moved', n, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root / f'build/{out}.glb'), export_morph=True, export_morph_normal=False,
                          export_animations=False, export_skins=True, export_def_bones=False)
