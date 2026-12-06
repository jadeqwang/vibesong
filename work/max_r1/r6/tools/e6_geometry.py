"""Max eye camera math, outer-globe fit, limbus measurement and gaze retarget."""
from pathlib import Path
import cv2,json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
SRC='M4'
CLEANSCL=1
ROOT=Path(__file__).resolve().parents[2]
REF=ROOT.parent.parent/'assets/concepts/max_turn_r1'
EYES=[[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246],[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]]
BROWS=[[70,63,105,66,107,55,65,52,53,46],[300,293,334,296,336,285,295,282,283,276]]
def basis(sh):
    y,p,r=np.radians([sh[k] for k in ('yaw','pitch','roll')])
    back=np.array([np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p)])
    right=np.array([np.cos(y),0,-np.sin(y)])
    up=np.cross(back,right)
    return np.array([np.cos(r)*right+np.sin(r)*up,-np.sin(r)*right+np.cos(r)*up,back])
def project(x,sh):
    return ((x-sh['target'])@basis(sh)[:2].T)*[1024/sh['ortho'],-1024/sh['ortho']]+512
def unproject(xy,z,sh):
    return ((xy-512)*[sh['ortho']/1024,-sh['ortho']/1024])@basis(sh)[:2]+z[...,None]*basis(sh)[2]+sh['target']
def rotation(gaze):
    return Rotation.from_euler('YX',[gaze[1],gaze[0]],degrees=True).as_matrix()
def refs(view):
    return cv2.imread(str(REF/(view+'.png'))),np.load(ROOT/'metric/ref'/(view+'_mp.npy'))
def limbus(img,lm,i):
    # Search side arcs bordering sclera. Upper lash and lower skin carry no vote.
    c=lm[468+i*5,:2]; rad=np.linalg.norm(lm[469+i*5:473+i*5,:2]-c,axis=1).mean()
    gray=cv2.GaussianBlur(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY),(0,0),.8).astype(np.float32)
    a=np.linspace(-.6,.65,23);ang=np.r_[a,np.pi-a];d=np.array([np.cos(ang),np.sin(ang)]).T
    best=(-np.inf,None)
    dx,dy=np.meshgrid(np.arange(-7,7.1,1),np.arange(-6,6.1,1))
    centers=c+np.stack((dx.ravel(),dy.ravel()),1)
    for r in np.arange(max(4,rad*.8),rad*1.4+.1,.5):
        def sample(r):
            pts=(centers[:,None]+d[None]*r).astype(np.float32)
            return cv2.remap(gray,pts,None,cv2.INTER_LINEAR)
        a0=sample(r-2);a1=sample(r+2);s=(np.clip(a1-a0,0,100)*(a1>140)).sum(1)-np.linalg.norm(centers-c,axis=1)*1.5
        j=s.argmax()
        if s[j]>best[0]:best=(s[j],(*centers[j],r))
    return np.array(best[1])
def globe(b,tag,apply=True):
    from a_glb import DT
    g=b.g; P=b.mesh('Eyes')['primitives'][0];at=P['attributes'];xyz=b.array(at['POSITION']);uv=b.array(at['TEXCOORD_0'])
    originals=xyz.copy()
    cams=json.load(open('build/'+SRC+'_shots.json'));front=cams[0];img,lm=refs('head_front')
    atlas=[]; pupils=[];pivots=[]
    for i,nm in enumerate(('RightEye','LeftEye')):
        m=(xyz[:,0]<0) if i==0 else (xyz[:,0]>0)
        x=xyz[m].copy();cen=x.mean(0);rr=np.linalg.norm(x[:,:2]-cen[:2],axis=1)
        outer=x[rr>.012];piv=np.linalg.lstsq(np.c_[2*outer,np.ones(len(outer))],(outer*outer).sum(1),rcond=None)[0][:3]
        pivots.append(piv)
        # A planar iris inside the original corneal shoulder. Preserve the peripheral dome.
        blend=np.clip((.014-rr)/.004,0,1);blend=blend*blend*(3-2*blend)
        plane=.092+(x[:,1]-cen[1])*.08
        x[:,2]+=blend*(plane-x[:,2]);xyz[m]=x
        px=project(x,front);cx,cy,rd=limbus(img,lm,i)
        q=unproject(np.array([cx,cy]),np.array(0.),front);n=basis(front)[2]
        pupil=q+n*(.092+.08*(q[1]-cen[1])-q[2])/(n[2]-.08*n[1]);pupils.append(pupil)
        # Orthographic UVs leave the limbus circular on the flat iris and do not bake the lash.
        uv[m,0]=(i+.5+(px[:,0]-cx)/140)/2;uv[m,1]=.5+(px[:,1]-cy)/140
        yy,xx=np.mgrid[:384,:384];dx=(xx+.5-192)*140/384;dy=(yy+.5-192)*140/384
        radius=np.hypot(dx,dy)/rd
        def sample(y):
            return cv2.remap(img,(cx+dx).astype('f4'),(cy+y).astype('f4'),cv2.INTER_CUBIC)
        edge=np.zeros(img.shape[:2],'u1');cv2.fillPoly(edge,[np.round(lm[EYES[i],:2]).astype('i4')],255);edge=cv2.erode(edge,np.ones((5,5),'u1'))
        vis=cv2.remap(edge,(cx+dx).astype('f4'),(cy+dy).astype('f4'),cv2.INTER_LINEAR)/255
        col=sample(dy)*vis[:,:,None]+sample(np.abs(dy))*(1-vis[:,:,None])
        # The hidden superior arc inherits the limbus, never an eyelash or sclera.
        rim=np.clip((radius-.85)/.14,0,1)[:,:,None];col=col*(1-rim)+np.array([27,33,43])*rim
        # Max's own sclera has a warm inner canthus and a cool upper-lid shadow. Extend
        # only genuine white-of-eye samples into the hidden globe UVs.
        from scipy.ndimage import distance_transform_edt
        ori=sample(dy)
        valid=(vis>.97)&(radius>1.055)&(ori.max(2)-ori.min(2)<51)&(ori.min(2)>132)
        nearest=distance_transform_edt(~valid,return_distances=False,return_indices=True)
        if CLEANSCL:
            # r6: hidden globe = one clean sclera tone (bright median of the drawn white), drawn samples kept inside the opening
            med=np.percentile(ori[valid].reshape(-1,3),70,axis=0).astype('f4');print('E6 sclera tone',med.round())
            vv=cv2.GaussianBlur(valid.astype('f4'),(0,0),2.5)[:,:,None]
            scl=ori.astype('f4')*vv+med*(1-vv)
        else:
            scl=cv2.GaussianBlur(ori[tuple(nearest)].astype('f4'),(0,0),5)
            scl=np.where(valid[:,:,None],ori,scl)
        mix=np.clip((1.035-radius)/.065,0,1)[:,:,None]
        atlas.append(np.clip(col*mix+scl*(1-mix),0,255).astype('u1'))
        # Translate the rest origin in parent space, and update the matching inverse bind.
        nodes=g['nodes'];idx=next(j for j,v in enumerate(nodes) if v['name']==nm)
        parent={c:j for j,v in enumerate(nodes) for c in v.get('children',[])}
        def world(idx):
            node=nodes[idx];t=np.eye(4);t[:3,:3]=Rotation.from_quat(node.get('rotation',[0,0,0,1])).as_matrix()@np.diag(node.get('scale',[1,1,1]));t[:3,3]=node.get('translation',[0,0,0])
            return world(parent[idx])@t if idx in parent else t
        prev=world(idx)[:3,3]
        nodes[idx]['translation']=(np.linalg.inv(world(parent[idx]))@np.r_[piv,1])[:3].tolist()
        skin=g['skins'][0];ib=b.array(skin['inverseBindMatrices']);ib[skin['joints'].index(idx)]=np.linalg.inv(world(idx)).T.ravel()
        skin['inverseBindMatrices']=b.accessor(ib,'MAT4')
        print(nm,'pivot correction mm',((piv-prev)*1000).round(2),'front limbus px',np.round([cx,cy,rd],1))
    at['POSITION']=b.accessor(xyz,'VEC3',bounds=True);at['TEXCOORD_0']=b.accessor(uv,'VEC2')
    imgid=next(v for v in g['images'] if 'etex' in v['name'])
    data=cv2.imencode('.png',np.hstack(atlas))[1].tobytes()
    imgid['bufferView']=b.addview(data)
    # For M15 masks change just the neutral Eye positions, using the original vertex order.
    from scipy.spatial import cKDTree
    d=dict(np.load('build/'+SRC+'_base.npz'));ix=cKDTree(originals).query(d['Eyes/V'])[1];d['Eyes/V']=xyz[ix]
    np.savez('build/'+tag+'_base.npz',**d)
    pivots=np.array(pivots);pupils=np.array(pupils)
    for suffix in ('_shots','_expr_shots'):
        shots=json.load(open('build/'+SRC+suffix+'.json'))
        for sh in shots:
            v=sh['name'];img,lm=refs(v)
            if 'profile' in v or 'blink' in v: sh['gaze']=[0.,0.];continue
            target=np.array([limbus(img,lm,i)[:2] for i in range(2)])
            def err(gg):return (project(pivots+(pupils-pivots)@rotation(gg).T,sh)-target).ravel()
            fit=least_squares(err,[0,0],bounds=([-45,-52],[45,52]))
            sh['gaze']=fit.x.tolist()
            print(v,'gaze',fit.x.round(1),'iris residual mean px',round(np.linalg.norm(err(fit.x).reshape(2,2),axis=1).mean(),2))
        Path('build/'+tag+suffix+'.json').write_text(json.dumps(shots,indent=1))
