"""Closed tapered temple sweeps, with hair-only analytic strand texels.
The front camera controls their silhouette; depth is fitted to the Hunyuan scalp.
"""
import sys
import numpy as np
import cv2, trimesh
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial import cKDTree
from lib3d import cams, GLB, CORE, load_mesh

def strand_atlas():
    base=cv2.imread('out/base_streak.png',cv2.IMREAD_GRAYSCALE)
    rng=np.random.default_rng(43170); n=2048
    line=np.zeros(n)
    for sigma,strength in [(1.1,.10),(3.1,.08),(10,.09),(35,.035)]:
        r=gaussian_filter1d(rng.normal(size=n),sigma,mode='wrap')
        line+=r*strength/r.std()
    x=np.arange(n)[None,:]; y=np.linspace(0,1,n)[:,None]
    u=(x+7*np.sin(y*3.3+x*.007)+4*np.sin(4.4*y+x*.013))%n
    tex=np.clip(.47+np.interp(u,np.arange(n),line,period=n),.18,.92)
    cv2.imwrite('out/hair_streak.png',np.c_[base,(255*tex).astype(np.uint8)])

def skin_depth(cam):
    vertices,faces=load_mesh(GLB(CORE),'Body')
    faces=faces[(vertices[faces][:,:,1].min(1)>1.40)]
    xy,z=cam.project(vertices); triangles=np.rint(xy[faces]*8).astype(np.int32)
    depth=z[faces].mean(1)
    depthmap=np.full((1280,1024),-1.,np.float32)
    for i in np.argsort(depth):
        cv2.fillConvexPoly(depthmap,triangles[i],float(depth[i]),shift=3)
    return cv2.dilate(depthmap,np.ones((7,7),np.uint8))

def build(h):
    cam=cams.cam('head_front'); k=cam.res*cam.s/cam.S
    skin=skin_depth(cam)
    v=h['V']; h['UV']=h['UV'].copy(); h['UV'][:,0]*=.5
    uv,depth=cam.project(v); keep=(v[:,2]>.016)&(v[:,1]>1.46)
    uv=uv[keep]; depth=depth[keep]; tree=cKDTree(uv)
    # Centerline x, y, half-width and depth relief in pixels, on the left.
    guide=np.array([[510,343,1,1],[478,357,12,5],[448,389,23,11],
        [426,430,27,16],[414,473,29,17],[403,520,27,17],
        [389,554,24,15],[369,584,19,13],[343,606,14,9],
        [321,623,10,7],[298,634,5,4],[278,635,0.5,1.]])
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(guide[:,:2],axis=0),axis=1))]
    t=np.linspace(0,arc[-1],112); ring=40; phi=2*np.pi*np.arange(ring)/ring
    for side in [-1,1]:
        g=guide.copy()
        if side==1:
            g[:,0]=1026-g[:,0]
            g[:,1]+=np.array([1,1,1,2,2,2,2,0,-3,-4,-3,-2])
        curve=CubicSpline(arc,g[:,:2],axis=0)
        c=curve(t); tangent=curve(t,1); tangent/=np.linalg.norm(tangent,axis=1)[:,None]
        across=np.c_[tangent[:,1],-tangent[:,0]]*side
        w=PchipInterpolator(arc,g[:,2])(t); relief=PchipInterpolator(arc,g[:,3])(t)
        # Broaden the scalp-facing margin without moving the face-facing edge.
        w0=w.copy()
        w*=1.38
        c+=across*(w-w0)[:,None]
        track=c[:,None,:]+np.cos(phi)[None,:,None]*(across*w[:,None])[:,None,:]
        # Sample a smooth scalp plane at three rails to avoid vertex-sized dents.
        rails=c[:,None,:]+np.array([-1.,0.,1.])[None,:,None]*(across*w[:,None])[:,None,:]
        dist,idx=tree.query(rails.reshape(-1,2),k=45)
        z=np.quantile(depth[idx],.84,axis=1).reshape(len(t),3)
        z=gaussian_filter1d(z,3.8,axis=0)
        # World-space depth gradients are bounded at the inner forehead margin.
        slope=-.42*w/k
        mid=gaussian_filter1d(z[:,1],8)+.002
        mid-=.006*np.exp(-(t/35)**2)
        d=mid[:,None]+slope[:,None]*np.cos(phi)+(.61*relief[:,None])*np.sin(phi)/k
        ix=np.rint(track[:,:,0]).astype(int).clip(0,1023)
        iy=np.rint(track[:,:,1]).astype(int).clip(0,1279)
        # Each cross-section stays in front of the actual forehead. Shift the
        # complete section smoothly; clipping individual vertices flattens it.
        front=np.sin(phi)>=0
        lift=np.maximum(0,np.max(skin[iy[:,front],ix[:,front]]+.0020-d[:,front],axis=1))
        # A smooth upper envelope avoids bright kinks where a rail crosses
        # the edge of the generated hair and sees the forehead behind it.
        support=z[:,1]+.001-mid
        lift=np.maximum(lift,support)
        d+=gaussian_filter1d(maximum_filter1d(lift,13),5)[:,None]
        pts=cam.t+((track[:,:,0]-512-cam.dx)/k)[:,:,None]*cam.x+((768+cam.dy-track[:,:,1])/k)[:,:,None]*cam.y+d[:,:,None]*cam.z
        faces=[]
        for i in range(len(t)-1):
            for j in range(ring):
                a=i*ring+j; b=i*ring+(j+1)%ring
                faces.extend([[a,b,a+ring],[b,b+ring,a+ring]])
        for j in range(1,ring-1):
            faces.extend([[0,j+1,j],[(len(t)-1)*ring,(len(t)-1)*ring+j,(len(t)-1)*ring+j+1]])
        f=np.array(faces)
        mesh=trimesh.Trimesh(pts.reshape(-1,3),f,process=False)
        if mesh.volume<0: f=f[:,::-1];mesh=trimesh.Trimesh(pts.reshape(-1,3),f,process=False)
        # Strand flow follows the entire swept volume. Its front strands fan
        # smoothly from the part to the tip.
        flow=np.gradient(pts,axis=0).reshape(-1,3); norm=mesh.vertex_normals
        flow-=norm*(flow*norm).sum(1)[:,None];flow/=np.maximum(np.linalg.norm(flow,axis=1)[:,None],1.e-12)
        uu=np.broadcast_to(.72+.09*np.cos(phi)[None,:],d.shape)
        vv=np.broadcast_to((.08+.84*t/t[-1])[:,None],d.shape)
        off=len(h['V']); h['F']=np.vstack((h['F'],f+off))
        for key,value in [('V',mesh.vertices),('N',norm),('UV',np.stack([uu,vv],axis=-1).reshape(-1,2)),('flow',flow),
                          ('region',np.full(len(flow),3))]:
            h[key]=np.concatenate([h[key],value])
    return h
if __name__=='__main__':
    strand_atlas()
    np.savez(sys.argv[2],**build(dict(np.load(sys.argv[1]))))
