"""Trace residual sing-only oral surfaces and relax stretched commissure quads in x_sing."""
from pathlib import Path
import sys,numpy as np,json,cv2
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'hair'))
from score import render,project
d=np.load(root/'build/ast802_base.npz');V=d['Body/V'];T=d['Body/tri'];poly=d['Body/tri_poly'];mat=d['Body/tri_mat'];keys=d['Body/keys'];names=list(d['Body/key_names']);k=names.index('x_sing');P=keys[k].astype(float)
shots=json.load(open(root/'build/ast802_expr_shots.json'));deep={381,454,466,475};vis=0;corners=set()
def mask(sh):
    pose=V.copy()
    for k,w in sh.get('shapes',{}).items():
        if k in names:pose+=w*(keys[names.index(k)]-keys[0])
    q=project(sh,pose);q2=q[T,:2];a=q2[:,1]-q2[:,0];b=q2[:,2]-q2[:,0];keep=np.flatnonzero(a[:,0]*b[:,1]-a[:,1]*b[:,0]<0)
    _,idx,_=render(q,T[keep])
    return np.where(idx<0,-1,keep[np.maximum(idx,0)])
for sh in json.load(open(root/'build/ast802_shots.json'))+shots:
    idx=mask(sh);s=sh['name']
    if 'sing' not in s:
        vis+=int(np.sum((idx>=0)&np.isin(poly[idx],list(deep))))
        continue
    pick=np.load(root/f'finish/{s}_pick.npz');x,y,X,Y=pick['box']
    cr=idx[y:Y,x:X];yy,xx=np.indices(cr.shape)
    # Inner corners in both frozen drawings. Triangles must be lip surface and elongated specifically by this morph.
    if 'front' in s:
        parts=(((xx-48)/11)**2+((yy-42)/14)**2<1)|(((xx-132)/12)**2+((yy-45)/16)**2<1)
    else:
        parts=(((xx-61)/7)**2+((yy-39)/11)**2<1)|(((xx-130)/9)**2+((yy-48)/14)**2<1)
    tm=np.unique(cr[parts&(cr>=0)&np.isin(mat[cr],[4,7])])
    for tr in tm:
        vv=T[tr]
        if np.ptp(P[vv,1])>.0045 and np.ptp(P[vv,1])>2.2*np.ptp(V[vv,1]):corners.add(int(poly[tr]))
assert vis==0,('deep polygons exposed outside sing',vis)
sel=np.unique(T[np.isin(poly,list(corners))]);interior=np.unique(T[(mat==7)|(mat==4)])
edges=np.unique(np.sort(T[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
# Relax already stretched geometry only in the sing key. Keep adjacent outer lip and neutral contact topology intact.
S=P.copy();weights=np.zeros(len(V));weights[sel]=1
for it in range(8):
    n=np.zeros_like(S);num=np.zeros(len(V))
    for a,b in [edges.T,edges.T[::-1]]:
        w=1/np.maximum(.001,np.linalg.norm(V[a]-V[b],axis=1));np.add.at(n,a,w[:,None]*S[b]);np.add.at(num,a,w)
    diff=n/np.maximum(1,num)[:,None]-S
    S+=.40*weights[:,None]*diff
D=S-P;D[:,2]-=.001*weights
mag=np.linalg.norm(D,axis=1);D*=np.minimum(1,.0024/np.maximum(mag,1e-9))[:,None]
np.save(root/'finish/sing.npy',D)
(root/'finish/bag.json').write_text(json.dumps(sorted(deep)))
print('deep bag closed visibility',vis,'corner polygons',len(corners),'posed vertices',len(sel))
