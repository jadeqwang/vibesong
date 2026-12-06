# tmp/p9/normsmooth.py -- OUT box=x0,x1,y0,y1,z0,z1 (GODOT m) [it=3] [fade=.004] : smooth CUSTOM normals in a box without moving verts:
# per vertex mean of its corner normals (removes split-normal seams), then 'it' rounds of neighbour averaging, blended by the box weight.
import bpy,sys,numpy as np
from pathlib import Path
root=Path('/home/jade/Documents/vibesong/work/charlie_r1')
a=sys.argv[sys.argv.index('--')+1:];OUT=a[0];o=dict(x.split('=') for x in a[1:]);g=lambda k,v:float(o.get(k,v))
bx=[float(v) for v in o['box'].split(',')]
ob=bpy.data.objects['Body'];me=ob.data;nv=len(me.vertices)
P=np.array([v.co[:] for v in me.vertices]);G=np.c_[P[:,0],P[:,2],-P[:,1]]
dist=np.zeros(nv)
for i in range(3): dist=np.maximum(dist,np.maximum(bx[2*i]-G[:,i],G[:,i]-bx[2*i+1]).clip(0))
w=np.clip(1-dist/g('fade',.004),0,1)
old=np.array([c.vector[:] for c in me.corner_normals]);lv=np.array([l.vertex_index for l in me.loops])
VN=np.zeros((nv,3));np.add.at(VN,lv,old);VN/=np.maximum(np.linalg.norm(VN,axis=1),1e-9)[:,None]
E=np.array([e.vertices[:] for e in me.edges]);deg=np.bincount(E.ravel(),minlength=nv).astype(float)
for _ in range(int(g('it',3))):
    S=np.zeros_like(VN);np.add.at(S,E[:,0],VN[E[:,1]]);np.add.at(S,E[:,1],VN[E[:,0]])
    M=(VN+S)/(1+deg)[:,None];M/=np.maximum(np.linalg.norm(M,axis=1),1e-9)[:,None];VN=np.where((w>0)[:,None],M,VN)
new=old*(1-w[lv])[:,None]+VN[lv]*w[lv][:,None];new/=np.maximum(np.linalg.norm(new,axis=1),1e-9)[:,None]
me.normals_split_custom_set([tuple(x) for x in new]);print('NORMSMOOTH verts',int((w>0).sum()),'max change deg',round(float(np.degrees(np.arccos(np.clip((new*old).sum(1),-1,1))).max()),1))
bpy.ops.wm.save_as_mainfile(filepath=str(root/f'build/{OUT}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root/f'build/{OUT}_raw.glb'),export_morph=True,export_morph_normal=False,export_animations=False,export_skins=True,export_def_bones=False)
print('NORMSMOOTH done',OUT)
