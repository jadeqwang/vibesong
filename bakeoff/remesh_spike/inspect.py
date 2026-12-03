import bpy
bpy.ops.import_scene.gltf(filepath="/home/jade/Documents/vibesong/bakeoff/common/characters/jade_down.glb")
for o in bpy.data.objects:
    if o.type=='MESH':
        print(o.name, len(o.data.vertices), len(o.data.polygons), [m.name for m in o.data.materials], [v.name for v in o.vertex_groups][:8], tuple(round(x,2) for x in o.dimensions))
    else: print(o.name,o.type)
