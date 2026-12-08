"""Read the upper shirt in the guitar cameras at common offsets from the shirt opening."""
import numpy as np,cv2
from am_review import guitar,oldg
from pathlib import Path
def measure(im,v,art):
 A=np.asarray(im).astype(float);h,w=A.shape[:2];rgb=np.median(A[:,470:500],axis=(0,1)) if art else A[0,0]
 # A separate narrow neutral sample at each row follows the textured paper tone.
 back=np.median(A[:,320:350],axis=1) if art else np.tile(rgb,(h,1))
 mask=np.max(abs(A-back[:,None]),axis=2)> (14 if art else 6)
 mask[:,325:]=False
 # Discard the few unconnected flecks on the drawing paper.
 mask=cv2.morphologyEx(mask.astype('uint8'),cv2.MORPH_CLOSE,np.ones((3,3),'uint8'))
 _,lab,st,_=cv2.connectedComponentsWithStats(mask[:173]);mask=lab==1+np.argmax(st[1:,4])
 # Absolute registered rows in the common 500 px torso crop. Use the visible V
 # at the shirt opening as a vertical landmark, since the drawing and the model
 # differ in neck length. Absolute V rows are retained for reproducibility.
 V=(115 if v=='Front' else 119) if art else (134 if v=='Front' else 135)
 rows=[V-27,V-5];spans=[int(np.ptp(np.where(mask[y])[0])+1) for y in rows]
 # Both stations lie between the collar and the armhole of the picking sleeve.
 c=(177 if v=='Front' else 171) if art else (177 if v=='Front' else 176)
 xx=[c-88,c-55];y=[int(np.where(mask[:,x])[0][0]) for x in xx];slope=round(float(np.degrees(np.arctan2(y[0]-y[1],33))),1)
 return dict(opening_y=V,rows=rows,span=spans,pick_shoulder_slope_deg=slope,stations=xx,roof_y=y)
def cap_width(model,pose,cam,row):
 from scipy.sparse import coo_matrix
 from scipy.sparse.csgraph import connected_components
 from xmg_rig import Rig
 r=Rig(model,meshes=['MaxShirt']);m=r.M['MaxShirt'];P,F=m['P'],m['F']
 _,lab=connected_components(coo_matrix((np.ones(F.size),(F.ravel(),F[:,[1,2,0]].ravel())),shape=(len(P),len(P))),directed=False)
 sleeve=np.zeros(len(P),bool)
 for k in np.unique(lab):
  group=lab==k;piece=P[group]
  if piece[:,0].min()<-.29 and piece[:,1].max()>1.25:sleeve[group]=True
 posed=r.skin('MaxShirt',pose)-cam['target'];angle=np.radians(cam['yaw'])
 u=[np.cos(angle),0.,-np.sin(angle)];depth=posed@[np.sin(angle),0.,np.cos(angle)]
 xy=np.c_[250+posed@u*470/cam['ortho'],235-posed[:,1]*470/cam['ortho']]
 panel=np.zeros((470,500),'uint8')
 for f in F[np.argsort(depth[F].mean(1))]:
  cv2.fillConvexPoly(panel,np.rint(xy[f]*16).astype('int32'),int(sleeve[f[0]]),shift=4)
 cols=np.flatnonzero(panel[row,:170]);return [int(cols.min()),int(cols.max())]
if __name__=='__main__':
 import json,sys
 key=sys.argv[1];datasets=[('ag14',oldg),(key,Path('audit')/key/'match')];out={}
 for tag,folder in datasets:
  for v,(ref,im) in guitar(folder,'torso').items():
   row=out.setdefault(v,{});row['drawing']=measure(ref,v,True);row[tag]=measure(im,v,False)
 shots=json.load(open('../astra_guitar/audit/ag14_match.json'))
 for i,(v,r) in enumerate(out.items()):
  draw=r['drawing'];seam=92 if v=='Front' else 84
  ref=np.asarray(guitar(oldg,'torso')[v][0]).astype(float)
  y=draw['rows'][1];bg=np.median(ref[y,320:350],axis=0)
  left=int(np.flatnonzero(np.max(abs(ref[y,:seam]-bg),axis=1)>14)[0])
  draw['pick_cap_x_inclusive']=[left,seam];draw['pick_cap_width_px']=seam-left+1
  for k,folder in datasets:
   base=Path('../astra_guitar/build') if k=='ag14' else Path('build')
   pose=json.loads((base/(k+'_pose.json')).read_text())['pose']
   pair=cap_width(base/(k+'.glb'),pose,shots[i],r[k]['rows'][1]);r[k]['pick_cap_x_inclusive']=pair;r[k]['pick_cap_width_px']=pair[1]-pair[0]+1
 print(json.dumps(out,indent=1));Path('audit/am_posed_shoulders.json').write_text(json.dumps(out,indent=1))
