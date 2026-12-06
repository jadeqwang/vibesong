# tmp/p9/tip2.py -- OUT [h=.006] [p=1] [k=0] [kh=.003] [out=0] (Opus cover 9): round the V lobe WITHOUT shortening it.
# Pinna verts within h of each ear's lowest point: height above the lowest point dh -> h*(dh/h)^(1+p) (sides pulled DOWN towards
# the bottom = U instead of V, lowest point kept: fills the drawing's fuller round lobe instead of cutting it); optional small tip
# lift k*kh*t^2 (t=(kh-dh)/kh) and lateral push out*t. Delta added to basis and all shape keys.
import bpy,sys,numpy as np
from pathlib import Path
root=Path('/home/jade/Documents/vibesong/work/charlie_r1')
argv=sys.argv[sys.argv.index('--')+1:];OUT=argv[0];o=dict(a.split('=') for a in argv[1:]);g=lambda k,v:float(o.get(k,v))
Hh,Pp,K,KH,OU=g('h',.006),g('p',1),g('k',0),g('kh',.003),g('out',0)
ob=bpy.data.objects['Body'];me=ob.data;mi=[m.name for m in me.materials].index('JadeSkinPaint_Pinna')
kb=me.shape_keys.key_blocks;nv=len(me.vertices)
P0=np.empty(nv*3,'float32');kb[0].data.foreach_get('co',P0);P0=P0.reshape(-1,3).astype(float)
pv=np.zeros(nv,bool)
for p in me.polygons:
    if p.material_index==mi: pv[list(p.vertices)]=True
D=np.zeros_like(P0)
for sg in (1,-1):
    e=np.flatnonzero(pv&(np.sign(P0[:,0])==sg));Q=P0[e];dh=Q[:,2]-Q[:,2].min();m=dh<Hh
    new=Hh*(np.clip(dh/Hh,0,1))**(1+Pp);D[e,2]=m*(new-dh)
    t=np.clip((KH-dh)/KH,0,1);D[e,2]+=K*KH*t*t;D[e,0]=sg*OU*t
    print('TIP2 ear',sg,'verts',int(m.sum()),'max lower mm',round(float(-D[e,2].min()*1000),2))
D=D.astype('float32')
for pts in [me.vertices]+[k.data for k in kb]:
    buf=np.empty(nv*3,'float32');pts.foreach_get('co',buf);pts.foreach_set('co',(buf.reshape(-1,3)+D).ravel())
me.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root/f'build/{OUT}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root/f'build/{OUT}_raw.glb'),export_morph=True,export_morph_normal=False,export_animations=False,export_skins=True,export_def_bones=False)
print('TIP2 done',OUT)
