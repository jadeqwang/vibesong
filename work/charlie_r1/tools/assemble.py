"""Install Charlie’s two accessories and separate the engine-specific eye layers for a plain glTF viewer."""
import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
tag=sys.argv[-1]
sys.path.insert(0,str(root/'hair'))
from install import install
install()
lash=bpy.data.objects['Lash'].data
mat=lash.materials[0].copy()
mat.name='JadeLashPaint_Angled'
lash.materials.append(mat)
for f in lash.polygons:
    # 1 = profile and 2 = three-quarter. Ordinary glTF uses the eye spheres and front rim.
    kind=int(lash.uv_layers.active.data[f.loop_indices[0]].uv.x)
    if kind in (1,2):f.material_index=1
bpy.ops.wm.save_as_mainfile(filepath=str(root/f'build/{tag}.blend'))
for ob in bpy.data.objects:ob.select_set(ob.type in ('MESH','ARMATURE'))
bpy.ops.export_scene.gltf(filepath=str(root/f'build/{tag}_raw.glb'),use_selection=True,export_morph=True,export_morph_normal=False,export_animations=False,export_skins=True,export_def_bones=False)
