import bpy, bmesh, numpy as np
for o in bpy.data.objects: print(o.name, o.type, o.parent.name if o.parent else None, [m.type for m in o.modifiers] if o.type=='MESH' else '', len(o.data.vertices) if o.type=='MESH' else '', tuple(round(x,3) for x in o.location), tuple(round(x,3) for x in o.scale))
h=bpy.data.objects['JadeHair']; me=h.data
print('mw',h.matrix_world)
print('mats',[m.name for m in me.materials],'uv',[u.name for u in me.uv_layers],'col',[(c.name,c.domain,c.data_type) for c in me.color_attributes],'sk',me.shape_keys)
print('vg',[g.name for g in h.vertex_groups])
co=np.array([v.co[:] for v in me.vertices]); print('bbox',co.min(0),co.max(0))
bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen=set(); isl=[]
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); comp=[]
    while st:
        a=st.pop(); comp.append(a.index)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b.index not in seen: seen.add(b.index); st.append(b)
    isl.append(comp)
print('islands',len(isl), sorted([len(c) for c in isl])[-20:], 'faces',len(bm.faces), 'tris', sum(len(f.verts)-2 for f in bm.faces))
print('boundary edges', sum(1 for e in bm.edges if e.is_boundary))
b=bpy.data.objects['Body']; bc=np.array([v.co[:] for v in b.data.vertices]); print('body bbox',bc.min(0),bc.max(0), 'head verts z>1.35', (bc[:,2]>1.35).sum())
print('body vg', len(b.vertex_groups), 'sk', len(b.data.shape_keys.key_blocks) if b.data.shape_keys else 0)
arm=bpy.data.objects['Armature']
for bn in arm.data.bones:
    if bn.name in ('Head','Neck','LeftEye') or 'air' in bn.name.lower() or 'spring' in bn.name.lower(): print(bn.name, tuple(round(x,3) for x in bn.head_local), tuple(round(x,3) for x in bn.tail_local))
