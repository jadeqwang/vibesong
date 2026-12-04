import bpy,os
out='/home/jade/Documents/vibesong/work/jade_r12/base/tex'; os.makedirs(out,exist_ok=True)
for m in bpy.data.materials:
    if not m.node_tree: continue
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE' and n.image:
            im=n.image; p=os.path.join(out,m.name.split('N00_')[-1]+'.png'); im.filepath_raw=p; im.file_format='PNG'; im.save(); print(p)
