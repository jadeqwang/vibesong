import bpy, numpy as np
for o in bpy.data.objects:
    if o.type=='MESH':
        me=o.data; me.calc_loop_triangles()
        co=np.array([v.co for v in me.vertices]) if len(me.vertices)<200000 else None
        print(o.name, len(me.vertices), len(me.loop_triangles), [m.name for m in me.materials], [u.name for u in me.uv_layers], [c.name+':'+c.domain+':'+c.data_type for c in me.color_attributes], [(m.type,m.name) for m in o.modifiers], o.parent.name if o.parent else None, tuple(o.location), (co.min(0).round(3), co.max(0).round(3)) if co is not None else '')
h=bpy.data.objects['JadeHair']
print('vg',[g.name for g in h.vertex_groups])
m=h.data.materials[0]; print([(n.type,n.name, getattr(n,'image',None)) for n in m.node_tree.nodes])
print('uv range', np.array([d.uv[:] for d in h.data.uv_layers[0].data]).min(0), np.array([d.uv[:] for d in h.data.uv_layers[0].data]).max(0))
arm=bpy.data.objects['Armature']; print([ (b.name, tuple(round(x,3) for x in b.head_local)) for b in arm.data.bones if b.name in ('Head','Neck','Spine2','Spine1','LeftShoulder')], len(arm.data.bones))
# weights summary
import collections
c=collections.Counter()
for v in h.data.vertices:
    for g in v.groups:
        if g.weight>0.01: c[h.vertex_groups[g.group].name]+=1
print(c.most_common(30))
print('has custom normals', h.data.has_custom_normals, 'shape keys', h.data.shape_keys)
