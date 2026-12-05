# sideburn_o4.py (Opus cover 4) : blender -b build/SRC.blend -P tools/sideburn_o4.py -- TAG [d=5] [dx=1] [z0=1.43] [z1=1.50] [ya=-0.06] [yb=-0.02] [xmin=.055]
# Moves the FRONT edge of the sideburn curls (CharlieCurls verts beside the head, in front of the ear) backwards (+y) by d mm and outwards by dx mm:
# in both 3/4 views the drawn hair boundary in front of the ear sits ~5 mm further back than the render's sideburn edge (lpmap hot spot).
# Weight: 1 for y <= ya fading to 0 at yb (smoothstep), 1 for z0+.01..z1-.015 fading at the ends, 1 for |x| >= xmin+.01. Applied to every shape key.
import bpy, sys, numpy as np, pathlib
root = pathlib.Path('/home/jade/Documents/vibesong/work/charlie_r1')
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
d = float(o.get('d', 5)) / 1000; dx = float(o.get('dx', 1)) / 1000; z0 = float(o.get('z0', 1.43)); z1 = float(o.get('z1', 1.50))
ya = float(o.get('ya', -0.06)); yb = float(o.get('yb', -0.02)); xmin = float(o.get('xmin', .055)); sides = o.get('sides', 'both')
def ss(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
ob = bpy.data.objects['CharlieCurls']; kbs = ob.data.shape_keys.key_blocks; P = np.array([q.co[:] for q in kbs['Basis'].data])
w = ss((yb - P[:, 1]) / (yb - ya)) * ss((P[:, 2] - z0) / .01) * ss((z1 - P[:, 2]) / .015) * ss((np.abs(P[:, 0]) - xmin) / .01)
if sides == 'l': w *= P[:, 0] > 0
if sides == 'r': w *= P[:, 0] < 0
D = np.zeros_like(P); D[:, 1] = w * d; D[:, 0] = w * dx * np.sign(P[:, 0])
for kb in kbs:
    Q = np.array([q.co[:] for q in kb.data]) + D
    for i in np.nonzero(w > 1e-4)[0]: kb.data[i].co = Q[i]
for i in np.nonzero(w > 1e-4)[0]: ob.data.vertices[i].co = kbs['Basis'].data[i].co
print('SIDEBURN', out, o, 'verts moved', int((w > .01).sum()), 'full', int((w > .99).sum()), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root / f'build/{out}.glb'), export_morph=True, export_morph_normal=False,
                          export_animations=False, export_skins=True, export_def_bones=False)
