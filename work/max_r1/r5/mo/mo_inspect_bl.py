import bpy, numpy as np, sys
TAG=sys.argv[sys.argv.index('--')+1]
for o in bpy.data.objects:
    if o.type=='MESH':
        me=o.data; print('OBJ',o.name,len(me.vertices),len(me.polygons),[m.name for m in me.materials], [vg.name for vg in o.vertex_groups][:12], len(o.vertex_groups), [kb.name for kb in me.shape_keys.key_blocks][:3] if me.shape_keys else None, len(me.shape_keys.key_blocks) if me.shape_keys else 0)
        if o.name=='Body':
            mi=np.zeros(len(me.polygons),int); me.polygons.foreach_get('material_index',mi); print('matidx',np.bincount(mi))
            for n in ['u_mouth-open','u_mouth-retraction']:
                kb=me.shape_keys.key_blocks.get(n); 
                if kb: 
                    b=np.zeros(len(me.vertices)*3); me.shape_keys.key_blocks[0].data.foreach_get('co',b); c=np.zeros_like(b); kb.data.foreach_get('co',c); d=np.linalg.norm((c-b).reshape(-1,3),axis=1); print(n,'moved',(d>1e-4).sum(),'max',d.max())
