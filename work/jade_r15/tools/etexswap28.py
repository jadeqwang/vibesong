# etexswap28.py (Blender) -- TAG : r25 eyes: point the eyeball image of build/TAG.blend at build/TAG_etex_final.png (clones keep the source tag's path), save, re-export the glb (texture-only loop)
import bpy, sys, os
W = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[sys.argv.index('--') + 1]; n = 0
for im in bpy.data.images:
    for sfx in ('_etex_final.png', '_tex_final.png'):
        if im.filepath.endswith(sfx): im.filepath = f'{W}/build/{TAG}{sfx}'; im.reload(); n += 1
print('ETEXSWAP28', TAG, 'images', n)
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
