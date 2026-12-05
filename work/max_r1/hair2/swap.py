# blender -b build/m1.blend -P swap.py -- HAIR.blend|none OUT.glb : put JadeHair into the scene (never saved), export glb like tools/apply_fit.py
import bpy, sys
a=sys.argv[sys.argv.index('--')+1:]
old=bpy.data.objects.get('JadeHair')
if old: bpy.data.objects.remove(old)
if a[0]!='none':
    with bpy.data.libraries.load(a[0]) as (s,d): d.objects=[n for n in s.objects if n=='JadeHair']
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o); o.parent=bpy.data.objects['Armature']
        for md in o.modifiers:
            if md.type=='ARMATURE': md.object=bpy.data.objects['Armature']
for o in bpy.data.objects: o.select_set(o.type in ('MESH','ARMATURE'))
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('SWAPPED',a[1])
