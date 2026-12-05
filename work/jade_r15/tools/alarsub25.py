# blender -b build/TAG.blend -P tools/alarsub25.py -- TAG [k=v ...] : r23 nose2. ALAR BAND SUBDIVISION with curved placement (same idea as jawsub / lipsub23 for the jaw / lip rim).
# Why: the wing side wall has 3-4 edges of ~4.5 mm from the alar groove to the wing base: seen edge-on (front: wing-cheek outline; 3/4: far-wing silhouette) it is a polyline with
#   kinks (judges: 'angular / notched ala silhouette', 'kinked ala outline').
# How: faces with a vertex inside an ellipsoid round each wing (model frame: cx cy cz, rx ry rz) get every edge cut once (bmesh.ops.subdivide_edges, grid fill: no T-junctions,
#   uvs / weights / keys interpolated linearly); each new edge-midpoint vertex is then moved onto the cubic through its two end vertices and their smooth normals
#   (PN-triangle edge midpoint: + ((d.n1) n1 - (d.n0) n0) / 8, clamped to `maxoff`), by the SAME offset in every shape key (keys stay pure deltas). Old vertex order kept.
#   Custom normals are carried through (old verts keep theirs, new verts interpolate). Run AFTER lipsub23, BEFORE sock24 / normsmooth24 / export_base. Saves the blend, re-exports the glb.
import bpy, bmesh, sys, numpy as np
from mathutils import Vector
W = '/home/jade/Documents/vibesong/work/jade_r15'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]; Q = dict(x.split('=') for x in a[1:] if '=' in x); f = lambda k, d: float(Q.get(k, d))
body = bpy.data.objects['Body']; me = body.data; n0 = len(me.vertices)
if me.get('alarsub25'): print('ALARSUB25 already applied: nothing done'); sys.exit(0)
def get(coll, attr, k, dt=np.float64):
    x = np.zeros(len(coll) * k, dt); coll.foreach_get(attr, x); return x.reshape(-1, k) if k > 1 else x
co = get(me.vertices, 'co', 3); M = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)   # model frame (y up, z forward)
lv = get(me.loops, 'vertex_index', 1, np.int32); ln = get(me.corner_normals, 'vector', 3); nc = np.zeros((n0, 3)); np.add.at(nc, lv, ln); nc /= np.maximum(np.linalg.norm(nc, axis=1, keepdims=True), 1e-9)
vn = get(me.vertex_normals, 'vector', 3)   # geometric smooth normals: the curve follows the surface, not the faired shading normals
C = np.array([f('cx', 0.0165), f('cy', 1.4335), f('cz', 0.100)]); R = np.array([f('rx', 0.007), f('ry', 0.010), f('rz', 0.010)])
ins = np.zeros(n0, bool)
for s in (1, -1): ins |= ((((M - C * [s, 1, 1]) / R) ** 2).sum(1) < 1)
L = dict(as_nx=nc[:, 0], as_ny=nc[:, 1], as_nz=nc[:, 2], as_id=np.arange(n0, dtype=np.float64), as_one=np.ones(n0))
for k, v in L.items(): at = me.attributes.new(k, 'FLOAT', 'POINT'); at.data.foreach_set('value', v.astype(np.float32))
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
skinmat = {i for i, s in enumerate(body.material_slots) if s.material and not any(t in s.material.name for t in ('Inner', 'EyeBag', 'Lash', 'Teeth', 'Tongue'))}
faces = [fc for fc in bm.faces if fc.material_index in skinmat and any(ins[v.index] for v in fc.verts)]; es = list({e for fc in faces for e in fc.edges}); pairs = {}
r = bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=True, smooth=0.0, quad_corner_type='INNER_VERT')
bm.verts.ensure_lookup_table()
for v in bm.verts:   # a new vertex on an old edge: exactly two old neighbours, collinear with it
    if v.index < n0: continue
    old = [e.other_vert(v).index for e in v.link_edges if e.other_vert(v).index < n0]
    if len(old) >= 2:
        best = None
        for i in range(len(old)):
            for j in range(i + 1, len(old)):
                d = np.linalg.norm((co[old[i]] + co[old[j]]) / 2 - np.array(v.co)); best = (d, old[i], old[j]) if best is None or d < best[0] else best
        if best[0] < 1e-6: pairs[v.index] = (best[1], best[2])
bm.to_mesh(me); bm.free(); me.update(); n1 = len(me.vertices)
idx = np.array(sorted(pairs)); p = np.array([pairs[i] for i in idx]); d = co[p[:, 1]] - co[p[:, 0]]; n_0 = vn[p[:, 0]]; n_1 = vn[p[:, 1]]
off = ((d * n_1).sum(1, keepdims=True) * n_1 - (d * n_0).sum(1, keepdims=True) * n_0) / 8 * f('gain', 1.0); m_ = np.linalg.norm(off, axis=1, keepdims=True); off *= np.minimum(1, f('maxoff', 0.0008) / np.maximum(m_, 1e-9))
for kb in me.shape_keys.key_blocks:
    c = get(kb.data, 'co', 3); c[idx] += off; kb.data.foreach_set('co', c.reshape(-1))
c = get(me.vertices, 'co', 3); c[idx] += off; me.vertices.foreach_set('co', c.reshape(-1)); me.update()
A = {k: get(me.attributes[k].data, 'value', 1) for k in L}; nn = np.stack([A['as_nx'], A['as_ny'], A['as_nz']], 1); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); nn[:n0] = nc
me.normals_split_custom_set_from_vertices([Vector(x) for x in nn]); me.update()
for k in L: me.attributes.remove(me.attributes[k])
me['alarsub25'] = 1; me.calc_loop_triangles()
print(f'ALARSUB25 {TAG} zone verts {int(ins.sum())} faces {len(faces)} edges cut {len(es)} | verts {n0} -> {n1} (on old edges {len(idx)}) | tris {len(me.loop_triangles)} | curve offset mm p50 {np.median(m_) * 1000:.2f} max {m_.max() * 1000:.2f} (clamp {f("maxoff", 0.0008) * 1000:.1f})')
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', **({'export_vertex_color': 'ACTIVE', 'export_all_vertex_colors': False} if 'o24' in me.color_attributes else {}))
print('ALARSUB25 exported', TAG)
