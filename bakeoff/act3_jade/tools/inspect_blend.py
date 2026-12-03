import bpy
for o in bpy.data.objects:
    print('OBJ', o.name, o.type, o.parent.name if o.parent else None, len(o.data.vertices) if o.type=='MESH' else '', [m.type for m in o.modifiers], o.vertex_groups[:0] if o.type=='MESH' else '')
    if o.type=='ARMATURE':
        for b in o.data.bones: print('  BONE', b.name, b.parent.name if b.parent else None, tuple(round(c,3) for c in b.head_local), tuple(round(c,3) for c in b.tail_local))
