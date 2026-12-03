import bpy, bmesh
bpy.ops.import_scene.gltf(filepath="/home/jade/Documents/vibesong/bakeoff/common/characters/jade_down.glb")
o=bpy.data.objects['body']
# apply no armature: use rest-pose mesh data as-is
vg={g.index:g.name for g in o.vertex_groups}
me=o.data
YMAX=0.04
keep=set()
for v in me.vertices:
    w=sum(g.weight for g in v.groups if vg[g.group] in ('Head','HeadTop_End','Head_End') or vg[g.group].startswith('Head'))
    sp=sum(g.weight for g in v.groups if vg[g.group].startswith('Spring'))
    if w>0.2 and sp<0.02 and 1.325<v.co.z<1.47 and v.co.y<0.0+YMAX and abs(v.co.x)<0.062: keep.add(v.index)
bm=bmesh.new(); bm.from_mesh(me)
bm.faces.ensure_lookup_table()
for f in list(bm.faces):
    if not all(v.index in keep for v in f.verts): bm.faces.remove(f)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5)
bm.verts.ensure_lookup_table()
# largest component
bm.verts.ensure_lookup_table()
seen=set();comps=[]
for v in bm.verts:
    if v in seen: continue
    st=[v];c=[];seen.add(v)
    while st:
        a=st.pop();c.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in seen: seen.add(b);st.append(b)
    comps.append(c)
comps.sort(key=len,reverse=True);print("comps",[len(c) for c in comps[:5]])
rm=[v for c in comps[1:] for v in c]
bmesh.ops.delete(bm,geom=rm,context='VERTS')
bmesh.ops.triangulate(bm,faces=bm.faces[:])
nm=bpy.data.meshes.new('head'); bm.to_mesh(nm)
h=bpy.data.objects.new('head',nm); bpy.context.scene.collection.objects.link(h)
h.matrix_world=o.matrix_world
print("head tris",len(nm.polygons),"verts",len(nm.vertices),"dims",tuple(h.dimensions))
bpy.ops.object.select_all(action='DESELECT'); h.select_set(True); bpy.context.view_layer.objects.active=h
bpy.ops.wm.obj_export(filepath="/home/jade/Documents/vibesong/bakeoff/remesh_spike/head_in.obj",export_selected_objects=True,export_materials=False,export_uv=False,export_normals=False,apply_modifiers=True,forward_axis='Y',up_axis='Z')
