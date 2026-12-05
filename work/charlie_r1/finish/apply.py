from pathlib import Path
import sys,json,bpy,numpy as np
root=Path(__file__).resolve().parents[1]
tag,*opts=sys.argv[sys.argv.index('--')+1:]
me=bpy.data.objects['Body'].data
def move(points,del3):
    buf=np.empty(len(points)*3,'float32')
    points.foreach_get('co',buf)
    dv=del3[:,[0,2,1]].copy();dv[:,1]*=-1
    points.foreach_set('co',buf+dv.ravel().astype('float32'))
for f in opts:
    if f=='round':
        sys.path.insert(0,str(root/'finish'))
        from round_chin import rounded
        rounded(bpy.data.objects['Body'])
    elif f=='bag':
        ids=json.loads((root/'finish/bag.json').read_text())
        mat=me.materials.find('JadeSkinPaint_Bag')
        assert mat>=0
        cn=[tuple(n.vector) for n in me.corner_normals]
        for i in ids:
            face=me.polygons[i];face.material_index=mat
            for li in face.loop_indices:
                me.uv_layers.active.data[li].uv=(.98,.5)
                cn[li]=(0,-1,0)
        me.normals_split_custom_set(cn)
    elif f=='sing':
        move(me.shape_keys.key_blocks['x_sing'].data,np.load(root/'finish/sing.npy'))
    else:
        D=np.load(root/'finish'/f)
        for points in [me.vertices]+[k.data for k in me.shape_keys.key_blocks]:move(points,D)
me.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root/f'build/{tag}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root/f'build/{tag}_raw.glb'),export_morph=True,export_morph_normal=False,export_animations=False,export_skins=True,export_def_bones=False)
