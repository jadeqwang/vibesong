import bpy, numpy as np
me=bpy.data.objects['Body'].data; n=len(me.vertices); kb=me.shape_keys.key_blocks
b=np.zeros(n*3); kb[0].data.foreach_get('co',b); b=b.reshape(-1,3); o=np.zeros(n*3); kb['u_mouth-open'].data.foreach_get('co',o); o=o.reshape(-1,3)
z=np.load('/home/jade/Documents/vibesong/work/max_r1/build/mo_inner.npz'); isbag=np.zeros(n,bool); isbag[z['verts']]=True
sel=np.nonzero((np.abs(b[:,0])<0.0008)&(b[:,2]>1.39)&(b[:,2]<1.43)&(b[:,1]<-0.07))[0]
for i in sel[np.argsort(-b[sel,2])]: print('MOA',i,b[i].round(4),'dz_open',round(o[i,2]-b[i,2],4),'bag',isbag[i])
for nm in ['Teeth','Tongue']:
    m=bpy.data.objects[nm].data; c=np.zeros(len(m.vertices)*3); m.vertices.foreach_get('co',c); c=c.reshape(-1,3); print('MOT',nm,c.min(0).round(4),c.max(0).round(4),[k.name for k in m.shape_keys.key_blocks])
