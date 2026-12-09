"""A gathered Hunyuan knot with a recessed core and a loose, asymmetrical crown loop."""
import argparse
import numpy as np
from scipy.interpolate import PchipInterpolator
from messy import Fold,subset,unit,join,taper_locks
from hybrid import gathered_seat

def build(args):
    c=np.load('sources/c.npz');b=np.load('sources/b.npz')
    f=c['F']; base=taper_locks(subset(c,f[~np.isin(c['region'][f],[2,4]).any(1)]))
    f=b['F'];h=subset(b,f[(b['region'][f]==2).all(1)])
    v=h['V'];x,y,z=v.T.copy()
    # The upper fold rolls towards the crown, while the lower whorl stays at the back.
    # Use a monotone spline so strand normals and tangents follow the same fitted deformation.
    rows=np.array([[1.533,1.535,-.023],[1.55,1.547,-.023],[1.58,1.567,-.025],
                   [1.605,1.582,-.021],[1.633,1.610,-.014],[1.652,1.640,-.002],[1.677,1.675,.006]])
    sy=PchipInterpolator(rows[:,0],rows[:,1]);dz=PchipInterpolator(rows[:,0],rows[:,2])
    v[:,0]=1.04*x+.003;v[:,1]=sy(y);v[:,2]=.86*(z+.083)-.084+dz(y)
    n=h['N'];f=h['flow'];fy=f[:,1].copy()
    f[:,0]*=1.04;f[:,1]*=sy(y,1);f[:,2]=.86*f[:,2]+dz(y,1)*fy
    n[:,0]/=1.04;n[:,2]/=.86;n[:,1]=(n[:,1]-dz(y,1)*n[:,2])/sy(y,1)
    # Ease the upper front-to-back depth into the swept crown. The lower knot
    # keeps its mass around the pencil crossing. This separates a high front
    # silhouette from the lower round rear silhouette using one fixed mesh.
    t=np.clip((v[:,1]-1.588)/.075,0,1);g=t*t*(3-2*t)
    gp=np.where((t>0)&(t<1),6*t*(1-t)/.075,0)
    xp=v[:,0].copy();zp=v[:,2].copy()
    dx=.16*xp*gp; dy=1+.0018*gp; dz=(.049-.18*(zp+.058))*gp
    xa=1+.16*g;za=1-.18*g
    v[:,0]=xp*xa;v[:,1]+=.0018*g;v[:,2]=zp+g*(.049-.18*(zp+.058))
    fy=f[:,1].copy();f[:,0]=xa*f[:,0]+dx*fy;f[:,2]=za*f[:,2]+dz*fy;f[:,1]*=dy
    n[:,0]/=xa;n[:,2]/=za;n[:,1]=(n[:,1]-dx*n[:,0]-dz*n[:,2])/dy
    h['N']=unit(n);h['flow']=unit(f);h['region'][:]=4
    # Make the interior follow these clumps. Rear folds emerge only where the generated whorl is open.
    fold=Fold(args);solid=fold.core()
    for spec in [(.23,2.45,-.07,.28,.005,.013,.004,.7),(.21,2.58,1.38,-.22,.006,.016,.004,1.2),
                 (.24,2.54,2.44,.34,.005,.013,.005,2.4),(.32,2.54,3.58,-.29,.006,.015,.005,.4),
                 (.22,2.44,4.90,.22,.005,.013,.005,3.0)]:
        solid=join(solid,fold.lock(*spec))
    # Register loose arcs against the actual top of the Hunyuan whorl. One of them
    # tips towards the viewer on the front turn and the shorter one falls behind it.
    import trimesh
    surf=trimesh.Trimesh(v,h['F'],process=False)
    for xz,heights,width,depth in [
      ([[-43,-22],[-35,-18],[-18,-11],[-2,-8],[15,-14],[27,-23]],[0,5,12,8,0,-5],.0030,.00155),
      ([[-13,-10],[3,-9],[25,-17],[41,-26],[47,-40]],[0,4,7,5,-3],.0023,.0012)]:
        xz=np.array(xz)*.001
        origins=np.column_stack([xz[:,0],np.full(len(xz),1.74),xz[:,1]])
        loc,idx,_=surf.ray.intersects_location(origins,np.tile([0,-1,0],(len(xz),1)),multiple_hits=False)
        crest=np.interp(np.arange(len(xz)),np.sort(idx),loc[np.argsort(idx),1])
        origins[:,1]=crest+np.array(heights)*.001
        h=join(h,fold.lifted_loop((origins-fold.centre)*1000,width,depth))
    return join(join(join(base,gathered_seat()),solid),h)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out')
    for k,v in dict(y=1.579,z=-.098,width=.058,height=.048,depth=.041).items():p.add_argument('--'+k,type=float,default=v)
    args=p.parse_args();args.round=True;args.crown=False
    np.savez(args.out,**build(args))
