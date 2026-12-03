import bpy
from mathutils import Vector
bpy.ops.import_scene.gltf(filepath="/home/jade/Documents/vibesong/bakeoff/common/characters/jade_down.glb")
o=bpy.data.objects['body']; me=o.data
print("matrix",o.matrix_world.to_translation(), o.parent)
vg={g.index:g.name for g in o.vertex_groups}
import collections
dom=collections.Counter(); zs=collections.defaultdict(list)
for v in me.vertices:
    if not v.groups: continue
    g=max(v.groups,key=lambda g:g.weight); n=vg[g.group]; dom[n]+=1; zs[n].append(v.co.z)
for n,c in dom.most_common(12): print(n,c,round(min(zs[n]),3),round(max(zs[n]),3))
print([ (i,m.name, sum(1 for p in me.polygons if p.material_index==i)) for i,m in enumerate(me.materials)])
print(sorted(vg.values())[:80])
