# blender -b build/m1.blend -P r5/mo/freeze_inner.py : freeze the MakeHuman mouth-bag polygons (material MH_Inner) of the Body -> build/mo_inner.npz
import bpy, numpy as np
me = bpy.data.objects['Body'].data; mi = np.zeros(len(me.polygons), int); me.polygons.foreach_get('material_index', mi)
names = [m.name for m in me.materials]; inner = np.nonzero(mi == names.index('MH_Inner'))[0]
vs = sorted({v for p in inner for v in me.polygons[p].vertices})
np.savez('/home/jade/Documents/vibesong/work/max_r1/build/mo_inner.npz', polys=inner, verts=np.array(vs), npoly=len(me.polygons))
print('MOFREEZE inner polys', len(inner), 'verts', len(vs))
