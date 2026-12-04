import bpy, numpy as np
f=bpy.data.objects['Face']; me=f.data
mi=[i for i,m in enumerate(me.materials) if 'FaceMouth' in m.name][0]
uv=me.uv_layers.active.data
vs={}
for p in me.polygons:
    if p.material_index!=mi: continue
    for li in p.loop_indices:
        vs[me.loops[li].vertex_index]=tuple(uv[li].uv)
V=np.array([list(me.vertices[i].co)+list(vs[i]) for i in vs])
for name,m in (('teeth(u<.5,v>.5)',(V[:,3]<.5)&(V[:,4]>.5)),('tongue(u>.5,v>.5)',(V[:,3]>.5)&(V[:,4]>.5)),('cavity(v<.5)',V[:,4]<.5)):
    W=V[m]; print(name,len(W),'x',W[:,0].min().round(4),W[:,0].max().round(4),'y',W[:,1].min().round(4),W[:,1].max().round(4),'z',W[:,2].min().round(4),W[:,2].max().round(4))
T=V[(V[:,3]<.5)&(V[:,4]>.5)]
h,e=np.histogram(T[:,2],bins=12); print('teeth z hist',h,e.round(4))
h,e=np.histogram(T[:,4],bins=8); print('teeth v hist',h,e.round(3))
for lo,hi in ((0.5,0.75),(0.75,1.0)):
    W=T[(T[:,4]>=lo)&(T[:,4]<hi)]; print('v',lo,hi,len(W),'z',W[:,2].min().round(4),W[:,2].max().round(4)) if len(W) else None
kb=me.shape_keys.key_blocks; print([k.name for k in kb if 'HA' in k.name or 'MTH_A' in k.name])
# lip line: skin verts near x=0 front-most around z 1.36-1.40
S=np.array([v.co[:] for v in me.vertices]); c=S[(abs(S[:,0])<0.004)&(S[:,1]<-0.06)&(S[:,2]>1.35)&(S[:,2]<1.41)]; print('centre front verts z,y',sorted(set((round(a[2],4),round(a[1],4)) for a in c))[:30])
