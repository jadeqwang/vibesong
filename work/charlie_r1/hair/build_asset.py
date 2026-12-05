"""Build lightweight UV-preserving cap, under-cap curls, and fuller uncovered curls."""
from pathlib import Path
import bpy,bmesh,numpy as np
from mathutils import Vector
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from install import ROOTS
bpy.ops.wm.read_factory_settings(use_empty=True)
DY=float(np.load(HERE.parent/'d/wrap_wrap.npz')['dy'])
def part(name,budget):
    d=np.load(HERE/(name+'.npz'))
    verts=d['v'].copy();verts[:,1]-=DY
    tris=d['tri'].astype(np.int32)
    mesh=bpy.data.meshes.new(name)
    mesh.vertices.add(len(verts));mesh.vertices.foreach_set('co',verts.astype('f').ravel())
    mesh.loops.add(tris.size);mesh.loops.foreach_set('vertex_index',tris.ravel())
    mesh.polygons.add(len(tris));mesh.polygons.foreach_set('loop_start',np.arange(0,tris.size,3,dtype=np.int32))
    mesh.update(calc_edges=True)
    mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',d['uv'].astype('f').ravel())
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts,dist=.000018)
    bm.to_mesh(mesh);bm.free()
    ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    dec=ob.modifiers.new('Contour-preserving reduction','DECIMATE')
    dec.ratio=min(1,budget/len(mesh.polygons))
    bpy.ops.object.modifier_apply(modifier=dec.name)
    ob.select_set(False)
    mesh=ob.data
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
    mat=bpy.data.materials.new({'cap':'Charlie_Twill','fringe':'Charlie_Ringlets','crown':'Charlie_Crown'}[name])
    mat.use_nodes=True
    tree=mat.node_tree;bs=tree.nodes['Principled BSDF'];bs.inputs['Roughness'].default_value=.92
    bs.inputs['Specular IOR Level'].default_value=.18
    im=bpy.data.images.load(str(HERE/(name+'.jpg')));im.pack()
    node=tree.nodes.new('ShaderNodeTexImage');node.image=im
    tree.links.new(node.outputs['Color'],bs.inputs['Base Color'])
    mat.diffuse_color=(.45,.31,.20,1) if name=='cap' else (.04,.026,.017,1)
    mesh.materials.append(mat)
    print('ACCESSORY',name,len(mesh.vertices),len(mesh.polygons),flush=True)
    return ob
fringe=part('fringe',24000);crown=part('crown',32000);hat=part('cap',10000)
def positions(ob):
    arr=np.empty(len(ob.data.vertices)*3,dtype='f');ob.data.vertices.foreach_get('co',arr);return arr.reshape(-1,3)
def make_keys(ob,base,uncovered):
    ob.data.vertices.foreach_set('co',base.astype('f').ravel())
    ob.shape_key_add(name='Basis');off=ob.shape_key_add(name='HatOff')
    off.data.foreach_set('co',uncovered.astype('f').ravel());off.value=0.
def hidden(verts,z):
    # The hidden state has finite triangle area for importers that optimise degenerate faces.
    return np.array([0,-.012,z])+.035*(verts-verts.mean(axis=0))
# Join the two shells before creating the morph key; joining shaped meshes can silently discard targets.
crown_marker=crown.vertex_groups.new(name='_full_crown')
crown_marker.add(list(range(len(crown.data.vertices))),1.,'REPLACE')
bpy.context.view_layer.objects.active=fringe
fringe.select_set(True);crown.select_set(True);bpy.ops.object.join()
curls=fringe;curls.name='CharlieCurls'
points=positions(curls);marker=curls.vertex_groups['_full_crown']
in_crown=np.array([any(g.group==marker.index for g in v.groups) for v in curls.data.vertices])
curls.vertex_groups.remove(marker)
capped=points.copy();uncovered=points.copy()
capped[in_crown]=hidden(points[in_crown],1.516)
# An internal crown vertex under the cap sets the base max-z for Godot's morph quantisation.
top=np.argmax(np.where(in_crown,points[:,2],-np.inf))
capped[top]=[0,-.003,points[in_crown,2].max()+.001]
uncovered[~in_crown]=hidden(points[~in_crown],1.518)
make_keys(curls,capped,uncovered)
hat.name='CharlieCap';v=positions(hat);make_keys(hat,v,hidden(v,1.548))
hat.vertex_groups.new(name='Head').add(list(range(len(v))),1,'REPLACE')
# Smooth tip weights. A fixed band keeps crown, brim, centre bangs and roots on the skull.
head=curls.vertex_groups.new(name='Head');groups={n:curls.vertex_groups.new(name=n) for n in ROOTS}
x,y,z=points.T
lr=np.clip((x+.025)/.05,0,1)
back=np.clip((y+.007)/.057,0,1)
mid=np.clip(1-abs(x)/.063,0,1)
side=np.clip((abs(x)-.052)/.035,0,1)
free=((1-back)*side*np.clip((1.509-z)/.067,0,1)+back*np.clip((1.512-z)/.087,0,1))*.70
free=np.where(in_crown,0,free)
fractions={'CurlTemple.L':(1-back)*lr,'CurlTemple.R':(1-back)*(1-lr),
           'CurlNape.L':back*lr*(1-mid),'CurlNape.R':back*(1-lr)*(1-mid),'CurlNape.C':back*mid}
for i,w in enumerate(free):
    head.add([i],float(1-w),'REPLACE')
    for name,f in fractions.items():
        g=float(f[i]*w)
        if g>1e-5:groups[name].add([i],g,'REPLACE')
curls['hat_state']='HatOff 0: fringe below brim. HatOff 1: uncovered full curls.'
hat['hat_state']='HatOff 1: cap retracts inside skull.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'hair.blend'))
