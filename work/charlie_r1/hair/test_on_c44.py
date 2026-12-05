from pathlib import Path
import bpy,sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from install import install
objs=install()
for ob in objs:
    print('INSTALLED',ob.name,len(ob.data.polygons),ob.modifiers[0].object.name,list(ob.data.shape_keys.key_blocks.keys()))
bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.context.scene.objects:
    if ob.type in ('MESH','ARMATURE'): ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(HERE/'qc.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False,export_morph=True,export_morph_normal=False,export_skins=True,export_animations=False,export_def_bones=False,export_image_format='AUTO')
