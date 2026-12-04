import bpy,os,numpy as np
out='/home/jade/Documents/vibesong/work/jade_r12/base/uv'; os.makedirs(out,exist_ok=True)
f=bpy.data.objects['Face']; me=f.data
uv=me.uv_layers.active.data
names=[m.name for m in me.materials]
import json
info={}
from collections import defaultdict
tris=defaultdict(list)
for p in me.polygons:
    tris[names[p.material_index]].append(([tuple(uv[l].uv) for l in p.loop_indices],[tuple(me.vertices[v].co) for v in p.vertices]))
for n,t in tris.items():
    P=np.array([c for _,cs in t for c in cs]); U=np.array([c for us,_ in t for c in us])
    info[n]=dict(n=len(t),pmin=P.min(0).round(4).tolist(),pmax=P.max(0).round(4).tolist(),uvmin=U.min(0).round(3).tolist(),uvmax=U.max(0).round(3).tolist())
    print(n,info[n])
np.save(out+'/face_tris.npy',np.array([(names.index(n),)+tuple(np.array(us).ravel())+tuple(np.array(cs).ravel()) for n,t in tris.items() for us,cs in t if len(us)==3]))
json.dump(names,open(out+'/names.json','w'))
b=bpy.data.objects['Body']; 
for vg in ('J_Bip_C_Head','J_Bip_C_Neck'):
    print(vg, vg in b.vertex_groups, vg in f.vertex_groups)
print('face vgroups',[g.name for g in f.vertex_groups][:20])
