# base_prep.blend -> face-warped, face-textured head; renders a review sheet. Usage: blender -b base_prep.blend --python build_face.py -- TAG [save]
import bpy,sys,os,numpy as np,importlib
T=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,T); import rlib,warp
R='/home/jade/Documents/vibesong/work/jade_r12'
args=sys.argv[sys.argv.index('--')+1:]; tag=args[0]
out=f'{R}/out/{tag}'; os.makedirs(out,exist_ok=True)
def warp_obj(ob):
    me=ob.data; n=len(me.vertices)
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            a=np.empty(n*3,'f'); kb.data.foreach_get('co',a); a=warp.F(a.reshape(-1,3).astype('d')); kb.data.foreach_set('co',a.ravel().astype('f'))
        a=np.empty(n*3,'f'); me.shape_keys.key_blocks[0].data.foreach_get('co',a); me.vertices.foreach_set('co',a)
    else:
        a=np.empty(n*3,'f'); me.vertices.foreach_get('co',a); a=warp.F(a.reshape(-1,3).astype('d')); me.vertices.foreach_set('co',a.ravel().astype('f'))
    me.update()
face=bpy.data.objects['Face']; body=bpy.data.objects['Body']
warp_obj(face); warp_obj(body)
def shift_mat(ob,key,dz):
    me=ob.data; mi=[i for i,m in enumerate(me.materials) if key in m.name][0]
    vs=sorted({v for p in me.polygons if p.material_index==mi for v in p.vertices})
    for kb in me.shape_keys.key_blocks:
        for v in vs: kb.data[v].co.z+=dz
    for v in vs: me.vertices[v].co.z+=dz
shift_mat(face,'FaceBrow',-0.0105)
# textures: swap in painted ones if present
texdir=f'{R}/face/tex'
for m in bpy.data.materials:
    if not m.node_tree: continue
    key=m.name.split('N00_')[-1]; p=f'{texdir}/{key}.png'
    if os.path.exists(p):
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE': n.image=bpy.data.images.load(p)
if 'save' in args:
    bpy.ops.wm.save_as_mainfile(filepath=f'{R}/face/face_{tag}.blend')
# look
rlib.setup_scene()
bpy.data.objects['Hair001'].hide_render=True
for m in bpy.data.materials:
    if m.node_tree: rlib.toon_mat(m, flat=('EYE' in m.name or 'FACE' in m.name), thresh=0.25 if 'SKIN' in m.name else 0.45, soft=0.25 if 'SKIN' in m.name else 0.02, shade=(0.93,0.78,0.76) if 'SKIN' in m.name else (0.8,0.66,0.7))
for n in ('Face','Body'): rlib.add_outline(bpy.data.objects[n],thick=0.0008)
Tg=(0,0,1.465)
cams={'front':rlib.cam('cf',Tg,2.2,0,ortho=0.30),'q34':rlib.cam('cq',Tg,2.2,35,ortho=0.30),'side':rlib.cam('cs',Tg,2.2,90,ortho=0.30)}
for k,c in cams.items(): rlib.render(f'{out}/face_{k}.png',c)
ex={'sing':dict(Fcl_MTH_A=0.8),'smile':dict(Fcl_MTH_Joy=0.7,Fcl_EYE_Joy=0.35),'blink':dict(Fcl_EYE_Close=1),'O':dict(Fcl_MTH_O=1.0)}
for nm,kw in ex.items():
    rlib.set_keys(face,**kw); rlib.render(f'{out}/expr_{nm}.png',cams['q34' if nm!='smile' else 'front'])
rlib.set_keys(face)
