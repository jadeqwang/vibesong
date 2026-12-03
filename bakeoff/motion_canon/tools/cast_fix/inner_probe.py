# Blender: on a rig blend's body: small components (with dominant bone) + "buried" faces (no hemisphere ray escapes) per bone region.
import bpy, sys, numpy as np, bmesh, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); body = bpy.data.objects['body']; me = body.data; vg = {g.index: g.name for g in body.vertex_groups}
dom = []
for v in me.vertices:
    g = max(v.groups, key=lambda g: g.weight, default=None); dom.append(vg[g.group] if g else '-')
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
seen = set(); small = collections.Counter(); smallv = 0
for v in bm.verts:
    if v.index in seen: continue
    comp = [v.index]; seen.add(v.index); st = [v]
    while st:
        u = st.pop()
        for e in u.link_edges:
            w = e.other_vert(u)
            if w.index not in seen: seen.add(w.index); comp.append(w.index); st.append(w)
    if len(comp) < 60: small[dom[comp[0]]] += 1; smallv += len(comp)
print('small comps (<60 verts) by bone', small.most_common(25), 'verts', smallv)
bvh = BVHTree.FromBMesh(bm); rng = np.random.default_rng(1)
D = rng.normal(size=(48, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
bur = collections.Counter(); tot = collections.Counter()
for f in bm.faces:
    c = f.calc_center_median(); n = f.normal; b = dom[f.verts[0].index]; tot[b] += 1
    esc = 0
    for d in D:
        d = Vector(d)
        if d.dot(n) < 0.05: continue
        hit = bvh.ray_cast(c + d * 1e-4, d, 0.25)
        if hit[0] is None: esc += 1; break
    if not esc: bur[b] += 1
print('buried faces by bone', [(k, v, tot[k]) for k, v in bur.most_common(30)])
