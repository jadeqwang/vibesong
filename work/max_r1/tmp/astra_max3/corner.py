"""Cover the exposed edge of the quarter card using the same skin revealed by its ablation."""
import sys
import numpy as np
from PIL import Image
from eyes import Front,base,encode
from am49_optics import attach,smooth
from xmg_rig import Rig
import xmc_glbappend2 as append

def mend(src,dst):
    S=Front(src,str(base/'build/am49_pose.json'));name='MaxTemporalMargin'
    srcim=np.array(Image.open(base/'audit/am49/detail/eye_0_4x.png').convert('RGB'),int)
    clean=np.array(Image.open('audit/probeb/line/r6q34_r1.png').convert('RGB'),int)
    lo=np.array([486,157]);hi=np.array([501,212]);w,h=hi-lo
    X,Y=np.meshgrid(lo[0]+(np.arange(w*4)+.5)/4,lo[1]+(np.arange(h*4)+.5)/4)
    # Follow the short oblique mark from the temporal corner down the temple.
    spine=np.interp(Y,[157,162,170,180,190,201,209],[499,496.5,494,492.5,491.1,489.25,487.6])
    strip=smooth((2.5-abs(X-spine))/1.2)
    ys=slice(lo[1]*4,hi[1]*4);xs=slice(lo[0]*4,hi[0]*4)
    original=srcim[ys,xs];skin=clean[ys,xs]
    alpha=strip*smooth((Y-158)/5)*smooth((211-Y)/7)*smooth((skin[:,:,0]-skin[:,:,2]-18)/15)
    tex=Image.fromarray(np.uint8(np.dstack([skin,255*alpha])))
    nx,ny=6,15;U,V=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny));uv=np.c_[U.ravel(),V.ravel()]
    xy=lo+uv*(hi-lo)
    start,rays=S.rays(xy);dep=S.layer_depth(xy)
    good=np.isfinite(dep)
    from scipy.interpolate import RBFInterpolator
    d=RBFInterpolator(xy[good],dep[good],smoothing=4.)(xy)
    world=start+rays*(np.minimum(np.where(good,dep,d),d)-.004)[:,None]
    r=S.r;j=r.bi['Head'];A=r.mats(S.pose)[j];rest=(world-A[:3,3])@A[:3,:3]
    J=np.zeros((len(xy),4),int);J[:,0]=j;W=np.zeros_like(J,float);W[:,0]=1
    N=np.tile(np.array([0,0,1])@A[:3,:3],(len(xy),1))
    faces=[]
    for y in range(ny-1):
        for x in range(nx-1):
            a=y*nx+x;faces.extend([(a,a+nx,a+1),(a+1,a+nx,a+nx+1)])
    hidden=r.pos['LeftEye']+1.e-6*(rest-r.pos['LeftEye'])
    uv=np.clip(uv,1e-6,1-1e-6);uv[:,0]+=3
    part=dict(name=name,V=hidden,N=N,J=J,W=W,UV=uv,F=np.array(faces),material=dict(name='JadeLashPaintAaw1BridgeTemporal',alphaMode='BLEND',doubleSided=True,tex=0))
    append.append(src,'tmp/corner.glb',[part],[(name,encode(tex))]);g=Rig('tmp/corner.glb',meshes=()).g
    node=next(i for i,n in enumerate(g.J['nodes']) if n.get('name')==name)
    clip=next(a for a in g.J['animations'] if a['name']=='Max Guitar Hold')
    attach(g,g.J['meshes'][g.J['nodes'][node]['mesh']],node,clip,[rest-hidden])
    g.save(dst)
if __name__=='__main__':mend(*sys.argv[1:])
