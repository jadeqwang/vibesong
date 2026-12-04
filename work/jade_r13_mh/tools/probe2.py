import bpy,numpy as np,bmesh
E=bpy.data.objects['Eyes']; me=E.data
bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen=set(); comps=[]
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; c=[]
    while st:
        x=st.pop()
        if x.index in seen: continue
        seen.add(x.index); c.append(x.index)
        for e in x.link_edges: st.append(e.other_vert(x))
    comps.append(c)
uv=np.zeros((len(me.vertices),2))
for l in me.loops: uv[l.vertex_index]=me.uv_layers.active.data[l.index].uv
co=np.array([list(v.co) for v in me.vertices])
for c in comps:
    print('comp',len(c),'co',co[c].min(0).round(4),co[c].max(0).round(4),'uv',uv[c].min(0).round(3),uv[c].max(0).round(3))
