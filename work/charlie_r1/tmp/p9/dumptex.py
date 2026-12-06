# blender: dump the image of each JadeSkinPaint* material to tmp/p9/mat_<name>.png (and print size)
import bpy,sys
for m in bpy.data.materials:
    if not m.name.startswith('JadeSkinPaint') or not m.node_tree: continue
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE' and n.image:
            im=n.image;print('MAT',m.name,im.name,tuple(im.size));
            if m.name in ('JadeSkinPaint_Nose','JadeSkinPaint_Neck','JadeSkinPaint_Decal','JadeSkinPaint_Lip','JadeSkinPaint_Bag'):
                im2=im.copy();im2.filepath_raw=f'/home/jade/Documents/vibesong/work/charlie_r1/tmp/p9/mat_{m.name}.png';im2.file_format='PNG';im2.save()
