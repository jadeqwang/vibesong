# earflare_o5.py (Opus cover 5, 2026-12-05): blender -b build/SRC.blend -P tools/earflare_o5.py -- OUT [side=1|-1] [deg=10] [xr=.074] [py=-.004] [dy=0] [noexport=0]
# Rotates one ear's flap about a vertical axis through its root (x=side*xr, y=py): positive deg swings the back edge OUT (more flare,
# ear face turns forward). Weight smoothstep(xr, xr+.008, |x|) so the root stays welded; dy moves the flap along y (m). Same delta on every shape key.
import bpy, sys, numpy as np, pathlib, math
root = pathlib.Path('/home/jade/Documents/vibesong/work/charlie_r1')
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
s = float(o.get('side', 1)); a = math.radians(float(o.get('deg', 10))); xr = float(o.get('xr', .074)); py = float(o.get('py', -.004)); dy = float(o.get('dy', 0))
me = bpy.data.objects['Body'].data; V = np.array([v.co[:] for v in me.vertices])
x = V[:, 0] * s; box = (V[:, 2] > 1.425) & (V[:, 2] < 1.52) & (V[:, 1] > -.03) & (V[:, 1] < .05)
t = np.clip((x - xr) / .008, 0, 1); w = t * t * (3 - 2 * t) * box
rx, ry = x - xr, V[:, 1] - py
# rotate in the (x_out, y_back) plane: back edge (y>py) goes out
ang = a * w; nx = rx * np.cos(ang) + ry * np.sin(ang); ny = -rx * np.sin(ang) + ry * np.cos(ang)
P = V.copy(); P[:, 0] = (nx + xr) * s; P[:, 1] = ny + py + dy * w
D = P - V; sel = np.nonzero(w > 0)[0]; print('EARFLARE verts', len(sel), 'max mm', round(float(np.abs(D).max() * 1000), 2), flush=True)
if me.shape_keys:
    for kb in me.shape_keys.key_blocks:
        for i in sel: kb.data[i].co = (np.array(kb.data[i].co[:]) + D[i]).tolist()
for i in sel: me.vertices[i].co = P[i].tolist()
me.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
if o.get('noexport', '0') != '1':
    bpy.ops.export_scene.gltf(filepath=str(root / f'build/{out}.glb'), export_morph=True, export_morph_normal=False, export_animations=False, export_skins=True, export_def_bones=False)
