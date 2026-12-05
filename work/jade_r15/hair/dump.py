import bpy, numpy as np, sys
out=sys.argv[sys.argv.index('--')+1]
d={}
for n in ('JadeHair','Body','Eyes'):
    o=bpy.data.objects[n]; me=o.data; me.calc_loop_triangles()
    v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',v)
    t=np.zeros(len(me.loop_triangles)*3,dtype=np.int32); me.loop_triangles.foreach_get('vertices',t)
    d[n+'_v']=v.reshape(-1,3); d[n+'_t']=t.reshape(-1,3)
h=bpy.data.objects['JadeHair']; me=h.data
c=np.zeros(len(me.vertices)*4); me.color_attributes['Flow'].data.foreach_get('color',c); d['flow']=c.reshape(-1,4)
uv=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); d['uv']=uv.reshape(-1,2)
names=[g.name for g in h.vertex_groups]; W=np.zeros((len(me.vertices),len(names)),dtype=np.float32)
for v in me.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
d['W']=W; d['names']=np.array(names)
np.savez(out,**d)
