import bpy, numpy as np
for o in bpy.data.objects:
    print('OBJ',o.name,o.type,o.parent.name if o.parent else None, len(o.data.vertices) if o.type=='MESH' else '', [m.type for m in o.modifiers], [m.name for m in o.data.materials] if o.type=='MESH' else '', tuple(round(x,3) for x in o.location), tuple(round(x,3) for x in o.scale))
a=bpy.data.objects['Armature']
for b in a.data.bones: print('BONE',b.name,b.parent.name if b.parent else None,[round(x,3) for x in (a.matrix_world@b.head_local)],[round(x,3) for x in (a.matrix_world@b.tail_local)],b.use_deform)
h=bpy.data.objects['JadeHair']; print('HG',[g.name for g in h.vertex_groups])
print([ (c.name,c.domain,c.data_type) for c in h.data.color_attributes], [u.name for u in h.data.uv_layers])
