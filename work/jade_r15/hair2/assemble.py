# blender -b -P assemble.py -- TAG : out/TAG_hair.npz + out/TAG_alpha.png -> out/TAG_hair.blend (object JadeHair, material JadeHairAlpha, UVMap + UVAlpha, Flow, groups, custom normals, Armature modifier)
import bpy, sys, numpy as np
H2='/home/jade/Documents/vibesong/work/jade_r15/hair2'; TAG=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
Z=np.load(f'{H2}/out/{TAG}_hair.npz'); V=Z['V']; F=Z['F']
me=bpy.data.meshes.new('JadeHair'); me.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in F]); me.update()
lv=np.zeros(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lv); assert (lv.reshape(-1,3)==F).all()
u1=me.uv_layers.new(name='UVMap'); u1.data.foreach_set('uv',Z['UV'].reshape(-1).astype(np.float64))
ca=me.color_attributes.new('Flow','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.concatenate([Z['Flow'],np.ones((len(V),1))],1).reshape(-1).astype(np.float64)); me.color_attributes.active_color=ca; me.color_attributes.render_color_index=0
for p in me.polygons: p.use_smooth=True
me.normals_split_custom_set([tuple(x) for x in Z['LN'].reshape(-1,3)])
o=bpy.data.objects.new('JadeHair',me); bpy.context.scene.collection.objects.link(o)
W=Z['W']
for gi,g in enumerate(Z['G']):
    vg=o.vertex_groups.new(name=str(g)); nz=np.nonzero(W[:,gi]>0)[0]
    for i in nz: vg.add([int(i)],float(W[i,gi]),'REPLACE')
import os
if not os.environ.get('NOARM'): o.modifiers.new('Armature','ARMATURE')
img=bpy.data.images.load(f'{H2}/out/{TAG}_alpha.png'); img.pack()
m=bpy.data.materials.new('JadeHairAlpha'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(0.03,0.027,0.027,1); b.inputs['Roughness'].default_value=0.6
vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Flow'
tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=img; 
mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.0
nt.links.new(tx.outputs['Color'],mx.inputs[6]); nt.links.new(vc.outputs['Color'],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
nt.links.new(tx.outputs['Alpha'],b.inputs['Alpha'])
try: m.surface_render_method='DITHERED'
except Exception: pass
me.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=f'{H2}/out/{TAG}_hair.blend'); print('ASSEMBLED',TAG,len(V),len(F))
