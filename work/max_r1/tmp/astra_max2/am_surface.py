"""Orthographic cast to the actual posed eye and socket, for the three-quarter aperture."""
import json,numpy as np,trimesh
from xmg_rig import Rig
class Surface:
 def __init__(self,src,pose):
  self.r=r=Rig(src,meshes=['Body','Eyes']);self.d=d=json.load(open(pose));p=dict(d['pose']);p.update({b:[*d['gaze'],0.] for b in ['LeftEye','RightEye']});self.pose=p;self.q,x=r.fk(p);self.C=(x['LeftEye']+x['RightEye'])/2
  self.P={n:r.skin(n,p) for n in r.M}
  self.tm={n:trimesh.Trimesh(P,r.M[n]['F'],process=False) for n,P in self.P.items()}
 def rays(self,uv,yaw=-16):
  a=np.radians(yaw);U=np.array([np.cos(a),0,-np.sin(a)]);N=np.array([np.sin(a),0,np.cos(a)]);V=[0,1,0]
  uv=np.asarray(uv);start=self.C+N*.1+np.outer(uv[:,0]-320,U)*.115/360-np.outer(uv[:,1]-180,V)*.115/360
  return start,np.tile(-N,(len(uv),1))
 def hit(self,uv,yaw=-16):
  start,dir=self.rays(uv,yaw);out={}
  for name,tm in self.tm.items():
   hit,ray,face=tm.ray.intersects_location(start,dir,multiple_hits=False)
   distance=np.full(len(uv),np.inf);inds=np.zeros(len(uv),int);distance[ray]=np.linalg.norm(hit-start[ray],axis=1);inds[ray]=face
   out[name]=(distance,inds)
  return out
if __name__=='__main__':
 t=Surface('../astra_guitar/build/ag14.glb','../astra_guitar/build/ag14_pose.json')
 for v in [[260,190],[290,190],[300,201],[310,200],[323,202],[334,198],[466,198],[457,200]]:
  print(v,[(k,round(a[0][0],4),a[1][0]) for k,a in t.hit([v]).items()])
