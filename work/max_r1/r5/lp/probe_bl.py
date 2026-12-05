import bpy, numpy as np
me = bpy.data.objects['Body'].data; print('LPMATS', [m.name for m in me.materials])
z = np.load('/home/jade/Documents/vibesong/work/max_r1/build/mo_inner.npz'); co = np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co', co); co = co.reshape(-1,3)
v = co[z['verts']]; print('LPBAG', len(z['polys']), v.min(0), v.max(0))
mi = np.zeros(len(me.polygons), int); me.polygons.foreach_get('material_index', mi); print('LPCOUNT', np.bincount(mi))
print('LPUV', len(me.uv_layers), [u.name for u in me.uv_layers])
