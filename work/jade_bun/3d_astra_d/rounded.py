"""Reseat the isolated Hunyuan strands on c. Wrap their open underside around a closed hair core."""
import numpy as np
import trimesh
from scipy.ndimage import gaussian_filter
from hair_geometry import lifted_loop,join,subset,shellgrid,taper_locks,unit

def warp(v):
    x,y,z=v.T
    u=y-1.605
    low=np.clip(-u/.072,0,1)
    # Slightly toss the upper clumps across the gather. Bring the underside down behind the head.
    xx=x*(1.12+.09*low)+.006*np.sin(u*32)
    yy=1.602+1.03*u+.003*x/.067-.004*low
    zz=-.096+.91*(z+.081)-.23*u+.009*np.clip(u/.07,0,1)**2
    lowward=np.clip((1.629-y)/.068,0,1)
    lowward=lowward**2*(3-2*lowward)
    outer=np.clip((-zz-.061)/.066,0,1)
    yy-=.011*lowward
    zz-=.020*lowward*outer
    zz+=.009*(1-lowward)
    # Carry the low side around the pink shaft where it exits the knot.
    xx+=.007*lowward*np.clip((xx+.006)/.050,0,1)
    xx*=1.018
    # The top fold rolls forward and broadens while its lower neighbours sit back.
    # Lower the middle rear layer, leaving the narrow crown curls above the part.
    roll=np.clip((y-1.588)/.079,0,1)
    roll=roll*roll*(3-2*roll)
    mid=np.exp(-((y-1.615)/.033)**2)
    yy-=.013*mid+.005*lowward*outer
    zz+=.018*roll + .009*mid
    xx=xx*(1+.027*roll)-.0022*roll
    zz-=.007*lowward*outer

    return np.column_stack([xx,yy,zz])

def filler(h):
    # Angular support of the actual hair at successive heights, inset under its outer strands.
    from scipy.ndimage import gaussian_filter1d
    v=np.unique(h['V'].round(5),axis=0)
    ys=np.linspace(v[:,1].min()+.0002,v[:,1].max()-.0002,86)
    phis=np.arange(120)*2*np.pi/120
    points=[]
    for y in ys:
        level=v[np.abs(v[:,1]-y)<.0038]
        center=np.percentile(level[:,[0,2]],[10,90],axis=0).mean(0)
        vec=level[:,[0,2]]-center
        angles=np.arctan2(vec[:,1],vec[:,0])
        radius=np.linalg.norm(vec,axis=1)
        rs=[]
        for phi in phis:
            delta=np.abs(np.angle(np.exp(1j*(phi-angles))))
            idx=np.argsort(delta)[:max(8,len(level)//17)]
            rs.append(np.percentile(radius[idx],89))
        radius=np.maximum(.0004,gaussian_filter1d(rs,2.5,mode='wrap')-.004)
        points.append(np.stack([center[0]+radius*np.cos(phis),np.full(len(phis),y),center[1]+radius*np.sin(phis)],axis=-1))
    v=gaussian_filter(np.array(points),sigma=(1.5,.8,0),mode=('nearest','wrap','nearest'))
    # Close both poles under the visible hair.
    v[0,:,0]=v[0,:,0].mean();v[0,:,2]=v[0,:,2].mean()
    v[-1,:,0]=v[-1,:,0].mean();v[-1,:,2]=v[-1,:,2].mean()
    tangent=np.gradient(v,axis=0)+.32*(np.roll(v,-1,axis=1)-np.roll(v,1,axis=1))
    phi=phis[None,:];t=np.linspace(0,1,len(ys))[:,None]
    uv=np.stack(np.broadcast_arrays(.72+.16*np.cos(3*phi-3*t),.12+.78*t),axis=-1)
    return shellgrid(v,tangent,uv)

def build():
    c=np.load('sources/c.npz');b=np.load('sources/b.npz')
    f=c['F'];base=taper_locks(subset(c,f[~np.isin(c['region'][f],[2,4]).any(1)]))
    f=b['F'];h=subset(b,f[(b['region'][f]==2).all(1)])
    v=h['V'];new=warp(v);eps=1e-6
    jac=np.stack([(warp(v+eps*e)-warp(v-eps*e))/(2*eps) for e in np.eye(3)],axis=-1)
    h['V']=new;h['flow']=unit(np.einsum('nij,nj->ni',jac,h['flow']))
    h['N']=unit(np.linalg.solve(jac.transpose(0,2,1),h['N'][:,:,None])[:,:,0]);h['region'][:]=4
    core=filler(h)
    mesh=trimesh.Trimesh(new,h['F'],process=False)
    centre=np.array([0,1.599,-.096]); size=np.array([.065,.065,.048])
    # Uneven, tapered flyaways following the actual contour. Embed both ends.
    for xz,rise,w,d in [
      ([[-39,-55],[-31,-55],[-16,-55],[2,-54],[17,-54],[30,-66]],[-4,3,10,10,1,-5],.0029,.0015),
      ([[-18,-50],[2,-46],[23,-52],[35,-64],[42,-75]],[-4,3,7,3,-4],.0022,.0013)]:
        xz=np.asarray(xz)*.001;orig=np.c_[xz[:,0],np.full(len(xz),1.75),xz[:,1]]
        loc,ids,_=mesh.ray.intersects_location(orig,np.tile([0,-1,0],(len(orig),1)),multiple_hits=False)
        orig[:,1]=np.interp(np.arange(len(orig)),np.sort(ids),loc[np.argsort(ids),1])+np.array(rise)*.001
        h=join(h,lifted_loop(centre,size,(orig-centre)*1000,w,d))
    return join(join(base,core),h)

if __name__=='__main__':
    import sys
    np.savez(sys.argv[1],**build())
