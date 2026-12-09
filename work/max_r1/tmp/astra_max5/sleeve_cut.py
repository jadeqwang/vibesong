"""Split the sleeve triangles at a smooth set-in armhole and chart each side separately."""
import json
from pathlib import Path
import sys
import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from ab_build import primitive, ramp, transformed_normals
from ab_fabric import image_ref, write
from shirtparts import load, SLEEVE, BODY, posed
from xmg_rig import Rig

def coordinates(P, F, L, trial):
    body = np.isin(L, BODY)
    rim_dist = cKDTree(P[body]).query(P)[0]
    rim = np.isin(L, SLEEVE) & (rim_dist < 1e-5)
    q = np.zeros((len(P), 3))
    for sign in (-1,1):
        side = sign*P[:,0]>0
        ring = P[rim & side]
        center = (ring.min(0)+ring.max(0))/2
        def polar(V):
            u = sign*(V[:,0]-center[0])
            return np.degrees(np.arctan2(V[:,1]-center[1]+.76*u,V[:,2]-center[2]-.08*u))
        theta = polar(ring)
        order = np.argsort(theta)
        t, picked = np.unique(np.round(theta[order],4),return_index=True)
        x = sign*ring[order[picked],0]
        spline = PchipInterpolator(np.r_[t-360,t,t+360], np.tile(x,3))
        a = polar(P[side])
        # Bottom station and its tangent stay on the old hand-sewn armhole.
        # The smooth plateau covers both incident sides of the underarm point.
        knots = [-180,-149,-119,-87,-65,-34,0,27,57,87,116,146,180]
        mm = [11,7,0,0,3,22,39,39,34,25,18,12,11] if trial==1 else [12,6,0,0,3,24,46,45,32,21,15,12,12]
        offset = PchipInterpolator(knots,mm)(a)/1000
        longitudinal = (sign*P[side,0]-spline(a))/.78
        longitudinal[np.abs(longitudinal)<.00004]=0
        q[side]=np.c_[longitudinal,offset,longitudinal-offset]
    return q

def flatten(P, trial):
    # Take the forward swell out of the cap, away from the lateral silhouette.
    x,y,z=P.T
    center_y=1.246-.74*(np.abs(x)-.16)
    window = ramp((np.abs(x)-.104)/.045)*ramp((.267-np.abs(x))/.054)
    swell=np.exp(-((y-center_y)/.055)**2)*ramp((z-.005)/.042)
    result=P.copy()
    result[:,2]-=window*swell*(.0035 if trial==1 else .005)
    return result

def replace(g, ai, arr):
    meta=g.J['accessors'][ai]
    # Point existing accessor to a fresh, aligned view; never write past the old view.
    shape=g.get(ai)
    val=np.ascontiguousarray(arr.reshape(-1,shape.shape[1]),dtype=shape.dtype)
    data=val.tobytes()
    g.bin.extend(b'\0'*(-len(g.bin)%4))
    previous=g.J['bufferViews'][meta['bufferView']]
    view=dict(buffer=0,byteOffset=len(g.bin),byteLength=len(data))
    if 'target' in previous:view['target']=previous['target']
    meta.update(bufferView=len(g.J['bufferViews']),byteOffset=0,count=len(val))
    g.J['bufferViews'].append(view)
    g.bin.extend(data);g.bin.extend(b'\0'*(-len(g.bin)%4))
    g.J['buffers'][0]['byteLength']=len(g.bin)
    if 'min' in meta:meta.update(min=val.min(0).tolist(),max=val.max(0).tolist())

def build(src,dst,trial,atlas):
    g,P,F,L=load(src);P=P.astype(float);r=Rig(src,meshes=['MaxShirt'])
    # Template rim fixes the cut for both models and all accepted forearm variants.
    _,template,_,_=load('../opus_max4/build/om42a.glb')
    q=coordinates(template,F,L,trial)
    pr=primitive(g,'MaxShirt');a=pr['attributes']
    arr={k:g.get(i) for k,i in a.items()}
    active=np.isin(L,(*BODY,*SLEEVE))
    arr['NORMAL'][active]=transformed_normals(P[active],arr['NORMAL'][active],lambda x:flatten(x,trial))
    fitted=flatten(P[active],trial)
    flatten_mm=float(np.linalg.norm(fitted-P[active],axis=1).max()*1000)
    P[active]=fitted;arr['POSITION']=P
    pose=json.loads(Path('../astra_body/audit/ab2/body_cam.json').read_text())[0]['pose']
    mats=r.mats(pose)
    joint=arr['JOINTS_0'];w=arr['WEIGHTS_0']
    def blended(j,wt):return (mats[j]*wt[...,None,None]).sum(axis=-3)
    pPos=(blended(joint,w)@np.c_[P,np.ones(len(P))][...,None])[:,:3,0]
    sleeve=np.isin(L,SLEEVE)
    # Avoid a shadow line at the old UV weld once both sides carry torso fabric.
    body=np.flatnonzero(np.isin(L,BODY));sl=np.flatnonzero(sleeve)
    dist,nearest=cKDTree(P[body]).query(P[sl]);both=dist<1e-5
    for s,b in zip(sl[both],body[nearest[both]]):
        k=float(ramp(q[s,1]/.006))
        if not k:continue
        ns,nb=arr['NORMAL'][[s,b]]
        m=ns+nb;m/=max(np.linalg.norm(m),1e-12)
        for i,n in ((s,ns),(b,nb)):
            n=(1-k)*n+k*m;arr['NORMAL'][i]=n/max(np.linalg.norm(n),1e-12)
    out={k:[] for k in arr};faces=[];facepart=[];cache={}
    def vertex(i,j,t,chart):
        if t<1e-7:j=i;t=0.
        elif t>1-1e-7:i=j;t=0.
        if j<i:i,j,t=j,i,1-t
        key=(i,j,chart)
        if key in cache:return cache[key]
        data={k:(1-t)*v[i]+t*v[j] for k,v in arr.items()}
        if i!=j:
            bag=np.bincount(np.r_[joint[i],joint[j]],weights=np.r_[(1-t)*w[i],t*w[j]],minlength=len(mats))
            jj=np.argsort(-bag,kind='stable')[:4];ww=bag[jj]/bag[jj].sum()
            M=blended(jj,ww);target=(1-t)*pPos[i]+t*pPos[j]
            data.update(JOINTS_0=jj,WEIGHTS_0=ww,POSITION=np.linalg.solve(M[:3,:3],target-M[:3,3]))
            data['NORMAL']/=np.linalg.norm(data['NORMAL'])
        uv=data['TEXCOORD_0'].copy()
        uv[0]=(uv[0]+chart)/2
        data['TEXCOORD_0']=uv
        idx=len(out['POSITION']);cache[key]=idx
        for k in arr:out[k].append(data[k])
        return idx
    splits=0
    for face in F:
        if not sleeve[face[0]]:
            faces.append([vertex(i,i,0,0) for i in face]);facepart.append(0 if L[face[0]] in BODY else 2);continue
        d=q[face,2]
        # Retain triangles on a stationary seam in the sleeve chart.
        if np.min(d)>=-1e-7 or np.max(d)<=1e-7:
            chart=int(np.max(d)>1e-7)
            faces.append([vertex(i,i,0,chart) for i in face]);facepart.append(chart);continue
        splits+=1
        for chart in (0,1):
            sign=1 if chart else -1
            poly=[]
            for a_,b in zip(face,np.roll(face,-1)):
                h=q[a_,2];v=q[b,2]
                if sign*h>=0:poly.append(vertex(a_,a_,0,chart))
                if h*v<0:poly.append(vertex(a_,b,h/(h-v),chart))
            poly=list(dict.fromkeys(poly))
            for k in range(1,len(poly)-1):
                faces.append([poly[0],poly[k],poly[k+1]]);facepart.append(chart)
    for k,i in a.items():replace(g,i,np.array(out[k]))
    replace(g,pr['indices'],np.array(faces));write(g,image_ref(g,'MaxShirt'),cv2.imread(atlas));g.save(dst)
    name=Path(dst).stem
    np.save('tmp/sleeve_'+name+'_panels.npy',np.array(facepart,dtype=np.uint8))
    print(name,dict(crossed=splits,vertices=len(out['POSITION']),triangles=len(faces),flat_mm=flatten_mm))
if __name__=='__main__':build(sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4])
