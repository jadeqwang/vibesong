# blender -b build/h9.blend -P swap.py -- HAIR.blend OUT.glb : swap JadeHair in the scene (never saved), export glb exactly like tools/apply_fit.py
import bpy, sys
a=sys.argv[sys.argv.index('--')+1:]
old=bpy.data.objects.get('JadeHair'); bpy.data.objects.remove(old)
with bpy.data.libraries.load(a[0]) as (s,d): d.objects=[n for n in s.objects if n=='JadeHair']
for o in d.objects:
    bpy.context.scene.collection.objects.link(o); o.parent=bpy.data.objects['Armature']
    for md in o.modifiers:
        if md.type=='ARMATURE': md.object=bpy.data.objects['Armature']
for o in bpy.data.objects: o.select_set(o.type in ('MESH','ARMATURE'))
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format="AUTO", **({"export_vertex_color": "ACTIVE", "export_all_vertex_colors": False} if "o24" in bpy.data.objects["Body"].data.color_attributes else {}))
import os
if os.environ.get('SAVE8'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE8'], copy=True)
print('SWAPPED',a[1])
