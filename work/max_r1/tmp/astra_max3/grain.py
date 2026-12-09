"""Resample the original weave over the re-cut panels, including one repeat beyond the old armhole."""
import sys,json
from pathlib import Path
import cv2
import numpy as np
import trimesh
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from ab_fabric import read,write,image_ref,raster
from ab_build import GLB,primitive,reshape
from xmg_rig import Rig

def preserve_span(p):
    q=p.copy();x,y,z=p.T
    # A 1 mm eased strip on each outside cap retains the fitted front span at row 282.
    q[:,0]+=.0015*np.sign(x)*np.exp(-((abs(x)-.210)/.026)**2-((y-1.254)/.020)**2-((z+.054)/.036)**2)
    return q

def refinish(src,dst,atlas=None):
    new=GLB(src);reshape(new,'MaxShirt',preserve_span)
    if atlas:
        image=image_ref(new,'MaxShirt');g=GLB(atlas);write(new,image,read(g,image_ref(g,'MaxShirt')));new.save(dst);return
    r=Rig('../astra_max2/build/am31.glb',meshes=['MaxShirt'])
    g=r.g;pose=json.load(open('../astra_body/audit/ab2/body_cam.json'))[0]['pose']
    m=r.M['MaxShirt'];P,F=m['P'],m['F'];posed=r.skin('MaxShirt',pose)
    nrig=Rig(src,meshes=['MaxShirt']);after=nrig.skin('MaxShirt',pose)
    image=image_ref(g,'MaxShirt');base=read(g,image);tex=base.copy();n=len(tex)
    uv=g.get(primitive(g,'MaxShirt')['attributes']['TEXCOORD_0'])*n-.5
    _,L=connected_components(coo_matrix((np.ones(F.size),(F.ravel(),F[:,[1,2,0]].ravel())),shape=(len(P),len(P))),directed=False)
    for k in np.unique(L):
        ids=np.where(L==k)[0];piece=P[ids]
        if len(ids)<100 or (piece[:,1].min()>.90 and (abs(piece[:,0]).max()<.29 or piece[:,1].max()<1.25)):continue
        faces=np.flatnonzero(L[F[:,0]]==k);tri=F[faces]
        mesh=trimesh.Trimesh(posed,tri,process=False)
        # Interpolate the donor UV in the local tangent plane of the original cloth.
        _,_,fi=trimesh.proximity.closest_point(mesh,after[ids])
        T=tri[fi];b=trimesh.triangles.points_to_barycentric(posed[T],after[ids])
        donor=np.zeros_like(P);donor[ids,:2]=np.einsum('ni,nij->nj',b,uv[T])
        donor[ids,2]=np.linalg.norm(posed[ids]-after[ids],axis=1)
        coords,mask=raster(g,'MaxShirt',n,faces,donor);yy,xx=np.where(mask)
        if not len(xx):continue
        l,top=xx.min()-7,yy.min()-7;rr,bb=xx.max()+8,yy.max()+8
        M=mask[top:bb,l:rr];C=coords[top:bb,l:rr];sub=base[top:bb,l:rr].astype(float)
        dy,dx=np.where(M);xy=np.c_[dx,dy].astype(float)
        source=C[dy,dx,:2]-[l,top]
        # Estimate the stripe vector from the original island. For donor positions
        # across its cut edge, move by a whole repeat to a valid interior sample.
        col=sub[dy,dx];ch=(col[:,0]-col[:,2])/np.maximum(1,col.mean(1))
        signal=np.zeros_like(M,dtype=float);signal[dy,dx]=ch-np.median(ch)
        N=1024;power=abs(np.fft.rfft2(signal,s=(N,N),axes=(0,1)));fy=np.fft.fftfreq(N)[:,None];fx=np.fft.rfftfreq(N)[None,:]
        fr=np.hypot(fy,fx);power[(fr<.009)|(fr>.09)]=0
        y,x=np.unravel_index(power.argmax(),power.shape);freq=np.array([fx[0,x],fy[y,0]]);period=freq/(freq@freq)
        _,near=distance_transform_edt(~M,return_indices=True)
        def valid(pos):
            x,y=np.rint(pos).astype(int).T
            return (x>=1)&(x<M.shape[1]-1)&(y>=1)&(y<M.shape[0]-1)&M[np.clip(y,0,M.shape[0]-1),np.clip(x,0,M.shape[1]-1)]
        good=valid(source);initial=source.copy()
        for offset in [1,-1,2,-2,3,-3,4,-4,5,-5]:
            alt=initial+period*offset;use=(~good)&valid(alt);source[use]=alt[use];good|=use
        xx0=np.clip(np.rint(source[:,0]).astype(int),0,M.shape[1]-1);yy0=np.clip(np.rint(source[:,1]).astype(int),0,M.shape[0]-1)
        source[~good]=near[:,yy0[~good],xx0[~good]].T[:,::-1]
        sx=np.zeros_like(M,np.float32);sy=sx.copy();sx[dy,dx]=source[:,0];sy[dy,dx]=source[:,1]
        orig=cv2.remap(sub,sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[dy,dx]
        # Transfer dye, retain target weave and shading. The blue channel varies little between dyes.
        dye=np.clip((orig[:,0]-orig[:,2]+14)/56,0,1)
        current=np.clip((col[:,0]-col[:,2]+14)/56,0,1)
        delta=(dye-current)[:,None]*[1,-31,-56]
        mix=np.clip(C[dy,dx,2]/.006,0,1)
        painted=np.zeros_like(sub);painted[dy,dx]=delta*mix[:,None]
        pad=cv2.dilate(M.astype('uint8'),np.ones((5,5),'uint8')).astype(bool)
        out=tex[top:bb,l:rr];out[pad]=np.clip(sub[pad]+painted[near[0][pad],near[1][pad]],0,255).round().astype('uint8')
    write(new,image_ref(new,'MaxShirt'),tex);new.save(dst)
if __name__=='__main__':refinish(*sys.argv[1:])
