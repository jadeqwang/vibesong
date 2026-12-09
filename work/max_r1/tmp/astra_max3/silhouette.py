"""Fit the shoulder roof with the original panel cuts and stripe grain intact."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from am_refit import basis,change,edge_at,cams
from am_standing import registered
from ab3b_project import project
from ab_build import GLB,primitive,reshape
from ab_rest import rotations

def solve():
    g=GLB('../astra_max2/build/am31.glb');pr=primitive(g,'MaxShirt')
    at=pr['attributes'];J=g.get(at['JOINTS_0']);W=g.get(at['WEIGHTS_0']);obs=[]
    for (v,d,_,m,reg),cam in zip(registered('../astra_max2/audit/am31/basebody'),cams):
        X,xy,F=project(g,v,'MaxShirt',reg);edges=np.unique(np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
        edges=edges[(xy[edges,1].min(1)<315)&(xy[edges,1].max(1)>205)]
        par,rot,_=rotations(g,cam['pose']);n=np.array(cam['pos'])-cam['target'];n/=np.linalg.norm(n)
        u=np.cross([0,1,0],n);u/=np.linalg.norm(u);up=np.cross(n,u);a=np.deg2rad(cam['roll'])
        axes=np.stack([u*np.cos(a)+up*np.sin(a),-up*np.cos(a)+u*np.sin(a)])
        tf=np.einsum('ak,nj,njkm->nam',axes,W,rot[J])*reg[0]*1024/cam['ortho']
        phi,sign=basis(X);tf[:,:,0]*=sign[:,None]
        # Ignore the inherited lateral framing offset. Compare corresponding lateral
        # stations relative to each silhouette's own centre at the protected row.
        de=np.flatnonzero(d[282]);me=np.flatnonzero(m[282]);dc=round((de[0]+de[-1])/2);mc=round((me[0]+me[-1])/2)
        for ratio in [.47,.55,.63,.7,.76,.82,.88,.92,.95]:
            for sg in [-1,1]:
                offset=round(sg*ratio*np.ptp(de)/2)
                ix=mc+offset;dx=dc+offset
                lo=lambda mask,x:np.flatnonzero(mask[202:,x])[0]+202
                # Roof slope is the observable a panel slide could not change.
                shift=lo(d,dx)-lo(m,ix)
                e=edges[(xy[edges,0].min(1)<ix+16)&(xy[edges,0].max(1)>ix-16)]
                if len(e) and lo(m,ix)>218:
                    obs.append((xy,tf,phi,e,ix,True,shift,1.0))
        for y in [254,260,266,274,282,290,300]:
            e=edges[(xy[edges,1].min(1)<y+16)&(xy[edges,1].max(1)>y-16)]
            span=lambda mask:np.ptp(np.flatnonzero(mask[y]))
            guard=y in (282,300)
            obs.append((xy,tf,phi,e,y,False,0 if guard else span(d)-span(m),14 if guard else .65))
    # Use local finite-difference edge derivatives. Re-linearise at the updated
    # silhouette to account for changing visible triangles at the rounded crest.
    c=np.zeros((11,3));I=np.eye(c.size)*.23
    def row(xy,e,t,vertical):
        val=edge_at(xy,e,t,vertical);return val[0] if vertical else val[1]-val[0]
    prepared=[]
    for xy,tf,phi,e,t,vert,delta,w in obs:
        ids,e=np.unique(e,return_inverse=True);e=e.reshape(-1,2)
        e0=row(xy[ids],e,t,vert)
        deriv=(.001*phi[ids,None,:,None]*tf[ids,: ,None,:]).reshape(len(ids),2,33)
        prepared.append((xy[ids],deriv,e,t,vert,e0+delta,w))
    for _ in range(8):
        mat=[];err=[]
        for xy,der,e,t,vert,goal,w in prepared:
            now=xy+der@c.ravel()
            val=row(now,e,t,vert);step=.12
            jac=np.array([(row(now+step*der[:,:,i],e,t,vert)-val)/step for i in range(33)])
            mat.append(w*jac);err.append(w*(goal-val))
        dc=np.linalg.lstsq(np.vstack([mat,I]),np.r_[err,-I@c.ravel()],rcond=None)[0]
        c=np.clip(c+np.clip(dc.reshape(c.shape),-6,6)*.75,-16,16)
    Path('roof_fit.json').write_text(json.dumps(c.tolist(),indent=1))
def build(src,dst):
    g=GLB(src);c=np.array(json.loads(Path('roof_fit.json').read_text()))
    for part in ('MaxBody','MaxShirt'):reshape(g,part,lambda x:change(x,c))
    g.save(dst)
if __name__=='__main__':
    if len(sys.argv)==1:solve()
    else:build(*sys.argv[1:])
