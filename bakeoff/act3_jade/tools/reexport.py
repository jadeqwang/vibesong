import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
for o in bpy.context.scene.objects: o.select_set(o.type in ('ARMATURE', 'MESH'))
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_animations=False,
                          export_skins=True, export_yup=True, export_apply=False, export_image_format='AUTO', export_jpeg_quality=92, export_extras=False)
