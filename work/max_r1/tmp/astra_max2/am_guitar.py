"""Aim the instrument slightly higher and transport both grips as rigid frames."""
import json,sys,numpy as np
from scipy.spatial.transform import Rotation
from xmg_rig import Rig,q2eul
from xmg_place import R_of
r=Rig(sys.argv[1],meshes=());d=json.load(open(sys.argv[2]));old=d['place'];new=json.load(open(sys.argv[3]))
rot=Rotation.from_matrix(R_of(new)@R_of(old).T)
def transform(x):return rot.apply(np.asarray(x)-old['C'])+new['C']
def unit(x):return x/np.linalg.norm(x)
def align(a,b):
 a,b=unit(a),unit(b);return Rotation.from_quat(np.r_[np.cross(a,b),1+a@b]/np.linalg.norm(np.r_[np.cross(a,b),1+a@b]))
p=d['pose'];Q,X=r.fk(p)
for side in ['Left','Right']:
 a,e,h=[side+k for k in ['Arm','ForeArm','Hand']];shoulder=X[a];wrist=transform(X[h]);ray=unit(wrist-shoulder);length=np.linalg.norm(wrist-shoulder)
 upper,fore=[np.linalg.norm(v) for v in [X[e]-shoulder,X[h]-X[e]]]
 along=(upper**2-fore**2+length**2)/(2*length)
 center=shoulder+along*ray
 reach=transform(X[e])-center
 if side=='Right':reach+=np.array([-.009,0,0])
 elbow=center+np.sqrt(upper**2-along**2)*unit(reach-ray*(reach@ray))
 qa=align(X[e]-shoulder,elbow-shoulder)*Q[a]
 qe=align(X[h]-X[e],wrist-elbow)*Q[e]
 p[a]=q2eul(Q[r.parent[a]].inv()*qa);p[e]=q2eul(qa.inv()*qe);p[h]=q2eul(qe.inv()*rot*Q[h])
for key in ['normal','tip_direction']:d['pick_frame'][key]=rot.apply(d['pick_frame'][key]).tolist()
d['pick_frame']['grip']=transform(d['pick_frame']['grip']).tolist();d['place']=new
json.dump(d,open(sys.argv[4],'w'),indent=1)
