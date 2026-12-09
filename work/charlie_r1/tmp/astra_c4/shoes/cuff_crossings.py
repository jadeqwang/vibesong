"""Count posed 3D boot mesh edges crossing the ankle portion of the denim, using uninflated triangles."""
from ac4v import *
from scipy.spatial import cKDTree
def crossings(parts,verts,view,reverse=False):
    mats,proj,off,mask=view
    bp,jp=[apply(v,m) for v,m in zip(verts,mats)]
    boot,den=parts
    bf=boot[0]['F'];jf=den[0]['F']
    bf=bf[boot[3][bf,1].max(1)>.056]
    jf=jf[den[3][jf,1].min(1)<.235]
    if reverse:
        bp,jp=jp,bp
        bf,jf=jf,bf
    e=np.unique(np.sort(bf[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
    # The boot includes coincident UV seams; unique physical edges avoid duplicate counts there.
    ec=bp[e];key=np.round(ec,6);order=np.lexsort((key[:,:,2],key[:,:,1],key[:,:,0]),axis=1)
    keys=np.take_along_axis(key,order[:,:,None],axis=1).reshape(-1,6)
    _,keep=np.unique(keys,axis=0,return_index=True)
    e=e[keep];ec=bp[e];tri=jp[jf];ctr=tri.mean(1)
    te=cKDTree(ctr);ee=ec.mean(1);br=np.linalg.norm(ec[:,1]-ec[:,0],axis=1)/2
    rr=np.linalg.norm(tri-ctr[:,None],axis=2).max(1)
    pairs=te.query_ball_point(ee,br+rr.max()+1.e-6)
    a=np.repeat(np.arange(len(pairs)),[len(x) for x in pairs]);b=np.concatenate(pairs).astype(int)
    ok=np.linalg.norm(ee[a]-ctr[b],axis=1)<br[a]+rr[b]+1.e-6;a=a[ok];b=b[ok]
    t=tri[b];origin=ec[a,0];direction=ec[a,1]-origin
    e1=t[:,1]-t[:,0];e2=t[:,2]-t[:,0]
    dot=lambda x,y:np.einsum('ij,ij->i',x,y)
    p=np.cross(direction,e2);det=dot(e1,p);ok=abs(det)>1.e-14
    inv=1/np.where(ok,det,1)
    d=origin-t[:,0];u=dot(d,p)*inv;q=np.cross(d,e1);v=dot(direction,q)*inv;l=dot(e2,q)*inv
    sel=ok&(u>1.e-5)&(v>1.e-5)&(u+v<1-1.e-5)&(l>1.e-5)&(l<1-1.e-5)
    return np.unique(e[a[sel]].reshape(-1)),int(np.unique(a[sel]).size)
if __name__=='__main__':
    c=Cuff();params=json.loads((HERE/'ac4v_last.json').read_text());stats={}
    for j,(parts,views) in enumerate(c.models):
        for name,v in [('baseline',[p[0]['V'] for p in parts]),('ac4v',c.deform(parts,params))]:
            stats[str(j)+name]=[crossings(parts,v,view)[1] for view in views]
    print(json.dumps(stats,indent=1))
