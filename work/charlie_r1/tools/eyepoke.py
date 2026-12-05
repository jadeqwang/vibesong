# Opus cover 3 2026-12-05: the pale patch at the far outer eye corner in q34 (blind-judge 'outer eye corner seam / pale patch') is
# the EYEBALL poking through the skin beside the lids (magenta-eyeball probe). Find Eyes verts outside the Body surface (BVH
# nearest + normal sign) away from the lid opening (|x| beyond the drawn corner: dist to Body > 0 and lateral), push the nearby
# Body verts outward along their normals by (poke + margin) with a smooth falloff; same delta into every shape key.
# blender -b build/SRC.blend -P tools/eyepoke.py -- OUT [margin=.0007] [rad=.006] [dmax=.002 (excludes the lid opening)] [xmin=.045 (outer half only)] [report=1]
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from pathlib import Path
root = Path(__file__).resolve().parents[1]
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
MG, RAD, ONLY = float(o.get('margin', .0007)), float(o.get('rad', .006)), o.get('report') == '1'
dg = bpy.context.evaluated_depsgraph_get()
body = bpy.data.objects['Body']; eyes = bpy.data.objects['Eyes']
me = body.data; kb = me.shape_keys.key_blocks
P = np.array([d.co[:] for d in kb['Basis'].data])
bvh = BVHTree.FromPolygons([tuple(v) for v in P], [tuple(p.vertices) for p in me.polygons])
E = np.array([(eyes.matrix_world @ v.co)[:] for v in eyes.data.vertices])   # Body has identity world matrix (checked below)
print('body matrix identity', body.matrix_world == body.matrix_world.Identity(4), flush=True)
pokes = []
for e in E:
    loc, n, fi, d = bvh.find_nearest(Vector(e))
    if loc is None: continue
    s = (Vector(e) - loc).dot(n)
    if s > 0 and d < float(o.get("dmax", .002)) and abs(e[0]) > float(o.get("xmin", .045)): pokes.append((e, loc, n, s))
print('poking eyeball verts', len(pokes), 'max mm', round(max([p[3] for p in pokes], default=0) * 1000, 2), flush=True)
for e, loc, n, s in sorted(pokes, key=lambda p: -p[3])[:8]: print('  poke at', np.round(e, 4), 'mm', round(s * 1000, 2))
if ONLY or not pokes: sys.exit(0)
vn = np.array([v.normal[:] for v in me.vertices]); D = np.zeros_like(P)
for e, loc, n, s in pokes:
    d = np.linalg.norm(P - np.array(loc[:]), axis=1); w = np.clip(1 - d / RAD, 0, 1) ** 2
    push = w[:, None] * vn * (s + MG); m = np.linalg.norm(push, axis=1) > np.linalg.norm(D, axis=1); D[m] = push[m]
print('pushed verts', int((np.linalg.norm(D, axis=1) > 1e-5).sum()), 'max mm', round(float(np.linalg.norm(D, axis=1).max() * 1000), 2), flush=True)
for k in kb:
    C = np.array([d.co[:] for d in k.data]) + D; k.data.foreach_set('co', C.astype('f').ravel())
me.vertices.foreach_set('co', (P + D).astype('f').ravel()); me.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
