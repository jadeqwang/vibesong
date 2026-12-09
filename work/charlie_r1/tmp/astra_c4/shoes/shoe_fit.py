"""Fit the last in all four fixed cameras. All editable dimensions are applied to the shared footwear mesh."""
import ctypes
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d

HERE = Path(__file__).resolve().parent
OPUS = HERE.parents[1] / 'opus_c3'
sys.path.insert(0, str(OPUS))
from camlib import cam_axes
import glbpose
from male.xcc_glb import GLB

BASE = OPUS/'build/oc02.glb'
shots = json.loads((OPUS/'tmp/all8boot.json').read_text())[:4]
ref_class = np.load(OPUS/'seg_body_turn.npz')['cls']
crops = [item['crop'] for item in json.loads((OPUS/'xcc_cam2.json').read_text())]
def mix(p, r):
    return np.einsum('nk,nkij->nij',p['W'],r[p['J']])
def apply(v,m):
    return np.einsum('nij,nj->ni',m[:,:3,:3],v)+m[:,:3,3]
def smooth(lo,hi,v):
    t=np.clip((v-lo)/(hi-lo),0.,1.)
    return t*t*(3-2*t)
def norm(v,f):
    _,inv=np.unique(np.round(v,6),axis=0,return_inverse=True)
    inv=inv.ravel()
    face=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    n=np.zeros((inv.max()+1,3))
    for k in range(3):
        np.add.at(n,inv[f[:,k]],face)
    return (n/np.maximum(1e-10,np.linalg.norm(n,axis=1,keepdims=True)))[inv]
def raster(uv,f,h,w):
    uv=np.ascontiguousarray(uv,'f');f=np.ascontiguousarray(f,'i')
    t=np.full((h,w),-1,'i');bc=np.zeros((h,w,3),'f');z=np.full((h,w),-1e9,'f')
    fn=ctypes.CDLL(str(OPUS/'ac_raster.so')).raster
    fn(w,h,len(f),*[x.ctypes.data_as(ctypes.c_void_p) for x in (uv,f,t,bc,z)])
    return z

class Fit:
    def __init__(self,path=BASE):
        self.model=model=glbpose.load(str(path),meshes=['boots_work','suit04_jeans'])
        self.boot=model['meshes']['boots_work'][0]
        denim=model['meshes']['suit04_jeans'][0]
        # Use the same last coordinates as ac17_sole for correct sole/upper correspondence.
        pose=json.loads((OPUS/'build/ac_body4_shots.json').read_text())[0]['pose']
        self.m=mix(self.boot,glbpose.bone_mats(model,pose))
        self.inv=np.linalg.inv(self.m)
        self.q=apply(self.boot['V'],self.m)
        self.feet=[]
        for side in (-1,1):
            foot=np.array([side*.25,0,.968]);foot/=np.linalg.norm(foot)
            lat=np.array([foot[2],0,-foot[0]])
            origin=np.array([side*.137,0,-.013])
            idx=np.where(self.q[:,0]*side>0)[0]
            q=self.q[idx]; t=(q-origin)@foot; l=(q-origin)@lat
            ring=q[:,1]<.017
            st=np.linspace(t[ring].min(),t[ring].max(),50)
            bounds=np.array([[np.min(l[ring&(abs(t-pos)<.009)]),np.max(l[ring&(abs(t-pos)<.009)])] for pos in st])
            mid=np.interp(t,st,gaussian_filter1d(bounds.mean(1),1))
            self.feet.append((idx,side,foot,lat,t,l,mid))
        self.views=[]
        for i,s in enumerate(shots):
            ex,ey=cam_axes(s['yaw'],s['pitch'],s['roll'])
            w,h=s['res']; a=h/s['ortho'];proj=np.stack([ex*a,-ey*a,np.cross(ex,ey)],1)
            off=np.array([(w-1)/2,(h-1)/2-850,0])-np.asarray(s['target'])@proj
            rig=glbpose.bone_mats(model,s['pose'])
            jd=raster(apply(denim['V'],mix(denim,rig))@proj+off,denim['F'],115,w)
            lo,hi=crops[i]
            mask=ref_class[850:965,lo:hi]==4
            self.views.append((mix(self.boot,rig),proj,off,jd,mask))
    def predict(self,v,view):
        x,pr,off,j,ref=self.views[view]
        z=raster(apply(v,x)@pr+off,self.boot['F'],*ref.shape)
        return (z>=j)&(z>-1e8)
    @staticmethod
    def metrics(m,r):
        row=np.arange(m.shape[0])[:,None]
        edge=lambda s: np.where(s,row,-1).max(0)
        em,er=edge(m),edge(r);use=(em>=0)&(er>=0)
        delta=em[use]-er[use]
        def iou(a,b):
            return (a&b).sum()/max((a|b).sum(),1)
        return [iou(m,r),iou(m[65:],r[65:]),np.mean(abs(delta)),np.mean(np.minimum(abs(delta),20)**2)**.5,abs(em.max()-er.max())]
    def eval(self,p):
        v=self.geom(p)
        return np.array([self.metrics(self.predict(v,i),r[-1]) for i,r in enumerate(self.views)])
    def export(self,p,out,src):
        v=self.geom(p)
        b=GLB(str(src));pr=next(m for m in b.J['meshes'] if m['name']=='boots_work')['primitives'][0]
        attr=pr['attributes'];old=b.get(attr['POSITION'])
        if not np.array_equal(old,self.boot['V']):
            raise ValueError('The source must carry the oc02 boot geometry.')
        n=b.get(attr['NORMAL'])+norm(v,self.boot['F'])-norm(old,self.boot['F'])
        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-12)
        b.put(attr['POSITION'],v);b.put(attr['NORMAL'],n);b.save(str(out))
