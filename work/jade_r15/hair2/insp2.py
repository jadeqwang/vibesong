import bpy
arm=bpy.data.objects['Armature']
print('SPRING', [(b.name,b.use_deform,b.parent.name if b.parent else None) for b in arm.data.bones if 'Spring' in b.name][:6], sum('Spring' in b.name for b in arm.data.bones))
print('HEADB', arm.data.bones['Head'].use_deform)
for o in bpy.data.objects:
    if o.type=='MESH': print('OBJ',o.name,[m.type for m in o.modifiers], len(o.vertex_groups))
