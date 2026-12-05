# blender -b build/TAG.blend -P tools/lp_bagsnap.py -- TAG [r=0.006 z0=1.38 z1=1.415 k=1] : r5 lp branch (LIP5). Runs right after tools/apply_fit.py (Body polys in m1 order).
# The mouth-bag (MH_Inner) polygons that sit within r m of the outer skin at mouth height get the UVs of their nearest outer-skin vertices, so where a back-facing
# (culled) lip-corner fold lets the bag show through, it shows the lip/corner skin colour, not the dark inner swatch ('black lip-corner spikes').
import bpy, sys, os, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
W = '/home/jade/Documents/vibesong/work/max_r1'; av = sys.argv[sys.argv.index('--') + 1:]; TAG = av[0]; A = dict(x.split('=') for x in av[1:] if '=' in x); g = lambda k, d: float(A.get(k, d))
me = bpy.data.objects['Body'].data; z = np.load(f'{W}/build/mo_inner.npz'); assert len(me.polygons) == int(z['npoly']), 'run right after apply_fit'
co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
skin_p = np.load(f'{W}/build/lp_skinpolys.npz')['polys']   # frozen from build/m1.blend (MH_Skin + MH_Face; apply_fit renames materials)
uvd = me.uv_layers[0].data; vuv = {}
for p in skin_p:
    P = me.polygons[int(p)]
    for li, vi in zip(P.loop_indices, P.vertices): vuv.setdefault(vi, tuple(uvd[li].uv))
sv = np.array(sorted(vuv)); sv = sv[(co[sv, 2] > g('z0', 1.38) - .01) & (co[sv, 2] < g('z1', 1.43) + .01)]
kd = KDTree(len(sv))
for i, j in enumerate(sv): kd.insert(Vector(co[j]), i)
kd.balance(); R = g('r', 0.006); n = 0; nl = 0
FZ = os.environ.get('LPBAG', '')   # frozen set (build/lp_bag.npz: bag tris visible through the culled lip folds in the 8 neutral views of M1, r5/lp/visinner.py) -> only those polys, no distance / height test
cand = np.load(FZ)['polys'] if FZ else z['polys']
for p in cand:
    P = me.polygons[int(p)]; c = co[list(P.vertices)].mean(0)
    if not FZ and not (g('z0', 1.38) < c[2] < g('z1', 1.415)): continue
    if not FZ and kd.find(Vector(c))[2] > R: continue
    n += 1
    if g('sw', 0) and abs(c[0]) < g('swx', 1.0) and c[2] < g('swy', 9.0):   # swy: bag polys above this height (cheek-side shards) snap to the skin instead   # sw=1: polys with |x| < swx m sample the lip-parting swatch painted by tools/lp_swatch.py; the rest snap to the nearest skin
        for li in P.loop_indices: uvd[li].uv = (0.985, 0.0125); nl += 1
        continue
    for li, vi in zip(P.loop_indices, P.vertices): uvd[li].uv = vuv[int(sv[kd.find(Vector(co[vi]))[1]])]; nl += 1
if os.environ.get('LPRING'):   # LPRING=frozen face polys on the lip-contact rim (>= 2 verts on the mouth-bag rim; build/lp_ring.npz): sample the parting swatch too (their texels are folded/shared: ragged seam)
    rp = np.load(os.environ['LPRING'])['polys']
    for q in rp:
        for li in me.polygons[int(q)].loop_indices: uvd[li].uv = (0.985, 0.0125)
    print('LPRING polys', len(rp))
me.update(); bpy.ops.wm.save_mainfile(); print('LPBAGSNAP polys', n, 'loops', nl, 'r', R)
