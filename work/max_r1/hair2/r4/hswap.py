# blender -b build/M4.blend -P hair2/r4/hswap.py -- HAIR.blend TAG : swap JadeHair, export build/TAG.glb (apply_fit's export settings) + build/TAG_base.npz (tools/export_base.py), no .blend saved
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]; HB, T = a[0], a[1]; W = '/home/jade/Documents/vibesong/work/max_r1'
old = bpy.data.objects.get('JadeHair')
if old: bpy.data.objects.remove(old)
with bpy.data.libraries.load(HB) as (s, d): d.objects = [n for n in s.objects if n == 'JadeHair']
for o in d.objects:
    bpy.context.scene.collection.objects.link(o); o.parent = bpy.data.objects['Armature']
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.object = bpy.data.objects['Armature']
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{T}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
sys.argv = ['x', '--', f'{W}/build/{T}_base.npz']
exec(open(f'{W}/tools/export_base.py').read())
print('HSWAP', T, HB)
