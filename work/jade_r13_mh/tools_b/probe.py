import bpy,numpy as np,json
b=bpy.data.objects['Body']; me=b.data
co=np.array([list(v.co) for v in me.vertices])
g={x.name:x.index for x in b.vertex_groups}
def grp(n,th=0.3): return np.array([v.index for v in me.vertices if any(q.group==g[n] and q.weight>th for q in v.groups)])
H=grp('Head',0.5); print('head verts',len(H),'z',co[H,2].min(),co[H,2].max(),'x',co[H,0].max(),'y',co[H,1].min(),co[H,1].max())
L=grp('lips'); print('lips',len(L),co[L].min(0),co[L].max(0))
S=grp('scalp'); print('scalp',len(S),co[S].min(0),co[S].max(0))
E=grp('ears'); print('ears',len(E),co[E].min(0),co[E].max(0))
# chin: lowest front point of head near midline in front
m=(np.abs(co[:,0])<0.005)&(co[:,1]<-0.06)&(co[:,2]>1.15); idx=np.where(m)[0]
for i in idx[np.argsort(co[idx,2])]: print('mid',i,co[i].round(4))
print('uv layers',[u.name for u in me.uv_layers])
uv=np.zeros((len(me.loops),2));me.uv_layers[0].data.foreach_get('uv',uv.ravel())
li=np.array([l.vertex_index for l in me.loops]); hm=np.isin(li,H)
print('head uv range',uv[hm].min(0),uv[hm].max(0))
print('mats',[m.name for m in me.materials], [ (o.name,[m.name for m in o.data.materials]) for o in bpy.data.objects if o.type=='MESH'])
