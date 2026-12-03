import bpy, sys, numpy as np, bmesh, collections
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); body = bpy.data.objects['body']; me = body.data; vg = {g.index: g.name for g in body.vertex_groups}
dom = []
for v in me.vertices:
    g = max(v.groups, key=lambda g: g.weight, default=None); dom.append(vg[g.group] if g else '-')
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
c = collections.Counter(); ex = {}
for f in bm.faces:
    L = [e.calc_length() for e in f.edges]; A = f.calc_area(); h = 2 * A / max(L)
    if max(L) > float(a[1]) and h < float(a[2]):
        b = dom[f.verts[0].index]; c[b] += 1; ex.setdefault(b, (f.index, round(max(L) * 100, 2), round(h * 1000, 3), [round(x, 3) for x in f.calc_center_median()], me.materials[f.material_index].name))
print('slivers', sum(c.values()), c.most_common(30)); [print(' ', k, v) for k, v in ex.items()]
# lone vertices / edges without faces
lv = [v.index for v in bm.verts if not v.link_faces]; le = [e.index for e in bm.edges if not e.link_faces]
print('loose verts', len(lv), 'loose edges', len(le), collections.Counter(dom[i] for i in lv).most_common(10))
