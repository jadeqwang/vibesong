import bpy, numpy as np
me=bpy.data.objects['Body'].data; uv=me.uv_layers[0].data; out=[]
for p in me.polygons: out.append([tuple(uv[l].uv) for l in p.loop_indices])
import pickle; pickle.dump(out,open('/home/jade/Documents/vibesong/work/max_r1/r5/mo/uvpolys.pkl','wb')); print('MOUV',len(out))
