import bpy
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Lash',): bpy.data.objects.remove(o)
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath='/home/jade/Documents/vibesong/work/jade_r15/log/only_lash.glb', export_format='GLB', use_selection=True, export_yup=True, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False)
