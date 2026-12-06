# tmp/p9/setmattex.py -- OUT MAT=TEX.png [MAT=TEX.png ...] : replace (pack) the image of each named material; saves build/OUT.blend + _raw.glb
import bpy,sys
from pathlib import Path
root=Path('/home/jade/Documents/vibesong/work/charlie_r1');a=sys.argv[sys.argv.index('--')+1:];OUT=a[0]
for kv in a[1:]:
    mn,tex=kv.split('=',1);m=bpy.data.materials[mn];nd=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    im=bpy.data.images.load(str(root/tex));im.pack();nd.image=im;print('SETMATTEX',mn,tex)
bpy.ops.wm.save_as_mainfile(filepath=str(root/f'build/{OUT}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root/f'build/{OUT}_raw.glb'),export_morph=True,export_morph_normal=False,export_animations=False,export_skins=True,export_def_bones=False)
print('SETMATTEX done',OUT)
