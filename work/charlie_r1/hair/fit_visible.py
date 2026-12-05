"""Fit the visible hat edge, occluding its back band with the head and curls before measuring."""
from fit_cap import basis,apply_field
from score import *
from scipy.linalg import lstsq
from pathlib import Path
SIZE=512
output=W/'visible'
caps=np.load(W/'cap.npz');fringe=np.load(W/'fringe.npz');base=np.load(W.parent/'build/c44_base.npz')
v=caps['v'];tri=caps['tri'];q=fringe['v'];trif=fringe['tri'];center=v.mean(0)
cs=np.array([center+[.100*np.sin(a),-.105*np.cos(a),h] for a in np.linspace(0,2*np.pi,8,endpoint=False) for h in [-.041,.043]]+[center+[0,0,.057]])
B=basis(v,cs);F=basis(q,cs);ang=abs(np.arctan2(q[:,0],-(q[:,1]-.015)))
root=np.interp(ang,np.deg2rad([0,60,90,135,180]),[1.561,1.545,1.529,1.513,1.505])
F *= np.clip((q[:,2]-root+.027)/.031,0,1)[:,None]
delta=np.zeros_like(cs)
cams=json.load(open(W.parent/'build/c44_shots.json'))
weights=dict(head_front=4,head_q34_l=2.3,head_q34_r=2.3,head_profile_l=1.6,head_profile_r=1.6,head_q34_high=.7,head_q34_low=.7,head_high_front=.45)
static={}
def proj(c,v):
 p=project(c,v);p[:,:2]*=SIZE/1024;return p
def rim(a):
 # Occlusion may make isolated mask fragments which should not attract the edge.
 a=ndimage.binary_closing(a,iterations=2)
 return a
def bounds(a):
 out=[]
 for rr in [a,a.T]:
  k=np.flatnonzero(rr.any(1));lo=np.argmax(rr,axis=1);hi=SIZE-1-np.argmax(rr[:,::-1],axis=1);out.append((k,lo,hi))
 return out
for c in cams:
 n=c['name']
 if n not in weights:continue
 _,_,mask=reference(n);mask=cv2.resize(mask.astype('uint8'),(SIZE,SIZE),interpolation=cv2.INTER_NEAREST).astype(bool)
 depth,_,_=render(proj(c,base['Body/V']),base['Body/tri'],SIZE,SIZE)
 deriv=(proj(c,game(np.eye(3)))-proj(c,game(np.zeros((3,3)))))[:,:2]
 static[n]=(bounds(mask),depth,deriv)
for it in range(15):
 eq=[];rhs=[]
 for c in cams:
  n=c['name']
  if n not in static:continue
  target,bodydepth,deriv=static[n]
  d,idx,bary=render(proj(c,game(v+B@delta)),tri,SIZE,SIZE);fd,_,_=render(proj(c,game(q+F@delta)),trif,SIZE,SIZE)
  mask=(idx>=0)&(d>=fd)&(d>=bodydepth)
  # Row/column anchored correspondences. Each projection constrains its appropriate coordinate only.
  dims=bounds(mask)
  for axis in [0,1]:
   kk,low,high=dims[axis];kt,lt,ht=target[axis];coords=np.intersect1d(kk,kt)[2:-2:2];ax=axis # rows constrain x; columns constrain y
   for edges,targ in [(low,lt),(high,ht)]:
    ed=edges[coords];r=targ[coords]-ed;valid=abs(r)<SIZE*.18
    coord,ed,r=coords[valid],ed[valid],r[valid]
    y,x=(coord,ed) if axis==0 else (ed,coord)
    id=idx[y,x];bw=bary[y,x];bw=np.c_[1-bw.sum(1),bw];bs=(B[tri[id]]*bw[:,:,None]).sum(1)
    A=np.einsum('nk,d->nkd',bs,deriv[:,ax]).reshape(len(ed),-1)
    # A horizontal scan along flat patches is unstable (one row can span almost the whole hat).
    norm=np.abs(np.gradient(edges.astype(float)))[coord];w=np.sqrt(weights[n]/(1+np.minimum(norm,12)**2))
    w*=np.sqrt(np.minimum(1,10/np.maximum(abs(r),1)))
    eq.append(A*w[:,None]);rhs.append(r*w)
 # Smoothness terms. Deformations should remain broad approximately rigid motions of the textile panels.
 dist=np.linalg.norm(cs[:,None]-cs,axis=2);i,j=np.nonzero((dist<.13)&(np.arange(len(cs))[:,None]<np.arange(len(cs))))
 reg=np.zeros((len(i),len(cs)));reg[np.arange(len(i)),i]=1;reg[np.arange(len(i)),j]=-1;reg=np.kron(reg,np.eye(3))*100.
 idn=np.eye(delta.size)*75
 eq.extend([reg,idn]);rhs.extend([-reg@delta.flatten(),-idn@delta.flatten()])
 step=lstsq(np.vstack(eq),np.concatenate(rhs),lapack_driver='gelsy')[0].reshape(-1,3)
 delta+=np.clip(step,-.013,.013)*.60
for part,z,b in [('cap',caps,B),('fringe',fringe,F)]:
 np.savez_compressed(output/(part+'.npz'),v=z['v']+b@delta,uv=z['uv'],tri=z['tri'])
np.savez(output/'cap_field.npz',delta=delta,centres=cs)
