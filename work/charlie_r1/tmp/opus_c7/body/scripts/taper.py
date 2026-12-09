"""taper.py SRC.glb OUT.glb s_low [margin_mm] [t0 t1] : shrink lower jeans legs radially toward the shin axis (bind space),
never closer than margin to body proxy skin / boots in the same angular sector."""
import sys,json
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parents[1];O=H.parents[1]/'opus_c3'
sys.path.insert(0,str(O));import glbpose
from male.xcc_glb import GLB
src,out,s_low=sys.argv[1],sys.argv[2],float(sys.argv[3]);mg=float(sys.argv[4])/1000 if len(sys.argv)>4 else .006
t0,t1=(float(sys.argv[5]),float(sys.argv[6])) if len(sys.argv)>6 else (-.1,.2)
t2,t3,se=(float(sys.argv[7]),float(sys.argv[8]),float(sys.argv[9])) if len(sys.argv)>9 else (9,10,s_low)
d=glbpose.load(src,meshes=['suit04_jeans','CharlieBody','boots_work'])
V=d['meshes']['suit04_jeans'][0]['V'].astype(np.float64).copy();V0=V.copy()
obs=np.vstack([d['meshes']['CharlieBody'][1]['V'],d['meshes']['boots_work'][0]['V']])
P=glbpose.joint_pos(d,{})
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
NA,NT=36,60
for s in ('Left','Right'):
    k,f=P[s+'Leg'],P[s+'Foot'];ax=(f-k);Lz=np.linalg.norm(ax);ax/=Lz
    e1=np.cross(ax,[0,0,1.]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1)
    def cyl(X):
        R=X-k;t=(R@ax)/Lz;q=R-np.outer(R@ax,ax);return t,np.linalg.norm(q,axis=1),np.arctan2(q@e2,q@e1),q
    sel=(np.sign(V[:,0])==(1 if s=='Left' else -1))&(V[:,1]<P[s+'Leg'][1]+.12)
    tj,rj,aj,qj=cyl(V[sel])
    so=np.sign(obs[:,0])==(1 if s=='Left' else -1);to,ro,ao,_=cyl(obs[so])
    # obstacle radius per (t,angle) bin, dilated by neighbours
    ti=lambda t:np.clip(((t+.4)/1.6*NT).astype(int),0,NT-1);ai=lambda a:((a+np.pi)/(2*np.pi)*NA).astype(int)%NA
    G=np.zeros((NT,NA));np.maximum.at(G,(ti(to),ai(ao)),ro)
    G2=G.copy()
    for dt in (-1,0,1):
        for da in (-1,0,1):G2=np.maximum(G2,np.roll(np.roll(G,dt,0),da,1))
    sc=1-(1-s_low)*sm(t0,t1,tj)+(se-s_low)*sm(t2,t3,tj)
    rmin=G2[ti(tj),ai(aj)]+mg
    rn=np.maximum(rj*sc,np.minimum(rj,rmin))
    V[np.where(sel)[0]]=V[sel]-qj+qj*(rn/np.maximum(rj,1e-9))[:,None]
mv=np.linalg.norm(V-V0,axis=1);print('moved',int((mv>1e-4).sum()),'/',len(V),'max mm %.1f mean(moved) %.1f'%(mv.max()*1000,mv[mv>1e-4].mean()*1000 if (mv>1e-4).any() else 0))
b=GLB(src);pr=next(m for m in b.J['meshes'] if m['name']=='suit04_jeans')['primitives'][0];at=pr['attributes']
old=b.get(at['POSITION']).astype(np.float64);assert np.allclose(old,V0,atol=1e-6)
F=d['meshes']['suit04_jeans'][0]['F']
def norm(v):
    _,inv=np.unique(np.round(v,6),axis=0,return_inverse=True);inv=inv.ravel()
    fn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);n=np.zeros((inv.max()+1,3))
    for c in range(3):np.add.at(n,inv[F[:,c]],fn)
    return (n/np.maximum(1e-10,np.linalg.norm(n,axis=1,keepdims=True)))[inv]
n=b.get(at['NORMAL'])+norm(V)-norm(V0);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
b.put(at['POSITION'],V);b.put(at['NORMAL'],n);b.save(out);print('ok',out)
