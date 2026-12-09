"""Transport dye phase in 3D through a smooth field fitted to the undisturbed cloth."""
import sys,json
from pathlib import Path
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.interpolate import RBFInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.restoration import unwrap_phase
from ab_build import GLB,primitive,reshape
from ab_fabric import read,write,image_ref,raster
from xmg_rig import Rig
from grain import preserve_span

def cut(src,dst,atlas=None):
    new=GLB(src);reshape(new,'MaxShirt',lambda p:p+.5*(preserve_span(p)-p))
    if atlas:
        g=GLB(atlas);write(new,image_ref(new,'MaxShirt'),read(g,image_ref(g,'MaxShirt')));new.save(dst);return
    old=Rig('../astra_max2/build/am31.glb',meshes=['MaxShirt']);g=old.g
    pose=json.load(open('../astra_body/audit/ab2/body_cam.json'))[0]['pose']
    m=old.M['MaxShirt'];P,F=m['P'],m['F'];before=old.skin('MaxShirt',pose)
    after=Rig(src,meshes=['MaxShirt']).skin('MaxShirt',pose)
    _,labels=connected_components(coo_matrix((np.ones(F.size),(F.ravel(),F[:,[1,2,0]].ravel())),shape=(len(P),len(P))),directed=False)
    base=read(g,image_ref(g,'MaxShirt'));tex=base.copy();n=len(tex);rng=np.random.default_rng(53)
    for k in range(1,7): # Two front panels and four halves of the standing sleeves.
        ids=np.flatnonzero(labels==k);faces=np.flatnonzero(labels[F[:,0]]==k)
        X,M=raster(g,'MaxShirt',n,faces,before);y,x=np.where(M)
        x0,y0=x.min()-4,y.min()-4;right,bottom=x.max()+5,y.max()+5;sl=np.s_[y0:bottom,x0:right]
        mask=M[sl];y,x=np.where(mask);a=base[sl].astype(float);yy,xx=np.indices(mask.shape)
        chroma=(a[:,:,0]-a[:,:,2]);signal=(chroma-np.median(chroma[mask]))*mask
        size=1024;power=abs(np.fft.rfft2(signal,s=(size,size),axes=(0,1)))
        fy=np.fft.fftfreq(size)[:,None];fx=np.fft.rfftfreq(size)[None,:]
        freq=np.hypot(fy,fx);power[(freq<.010)|(freq>.085)]=0
        iy,ix=np.unravel_index(power.argmax(),power.shape);u,v=fx[0,ix],fy[iy,0]
        ph=2*np.pi*(xx*u+yy*v);sigma=.44/np.hypot(u,v)
        field=gaussian_filter(signal*np.exp(-1j*ph),sigma)
        angle=unwrap_phase(np.ma.array(np.angle(field*np.exp(1j*ph)),mask=~mask)).data/(2*np.pi)
        active=cv2.erode(mask.astype('uint8'),np.ones((7,7),'uint8')).astype(bool)
        fit=np.argwhere(active);fit=fit[rng.choice(len(fit),min(1250,len(fit)),replace=False)]
        j,i=fit.T
        # Piecewise-cubic fit outside the armhole, with modest smoothing for UV folds.
        f=RBFInterpolator(X[sl][j,i]*10,angle[j,i],smoothing=.009,kernel='thin_plate_spline')
        dp=np.zeros_like(P)
        dp[ids,0]=f(after[ids]*10)-f(before[ids]*10)
        dp[ids,1]=np.linalg.norm(after[ids]-before[ids],axis=1)
        change,_=raster(g,'MaxShirt',n,faces,dp);phase=angle[y,x];shift=change[sl][y,x,0]
        # Tabulate both dyes from the actual fabric so stripes keep their original duty cycle.
        idx=np.floor((phase%1)*128).astype(int)
        palette=np.array([np.median(chroma[y[idx==j],x[idx==j]]) for j in range(128)])
        lookup=lambda q: np.interp((q%1)*128,np.arange(129),np.r_[palette,palette[0]])
        mix=np.clip(change[sl][y,x,1]/.007,0,1)
        desired=lookup(phase+shift)
        oldcolor=chroma[y,x]
        diff=(desired-oldcolor)*mix
        delta=np.zeros_like(a);delta[y,x]=diff[:,None]*[.015,-.53,-.985]
        near=distance_transform_edt(~mask,return_distances=False,return_indices=True)
        pad=cv2.dilate(mask.astype('uint8'),np.ones((5,5),'uint8')).astype(bool)
        out=tex[sl];out[pad]=np.clip(a[pad]+delta[near[0][pad],near[1][pad]],0,255).round().astype('uint8')
    write(new,image_ref(new,'MaxShirt'),tex);new.save(dst)
if __name__=='__main__':cut(*sys.argv[1:])
