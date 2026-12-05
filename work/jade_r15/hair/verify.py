import bpy
print('VER objects',[(o.name,o.type) for o in bpy.data.objects])
o=bpy.data.objects['JadeHair']; me=o.data; me.calc_loop_triangles()
print('VER tris',len(me.loop_triangles),'verts',len(me.vertices),'mats',[m.name for m in me.materials],'uv',[u.name for u in me.uv_layers],'col',[c.name for c in me.color_attributes],'custom normals',me.has_custom_normals)
print('VER vgroups',len(o.vertex_groups),[g.name for g in o.vertex_groups][:6],'...')
un=sum(1 for v in me.vertices if not v.groups); ws=[sum(g.weight for g in v.groups) for v in me.vertices if v.groups]
print('VER unweighted verts',un,'weight sum min/max',round(min(ws),3),round(max(ws),3),'modifiers',[m.type for m in o.modifiers],'parent',o.parent)
