import bpy, numpy as np, sys
for o in bpy.data.objects:
    if o.type=='MESH': print('OBJ', o.name, len(o.data.vertices), len(o.data.polygons), [m.name for m in o.data.materials][:4], len(o.vertex_groups), o.data.shape_keys and len(o.data.shape_keys.key_blocks))
b=bpy.data.objects['Body']
print('VG', [g.name for g in b.vertex_groups][:80])
V=np.array([v.co[:] for v in b.data.vertices]); np.save(sys.argv[-1], V)
E=np.array([e.vertices[:] for e in b.data.edges]); np.save(sys.argv[-1].replace('.npy','_e.npy'), E)
