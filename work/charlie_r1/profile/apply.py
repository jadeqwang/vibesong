"""Apply one or more Godot-space sculpt deltas without changing expression offsets."""
import bpy,sys,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
tag,*files=sys.argv[sys.argv.index('--')+1:]
body=bpy.data.objects['Body'].data
if 'seam' in files:
    sys.path.insert(0,str(root/'profile'))
    from install_seam import install_seam
    install_seam(root)
if 'pinna' in files:
    patch=np.load(root/'profile/pinna.npz')
    mat=body.materials[0].copy();mat.name='JadeSkinPaint_Pinna';body.materials.append(mat)
    node=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    node.image=bpy.data.images.load(str(root/'profile/pinna.png'));node.image.pack()
    uv=body.uv_layers.active.data
    for index in patch['polys']:
        p=body.polygons[index];p.material_index=len(body.materials)-1
        for loop in p.loop_indices:uv[loop].uv=patch['uv'][loop]
if 'tone' in files:
    m=bpy.data.materials['JadeSkinPaint']
    nd=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    nd.image=bpy.data.images.load(str(root/'profile/jaw_skin.png'));nd.image.pack()
delta=sum((np.load(root/'profile'/f) for f in files if f.endswith('.npy')),np.zeros((len(body.vertices),3)))
delta=delta[:,[0,2,1]];delta[:,1]*=-1
delta=delta.astype('float32').ravel()
for points in [body.vertices]+[k.data for k in body.shape_keys.key_blocks]:
    buf=np.empty_like(delta);points.foreach_get('co',buf);points.foreach_set('co',buf+delta)
body.update()
if 'lip_profile.npy' in files:
    rim=bpy.data.objects['CharlieLipRims'].data
    offset=np.load(root/'profile/rim_shift.npy')[:,[0,2,1]].copy()
    offset[:,1]*=-1
    for points in [rim.vertices]+[key.data for key in rim.shape_keys.key_blocks]:
        a=np.empty(len(points)*3,'float32');points.foreach_get('co',a);points.foreach_set('co',a+offset.astype('float32').ravel())
    rim.update()
if 'planes' in files:
    nr=np.load(root/'profile/jaw_norm.npy')[:,[0,2,1]].copy();nr[:,1]*=-1
    body.normals_split_custom_set(nr.tolist())
lash=bpy.data.objects['Lash'].data
if len(lash.materials)==1:
    mat=lash.materials[0].copy();mat.name='JadeLashPaint_Angled';lash.materials.append(mat)
    for face in lash.polygons:
        if int(lash.uv_layers.active.data[face.loop_indices[0]].uv.x) in (1,2):face.material_index=1
bpy.ops.wm.save_as_mainfile(filepath=str(root/f'build/{tag}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root/f'build/{tag}_raw.glb'),export_morph=True,export_morph_normal=False,export_animations=False,export_skins=True,export_def_bones=False)
