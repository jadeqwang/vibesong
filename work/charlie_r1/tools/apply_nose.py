from pathlib import Path
import sys,bpy,numpy as np
root=Path(__file__).resolve().parents[1];tag,region=sys.argv[-2:];b=bpy.data.objects['Body'];d=np.load(root/f'build/{tag}_{region}.npz')
m=b.data.materials[0].copy();m.name='JadeSkinPaint_'+region.title();img=bpy.data.images.load(str(root/f'build/{tag}_{region}.png'));img.pack()
next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE').image=img
idx=len(b.data.materials);b.data.materials.append(m)
for p in d['poly']:
    f=b.data.polygons[int(p)];f.material_index=idx
    for l in f.loop_indices:b.data.uv_layers.active.data[l].uv=d['uv'][l]
bpy.ops.wm.save_as_mainfile(filepath=str(root/f'build/{tag}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root/f'build/{tag}.glb'),export_morph=True,export_morph_normal=False,export_animations=False,export_skins=True,export_def_bones=False)
