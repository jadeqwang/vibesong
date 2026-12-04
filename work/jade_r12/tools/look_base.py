import bpy,sys,os
sys.path.insert(0,os.path.dirname(__file__)); import rlib
out='/home/jade/Documents/vibesong/work/jade_r12/out/base'; os.makedirs(out,exist_ok=True)
rlib.setup_scene()
bpy.data.objects['Hair001'].hide_render=True
for m in bpy.data.materials:
    if m.node_tree: rlib.toon_mat(m, flat=('EYE' in m.name or 'FACE' in m.name), thresh=0.3 if 'SKIN' in m.name else 0.45)
for n in ('Face','Body'): rlib.add_outline(bpy.data.objects[n])
face=bpy.data.objects['Face']
hz=max((face.matrix_world@v.co).z for v in face.data.vertices); print('HEADTOP',hz)
T=(0,0,1.47)
cams={'front':rlib.cam('cf',T,2.2,0,ortho=0.36),'q34':rlib.cam('cq',T,2.2,35,ortho=0.36),'side':rlib.cam('cs',T,2.2,90,ortho=0.36)}
for k,c in cams.items(): rlib.render(f'{out}/face_{k}.png',c)
for nm,kw in {'A':dict(Fcl_MTH_A=1),'joy':dict(Fcl_ALL_Joy=1),'blink':dict(Fcl_EYE_Close=1),'jaw':dict(jawOpen=1)}.items():
    rlib.set_keys(face,**kw); rlib.render(f'{out}/expr_{nm}.png',cams['q34'])
rlib.set_keys(face)
rlib.render(f'{out}/body_front.png',rlib.cam('cb',(0,0,0.8),6,0,ortho=1.8),res=(720,1080))
