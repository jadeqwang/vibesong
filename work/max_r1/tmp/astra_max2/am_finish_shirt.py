"""Round the shoulder cap between its control edges and give the underarm seam wearing ease."""
import sys,numpy as np
from ab_build import GLB,reshape,primitive,ramp
from ag_binary import replace_accessor
def ease(P):
 x,y,z=P.T;q=P.copy();a=abs(x)
 core=np.exp(-((a-.137)/.036)**2-((y-1.18)/.041)**2-((z-.046)/.039)**2)
 q[:,2]+=.015*core*ramp((a-.082)/.026)*ramp((z+.012)/.03)
 return q
def finish(src,dst):
 g=GLB(src);reshape(g,'MaxShirt',ease);pr=primitive(g,'MaxShirt');at=pr['attributes']
 srcattrs={n:g.get(i) for n,i in at.items()};P=srcattrs['POSITION'];N=srcattrs['NORMAL'];F=g.get(pr['indices']).reshape(-1,3)
 U,ix=np.unique(P.round(5),axis=0,return_inverse=True);avg=np.zeros_like(U)
 np.add.at(avg,ix,N);avg/=np.maximum(np.linalg.norm(avg,axis=1)[:,None],1e-9);weld=avg[ix]
 x,y,z=P.T;a=abs(x);region=ramp((a-.094)/.035)*ramp((.30-a)/.045)*ramp((y-1.11)/.07)
 # Interpolate a common geometric normal at UV splits. A cubic Hermite edge rounds
 # the outer sleeve without moving the established endpoints or its armhole stitching.
 edges=np.unique(np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
 edges=edges[(region[edges].min(1)>.001)&(np.linalg.norm(P[edges[:,0]]-P[edges[:,1]],axis=1)>.00001)]
 l,h=edges.T;D=P[h]-P[l];curve=((D*weld[h]).sum(1)[:,None]*weld[h]-(D*weld[l]).sum(1)[:,None]*weld[l])/8
 curve*=region[edges].mean(1)[:,None];curve*=np.minimum(1,.003/np.maximum(1e-9,np.linalg.norm(curve,axis=1)))[:,None]
 newpos=(P[h]+P[l])/2+curve;curN=N[h]+N[l];curN/=np.maximum(np.linalg.norm(curN,axis=1)[:,None],1e-9)
 joints=srcattrs['JOINTS_0'];weights=srcattrs['WEIGHTS_0'];jj=[];ww=[]
 for u,v in edges:
  sums=np.bincount(joints[[u,v]].ravel(),weights=weights[[u,v]].ravel(),minlength=64);ids=np.argsort(-sums)[:4];jj.append(ids);ww.append(sums[ids]/sums[ids].sum())
 new=dict(POSITION=newpos,NORMAL=curN,TEXCOORD_0=(srcattrs['TEXCOORD_0'][h]+srcattrs['TEXCOORD_0'][l])/2,JOINTS_0=jj,WEIGHTS_0=ww)
 for key,val in new.items():replace_accessor(g,at[key],np.vstack([srcattrs[key],val]))
 mids={tuple(e):len(P)+i for i,e in enumerate(edges)};out=[]
 for verts in F.tolist():
  mid=[mids.get(tuple(sorted((verts[j],verts[(j+1)%3])))) for j in range(3)];count=sum(m is not None for m in mid)
  if count==0:out.append(verts);continue
  if count==3:
   a,b,c=verts;i,j,k=mid;out.extend([(a,i,k),(i,b,j),(k,j,c),(i,j,k)]);continue
  idx=next(i for i,m in enumerate(mid) if (m is not None)==(count==1))
  a,b,c=verts[idx:]+verts[:idx];i,j,k=mid[idx:]+mid[:idx]
  out.extend([(a,i,c),(i,b,c)] if count==1 else [(c,k,j),(a,b,j),(a,j,k)])
 replace_accessor(g,pr['indices'],np.array(out).reshape(-1,1));g.save(dst)
if __name__=='__main__':finish(*sys.argv[1:])
