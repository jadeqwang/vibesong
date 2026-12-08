"""Fit two optical surfaces in the posed socket, reusing Max's iris pigment.
The same eye joints rotate the playing surfaces. The hold clip selects the
corrective and a zero weight restores the exact standing eye geometry.
"""
import io,json,sys
from pathlib import Path
import numpy as np
from PIL import Image
from am_surface import Surface
from am_eyes import acc
from xmg_rig import Rig
import xmc_glbappend2 as append
def build(src,pose,dst):
 S=Surface(src,pose);r=S.r;g=r.g
 old=next(m for m in g.J['meshes'] if m['name']=='Eyes');pr=old['primitives'][0];at=pr['attributes'];P=r.M['Eyes']['P'];F=r.M['Eyes']['F']
 m=g.J['materials'][pr['material']];ti=m['pbrMetallicRoughness']['baseColorTexture']['index'];im=g.J['images'][g.J['textures'][ti]['source']];bv=g.J['bufferViews'][im['bufferView']];start=bv['byteOffset'];atlas=Image.open(io.BytesIO(g.bin[start:start+bv['byteLength']])).convert('RGB')
 eye_tex=np.asarray(atlas);sclera=eye_tex.copy()
 for x in (192,576):
  Y,X=np.ogrid[:384,:768];rr=np.hypot(X-x,Y-192);w=np.clip((rr-60)/16,0,1)
  tone=eye_tex[192,x-90].astype(float)
  sclera=np.rint(sclera*w[:,:,None]+tone*(1-w[:,:,None])).astype('uint8')
 buf=io.BytesIO();Image.fromarray(sclera).save(buf,format='PNG')
 # Duplicate the native hemisphere at identical playing positions, with the pigment
 # removed only under the old iris. The other eye layers keep occluding it normally.
 parts=[];goals={};key='FretGaze';mname='MaxFretSclera'
 def spec(name,V,N,UV,faces,J,W,mat):
  goals[name]=V.copy()
  centres=np.stack([r.pos[r.names[i]] for i in J[:,0]])
  hidden=centres+.00001*(V-centres)
  parts.append(dict(name=name,V=hidden,N=N,UV=UV,F=faces,J=J,W=W,**mat))
 spec(mname,P,g.get(at['NORMAL']),g.get(at['TEXCOORD_0']),F,r.M['Eyes']['J'],r.M['Eyes']['W'],dict(material=dict(name='JadeEyePaintFretSclera',tex=0)))
 # Each optical disk lies behind the actual front rim and is bound to its own eye.
 # The oval's height and lateral station are calibrated against the drawn aperture.
 for side,cx,cy,rx,ry,slant,depth in [('RightEye',322.,203.,15.,21.,-.38,.059),('LeftEye',454.,200.,11.,19.,-.40,.108)]:
  knots=[(0.,0.)];faces=[];rings=8;seg=64
  for k in range(1,rings+1):
   for j in range(seg):
    theta=2*np.pi*j/seg;knots.append((k/rings*np.cos(theta),k/rings*np.sin(theta)))
    n=1+(k-1)*seg+j;nn=1+(k-1)*seg+(j+1)%seg
    if k==1:faces.append([0,nn,n])
    else:faces.extend([[n-seg,nn,n],[n-seg,nn-seg,nn]])
  kn=np.array(knots);u,v=kn.T;xy=np.c_[cx+rx*u+ry*slant*v,cy+ry*v]
  start,dirs=S.rays(xy)
  # The eye recedes into the socket toward the nose at this camera.
  ds=depth+.00014*(xy[:,0]-cx)+.00004*(xy[:,1]-cy)+.0017*(u*u+v*v)
  world=start+ds[:,None]*dirs
  p=S.pose;q,x=r.fk(p);V=q[side].inv().apply(world-x[side])+r.pos[side]
  N=np.tile(q[side].inv().apply(-dirs[0]),(len(V),1));J=np.zeros((len(V),4),int);J[:,0]=r.bi[side];W=np.zeros_like(J,float);W[:,0]=1.
  # Use the existing iris to its naturally feathered limbal edge.
  uv=np.c_[((192 if side=='RightEye' else 576)+56*u)/768,(192+56*v)/384]
  spec('MaxFretIris'+side,V,N,uv,np.array(faces),J,W,dict(material_index=pr['material']))
 from am_lid import patches
 images=[('MaxFretSclera',buf.getvalue())]
 for side,V,N,uv,F,J,W,im in patches(S):
  b=io.BytesIO();im.save(b,format='PNG');idx=len(images);images.append(('MaxFretLid'+side,b.getvalue()))
  spec('MaxFretLid'+side,V,N,uv,F,J,W,dict(material=dict(name='JadeEyePaintFretLid'+side,tex=idx)))
 tmp=Path('audit/am_optical_parts.glb')
 append.append(src,tmp,parts,images=images)
 g=Rig(tmp,meshes=()).g;clip=next(a for a in g.J['animations'] if a['name']=='Max Guitar Hold')
 idx=len(clip['samplers']);clip['samplers'].append(dict(input=clip['samplers'][0]['input'],output=acc(g,[[1.],[1.]],'SCALAR'),interpolation='STEP'))
 for nodeid,n in enumerate(g.J['nodes']):
  name=n.get('name')
  if name!='Eyes' and name not in goals:continue
  mesh=g.J['meshes'][n['mesh']];prim=mesh['primitives'][0];before=g.get(prim['attributes']['POSITION'])
  if name=='Eyes':
   j=r.M['Eyes']['J'][:,0];centre=np.stack([r.pos[r.names[i]] for i in j]);after=centre+.00001*(before-centre)
  else:after=goals[name]
  prim['targets']=[dict(POSITION=acc(g,after-before,'VEC3'))];mesh.update(weights=[0.],extras=dict(targetNames=[key]))
  clip['channels'].append(dict(sampler=idx,target=dict(node=nodeid,path='weights')))
 for mat in g.J['materials']:
  if mat.get('name','').startswith(('JadeEyePaintFretLid','JadeEyePaintFretSclera')):
   mat['pbrMetallicRoughness'].update(metallicFactor=0.,roughnessFactor=.6)
 g.save(dst)
if __name__=='__main__':build(*sys.argv[1:])
