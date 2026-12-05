import bpy,numpy as np
def install_seam(root):
    dat=np.load(root/'profile/seam.npz');src=bpy.data.objects['Body']
    def blender(a):return np.column_stack((a[:,0],-a[:,2],a[:,1]))
    me=bpy.data.meshes.new('Charlie lip rims');me.from_pydata(blender(dat['v']).tolist(),[],dat['faces'].tolist())
    me.update();ob=bpy.data.objects.new('CharlieLipRims',me);bpy.context.scene.collection.objects.link(ob)
    ob.parent=src.parent
    mod=ob.modifiers.new('Head skinning','ARMATURE');mod.object=src.find_armature()
    for vert,inds,bary in zip(me.vertices,dat['indices'],dat['weights']):
        weights={}
        for i,b in zip(inds,bary):
            for gr in src.data.vertices[i].groups:
                name=src.vertex_groups[gr.group].name
                if name in mod.object.data.bones:weights[name]=weights.get(name,0)+b*gr.weight
        for name,w in weights.items():
            group=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name);group.add([vert.index],float(w),'REPLACE')
    for name,delta in zip(dat['names'],dat['delta']):
        key=ob.shape_key_add(name=str(name));key.data.foreach_set('co',blender(dat['v']+delta).astype('float32').ravel())
    layer=me.uv_layers.new(name='Seam')
    uv=dat['uv']
    for p in me.polygons:
        p.use_smooth=True
        for ix in p.loop_indices:layer.data[ix].uv=uv[me.loops[ix].vertex_index]
    mat=src.data.materials[0].copy();mat.name='JadeSkinPaint_LipRims'
    node=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    node.image=bpy.data.images.load(str(root/'profile/seam.png'));node.image.pack();me.materials.append(mat)
