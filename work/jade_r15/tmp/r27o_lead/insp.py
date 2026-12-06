import bpy
for o in bpy.data.objects:
    if o.type=='MESH' and o.name in ('Lash','Body'):
        k=o.data.shape_keys
        print('OBJ',o.name,len(o.data.vertices),[kb.name for kb in k.key_blocks][:50] if k else None, [m.type+':'+m.name for m in o.modifiers], o.parent.name if o.parent else None, [vg.name for vg in o.vertex_groups][:8])
