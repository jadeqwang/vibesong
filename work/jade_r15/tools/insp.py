import bpy
for o in bpy.data.objects:
    if o.type=='MESH':
        me=o.data
        print('OBJ',o.name,len(me.vertices),len(me.polygons),'keys',len(me.shape_keys.key_blocks) if me.shape_keys else 0,'mats',[m.name for m in me.materials],'uv',[u.name for u in me.uv_layers],'vg',len(o.vertex_groups),'par',o.parent.name if o.parent else None, tuple(round(x,3) for x in o.location), 'mods',[m.type for m in o.modifiers])
    else: print('OBJ',o.name,o.type)
b=bpy.data.objects['Body']
print([k.name for k in b.data.shape_keys.key_blocks])
print([g.name for g in b.vertex_groups if not g.name.startswith('mixamorig')][:80])
for im in bpy.data.images: print('IMG',im.name,im.size[:],im.filepath, im.packed_file is not None)
for m in bpy.data.materials:
    print('MAT',m.name,[ (n.type, n.image.name if n.type=='TEX_IMAGE' and n.image else '') for n in (m.node_tree.nodes if m.node_tree else [])])
