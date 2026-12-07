import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/jade/Documents/vibesong/work/max_r1/build/aw4w.glb')
for o in bpy.data.objects:
    if o.type=='ARMATURE':
        print('ARM', o.name, len(o.data.bones))
        print([b.name for b in o.data.bones][:200])
body=bpy.data.objects.get('Body')
print('BODY parent', body.parent, [m.type for m in body.modifiers], 'shapekeys', len(body.data.shape_keys.key_blocks) if body.data.shape_keys else 0)
