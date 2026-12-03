# Blender: stats of faces in the hand regions of a glb body mesh: material, sliver triangles, loose components; optional colour-coded render.
#   blender -b -P hand_faces.py -- <glb> <out.json>
import bpy, sys, json, numpy as np, bmesh
a = sys.argv[sys.argv.index('--') + 1:]; src, out = a[0], a[1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
mo = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('body')][0]; me = mo.data; vg = [g.name for g in mo.vertex_groups]
nv = len(me.vertices); H = {s: np.zeros(nv) for s in ('Left', 'Right')}
for v in me.vertices:
    for g in v.groups:
        n = vg[g.group]
        for s in H:
            if n.startswith(s + 'Hand'): H[s][v.index] += g.weight
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
mats = [m.name for m in me.materials]
# components
comp = -np.ones(nv, int); cid = 0; sizes = []
for v in bm.verts:
    if comp[v.index] >= 0: continue
    st = [v]; comp[v.index] = cid; n = 0
    while st:
        u = st.pop(); n += 1
        for e in u.link_edges:
            w = e.other_vert(u)
            if comp[w.index] < 0: comp[w.index] = cid; st.append(w)
    sizes.append(n); cid += 1
sizes = np.array(sizes); res = {'n_comp': int(cid), 'comp_sizes_top': sorted(sizes.tolist())[-5:]}
for s in H:
    hv = H[s] > 0.5; faces = [f for f in bm.faces if all(hv[v.index] for v in f.verts)]
    near = [f for f in bm.faces if any(H[s][v.index] > 0.05 for v in f.verts)]
    bym = {}
    for f in faces: bym[mats[f.material_index]] = bym.get(mats[f.material_index], 0) + 1
    def asp(f):
        L = [e.calc_length() for e in f.edges]; A = f.calc_area(); return max(L) ** 2 / (A + 1e-12)
    sl = [f for f in near if asp(f) > 60]
    small = [c for c in set(comp[[v.index for f in near for v in f.verts]]) if sizes[c] < 200]
    res[s] = {'hand_faces': len(faces), 'by_mat': bym, 'near_faces': len(near), 'slivers_asp60': len(sl),
              'slivers_mat': {m: sum(1 for f in sl if mats[f.material_index] == m) for m in mats},
              'small_comps_near': [(int(c), int(sizes[c])) for c in small][:40]}
json.dump(res, open(out, 'w'), indent=1); print(json.dumps(res)[:1500])
