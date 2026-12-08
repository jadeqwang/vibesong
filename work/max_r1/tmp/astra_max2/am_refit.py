"""Fit a symmetric, smooth cap displacement to the four registered outlines."""
import numpy as np,json
from scipy.optimize import least_squares
from am_standing import *
from ab3b_project import project
from ab_build import GLB,ramp,primitive
from ab_rest import rotations
from scipy.spatial.transform import Rotation
from functools import partial
B=Path('../astra_body');src='audit/am27_control.glb'
cams=json.loads((B/'audit/ab2/body_cam.json').read_text())
def basis(P):
 x,y,z=P.T;a=abs(x);support=ramp((a-.084)/.033)*ramp((.335-a)/.06)*ramp((y-1.08)/.06)
 knots=[(.108,1.312,.042,.04),(.16,1.296,.042,.04),(.199,1.267,.05,.053),(.222,1.218,.053,.06),(.267,1.14,.052,.055)]
 bell=np.stack([support*np.exp(-((a-k)/w)**2-((y-h)/s)**2) for k,h,w,s in knots],1)
 depth=np.tanh((z+.032)/.039)
 terms=np.c_[bell,bell[:,:3]*depth[:,None],bell[:,:3]*depth[:,None]**2]
 return terms,np.sign(x)
def change(P,coef):
 basis_,sign=basis(P);off=basis_@coef*.001;off[:,0]*=sign
 return P+off
def edge_at(xy,edges,t,vertical):
 a=xy[edges[:,0]];b=xy[edges[:,1]];i=int(not vertical);j=1-i
 h=((a[:,i]<=t)&(b[:,i]>t))|((a[:,i]>t)&(b[:,i]<=t));a=a[h];b=b[h]
 q=a[:,j]+(b[:,j]-a[:,j])*(t-a[:,i])/(b[:,i]-a[:,i])
 return (q.min(),q.max())
def run():
 g=GLB(src);pr=primitive(g,'MaxShirt');at=pr['attributes'];J=g.get(at['JOINTS_0']);W=g.get(at['WEIGHTS_0'])
 fun=[]
 for (v,d,im,m,reg),cam in zip(registered('audit/am27/basebody'),cams):
  X,uv,F=project(g,v,'MaxShirt',reg);edges=np.unique(np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
  edges=edges[(uv[edges,1].min(1)<340)&(uv[edges,1].max(1)>208)]
  # Restrict the projection to the garment patch touched by these stations.
  ids,edges=np.unique(edges,return_inverse=True);edges=edges.reshape(-1,2); X=X[ids];uv=uv[ids];w=W[ids];j=J[ids]
  par,rot,_=rotations(g,cam['pose']);dir=np.array(cam['pos'])-cam['target'];dir/=np.linalg.norm(dir);right=np.cross([0.,1.,0.],dir);right/=np.linalg.norm(right);up=np.cross(dir,right);ang=np.deg2rad(cam['roll'])
  axes=np.stack([right*np.cos(ang)+up*np.sin(ang),-up*np.cos(ang)+right*np.sin(ang)])
  tf=np.einsum('ak,nj,njkm->nam',axes,w,rot[j])*reg[0]*1024/cam['ortho']
  phi,sign=basis(X);tf[:,:,0]*=sign[:,None]
  xx=np.where(d[282])[0];cx=round((xx.min()+xx.max())/2);half=np.ptp(xx)/2
  spans=[265,272,282,290,300,315,325];span=lambda mask,t:np.ptp(np.where(mask[t])[0])
  dx=np.rint(np.array([.50,.62,.74,.85,.91])*half).astype(int)
  if v=='side':dx=dx[dx>35]
  stations=[cx+sg*h for sg in (-1,1) for h in dx]
  low=lambda mask,t:np.where(mask[200:,t])[0][0]+200
  def measure(xy,edges,stations,spans):
   return np.r_[[edge_at(xy,edges,t,True)[0] for t in stations],[np.ptp(edge_at(xy,edges,t,False)) for t in spans]]
  calc=partial(measure,edges=edges,stations=stations,spans=spans);base=calc(uv)
  drawn=np.r_[[low(d,t)-low(m,t) for t in stations],[span(d,t)-span(m,t) for t in spans]]
  # q34 centres differ by a dozen pixels at the sleeves. Fit local slopes
  # independently of that inherited registration error.
  if v=='q34':
   h=len(dx);drawn=drawn.astype(float);drawn[:h]-=np.mean(drawn[:h]);drawn[h:2*h]-=np.mean(drawn[h:2*h])
  weights=np.r_[np.full(len(stations),.72),np.full(len(spans),1.4)]
  slope_pairs=[] if v=='side' else [(0,3),(len(dx),len(dx)+3)]
  # Fit the two shoulder slopes directly. They measure differences between
  # roof rows and should not inherit the horizontal registration offset.
  def residual(c,tf=tf,phi=phi,base=base,drawn=drawn,uv=uv,calc=calc,weights=weights,slope_pairs=slope_pairs):
   err=calc(uv+.001*np.einsum('nij,nj->ni',tf,phi@c))-base-drawn
   return np.r_[err*weights,[2.8*(err[j]-err[i]) for i,j in slope_pairs]]
  fun.append(residual)
 def cost(p):
  c=p.reshape(-1,3);return np.r_[*[f(c) for f in fun],p*.23, np.diff(c[:5],axis=0).ravel()*.2]
 fit=least_squares(cost,np.zeros(33),bounds=(-18,18),diff_step=.001,max_nfev=36)
 print('RMS before/after',np.sqrt(np.mean(cost(np.zeros(33))**2)),np.sqrt(np.mean(cost(fit.x)**2)))
 Path('am_refit.json').write_text(json.dumps(fit.x.reshape(-1,3).tolist(),indent=1))
if __name__=='__main__':run()
