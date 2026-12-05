import bpy, numpy as np
lo=bpy.data.objects['Lash']; lm=lo.data; n=len(lm.vertices); print('MOCHK n',n,[k.name for k in lm.shape_keys.key_blocks][-5:])
z=np.load('/home/jade/Documents/vibesong/work/max_r1/build/mo14_lash.npz'); oc=z['ocard']>0; print('MOCHK npz V',len(z['V']),'oc',oc.sum())
for nm in ['Basis','u_mouth-open']:
    kb=lm.shape_keys.key_blocks[nm]; c=np.zeros(n*3); kb.data.foreach_get('co',c); c=c.reshape(-1,3); print('MOCHK',nm,c[oc].min(0).round(4),c[oc].max(0).round(4))
print('MOCHK uv sample', [tuple(lm.uv_layers[0].data[l].uv) for l in range(lm.loops[-1].index-2, lm.loops[-1].index+1)])
