import bpy, numpy as np
me = bpy.data.objects['Body'].data; mi = np.zeros(len(me.polygons), int); me.polygons.foreach_get('material_index', mi); names = [m.name for m in me.materials]
sk = np.nonzero((mi == names.index('MH_Skin')) | (mi == names.index('MH_Face')))[0]
np.savez('/home/jade/Documents/vibesong/work/max_r1/build/lp_skinpolys.npz', polys=sk, npoly=len(me.polygons)); print('LPFREEZE skin polys', len(sk))
