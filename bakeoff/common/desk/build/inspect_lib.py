import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
for o in bpy.context.scene.objects:
    if o.type=='MESH':
        print(o.name, [round(v,3) for v in o.dimensions], len(o.data.polygons), [m.name for m in o.data.materials], [round(v,3) for v in o.location])
