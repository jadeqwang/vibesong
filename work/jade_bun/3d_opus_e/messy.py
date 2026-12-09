"""Build the knot on c's under-shell in head bind coordinates (metres)."""
import argparse
import numpy as np
import trimesh
from scipy.interpolate import CubicSpline

def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)

def subset(h, faces):
    used, indices = np.unique(faces, return_inverse=True)
    return {k: indices.reshape(-1, 3) if k == 'F' else h[k][used].copy() for k in h}

def join(a, b):
    return {k: np.concatenate([a[k], b[k] + len(a['V']) if k == 'F' else b[k]]) for k in a}

def shellgrid(points, flow, uv):
    rows, cols, _ = points.shape
    a = np.arange((rows - 1) * cols).reshape(-1, cols)
    b = np.roll(a,-1, axis=1)
    faces = np.stack([a,b,a+cols,b,b+cols,a+cols],axis=-1).reshape(-1,3)
    v = points.reshape(-1,3)
    mesh = trimesh.Trimesh(v, faces, process=False)
    if mesh.volume < 0:
        mesh.invert()
    n = mesh.vertex_normals.copy()
    tangent = flow.reshape(-1,3)
    return dict(V=v,F=mesh.faces,N=n,flow=unit(tangent-n*(tangent*n).sum(1)[:,None]),
                UV=uv.reshape(-1,2),region=np.full(len(v),4))

class Fold:
    """Latitude tracks sweep into an off-centre gather. Vary width and relief around the knot."""
    def __init__(self, args):
        self.size=np.array([args.width,args.height,args.depth])
        self.centre=np.array([0,args.y,args.z])
        self.crown=args.crown
        self.round=args.round
    def sample(self,t,s):
        # Pole at the back, tilted up and to one side like the v5 gather.
        phi = s + 1.48*t + .47*np.sin(1.65*t-.3) + .12*np.sin(s+1.6*t)*np.sin(t)
        st=np.sin(t)
        crease = np.cos(5*s + .85*np.sin(s-.3) + .43*np.sin(2*s-.8*t))
        r=1 + np.abs(st)**.7*(.085*crease - .048*np.exp(-((crease+1)/.24)**2)
                        + .03*np.cos(2*phi-.6) + .025*np.sin(3*phi+t))
        lx=st*np.cos(phi)*r
        ly=st*np.sin(phi)*r
        lz=np.cos(t)*(1-.29*np.exp(-(t/.38)**2))
        # The upper crest leans towards the scalp. The lower belly lies farther back.
        x=lx*(1+.14*np.clip(-ly,0,1))+.10*lz+.045*np.clip(-ly,0,1)
        y=ly*.97+.24*lz-.11*np.clip(-ly,0,1)
        z=-lz+.36*ly+.48*np.clip(ly,0,1)**2
        if self.round:
            x=lx+.21*lz
            y=.965*ly+.25*lz
            z=-.945*lz+.23*ly+.20*lx
        return self.centre+self.size*np.stack(np.broadcast_arrays(x,y,z),axis=-1)
    def frame(self,t,s):
        p=self.sample(t,s)
        along=unit(self.sample(t+.0001,s)-self.sample(t-.0001,s))
        across=unit(self.sample(t,s+.0001)-self.sample(t,s-.0001))
        normal=unit(np.cross(along,across))
        normal*=np.sign(((p-self.centre)*normal).sum(axis=-1,keepdims=True))
        return p,along,unit(np.cross(normal,along)),normal
    def core(self):
        t,s=np.meshgrid(np.linspace(1e-5,np.pi-1e-5,109),np.arange(240)*2*np.pi/240,indexing='ij')
        p,flow,_,_=self.frame(t,s)
        uv=np.stack((.74+.185*np.sin(5*s+.42*np.sin(2*s)),.08+.84*t/np.pi),axis=-1)
        return shellgrid(p,flow,uv)
    def lock(self, start, end, az, drift, lift, width, thick, phase):
        u=np.linspace(0,1,92)
        bell=np.sin(np.pi*u)
        t=start+(end-start)*u
        s=az+drift*(u-.5)+.14*np.sin(np.pi*2*u+phase)
        p,along,across,n=self.frame(t,s)
        if width>.009:
            # Thick locks converge around the recessed centre, roll over the surface and tuck under.
            gather=np.exp(-((t-.55)/.48)**2)
            width_scale=(1+.35*gather)[:,None]
            relief=lift*(.5*bell**.8+.9*gather)
        else:
            width_scale=np.ones((len(t),1))
            relief=lift*bell**1.25
        p+=n*(relief-.002)[:,None]
        phi=np.arange(20)*2*np.pi/20
        taper=(.015+.985*bell**.65)[:,None]
        surface=p[:,None]+taper[:,:,None]*(width*width_scale[:,:,None]*across[:,None]*np.cos(phi)[None,:,None]+thick*n[:,None]*np.sin(phi)[None,:,None])
        uv=np.stack(np.broadcast_arrays(.74+.17*np.cos(phi)[None,:],.10+.82*u[:,None]),axis=-1)
        return shellgrid(surface,np.gradient(surface,axis=0),uv)
    def lifted_loop(self, guides, width, thick):
        # Interpolate loose pieces in local head space. Endpoints tuck under adjoining locks.
        g=np.array(guides)*.001
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))]
        u=np.linspace(0,1,85)
        c=CubicSpline(length/length[-1],g,axis=0)(u)+self.centre
        tangent=unit(np.gradient(c,axis=0))
        n=unit((c-self.centre)/self.size**2)
        across=unit(np.cross(n,tangent)); n=unit(np.cross(tangent,across))
        phi=np.arange(18)*2*np.pi/18
        profile=.012+np.sin(np.pi*u)**.65
        rail=c[:,None]+profile[:,None,None]*(across[:,None]*width*np.cos(phi)[None,:,None]+n[:,None]*thick*np.sin(phi)[None,:,None])
        uv=np.stack(np.broadcast_arrays(.76+.14*np.cos(phi)[None,:],.1+.72*u[:,None]),axis=-1)
        return shellgrid(rail,np.gradient(rail,axis=0),uv)
    def build(self):
        h=self.core()
        # Broad folded sections: their roots/tips sink into the gather, each has its own length.
        for spec in [(.23,2.63,-.07,.4,.010,.014,.007,.70),(.16,2.95,1.38,-.22,.012,.016,.0085,1.2),
                     (.21,2.78,2.44,.6,.009,.013,.0068,2.4),(.25,2.67,3.58,-.29,.011,.016,.0078,.4),
                     (.15,2.84,4.90,.22,.009,.014,.007,3.0),
                     (.46,2.28,1.69,.42,.015,.0023,.00115,2.1),(.78,2.55,3.85,-.25,.013,.0021,.00125,.8),
                     (.74,2.66,5.10,.54,.010,.0016,.0011,2.9),(.67,1.97,.29,-.45,.009,.0013,.0009,.3)]:
            h=join(h,self.lock(*spec))
        # Two nested crown arcs, a shorter counter-sweep and an open loop on the far cheek of the bun.
        for g,w,d in [
            ([[-48,23,20],[-37,52,27],[-18,78,33],[1,82,22],[20,66,6],[28,48,-7]],.0031,.0017),
            ([[-41,28,29],[-29,53,34],[-8,70,43],[20,76,29],[38,60,11],[48,36,-5]],.0047,.0023),
            ([[18,35,-24],[49,48,-22],[61,36,-21],[68,12,-19],[58,-13,-18]],.0022,.0012),
            ([[-28,-42,-25],[-59,-32,-21],[-71,-7,-15],[-64,15,-17],[-49,27,-23]],.0021,.0013)]:
            if self.round:
                # The loose upper arcs belong to the forward fold on this version.
                if max(row[1] for row in g)>65: continue
                g=np.asarray(g)*[.84,.84,.92]
            if max(row[1] for row in g)>65:
                surf=trimesh.Trimesh(h['V'],h['F'],process=False)
                guide=np.asarray(g,dtype=float)
                # Cast onto the finished clumps so the crown loops rise just clear of them.
                origins=self.centre+guide*.001; origins[:,1]=1.76
                loc,idx,_=surf.ray.intersects_location(origins,np.tile([0,-1,0],(len(g),1)),multiple_hits=False)
                u=np.linspace(0,1,len(g))
                guide[idx,1]=(loc[:,1]-self.centre[1])*1000+11*np.sin(np.pi*u[idx])**1.8-3.5
                g=guide
            h=join(h,self.lifted_loop(g,w,d))
        # Tilt the mass over its seat: roll the back belly down, tuck the crest towards the crown.
        if not self.round:
            v=h['V']; y=v[:,1]-self.centre[1]; z=v[:,2]-self.centre[2]
            v[:,1]+= .29*z - .004
            f=h['flow']; n=h['N']
            f[:,1]+=.29*f[:,2]; n[:,2]-=.29*n[:,1]
            h['N']=unit(n); h['flow']=unit(f)
            # Compress upper profile depth against the crown while retaining the frontal silhouette.
            yy=v[:,1].copy(); t=np.clip((yy-1.578)/.075,0,1)
            gain=t*t*(3-2*t)
            slope=np.where((t>0)&(t<1),6*t*(1-t)/.075,0)
            v[:,2]+=.024*gain; v[:,1]+=.0028*gain
            f=h['flow']; n=h['N']; fy=f[:,1].copy()
            f[:,1]*=(1+.0028*slope); f[:,2]+=.024*slope*fy
            n[:,1]=(n[:,1]-.024*slope*n[:,2])/(1+.0028*slope)
            h['N']=unit(n); h['flow']=unit(f)
        if self.crown:
            # One folded section is swept forward over the crown. Its two ends re-enter the bun.
            # Guides are absolute bind-space millimetres; they share the existing strands' atlas.
            for guides,w,d in [
                ([[-45,1613,-112],[-45,1638,-93],[-32,1656,-73],[-12,1667,-65],[7,1668,-62],[33,1651,-73],[40,1630,-99]],.011,.0065),
                ([[-39,1623,-94],[-28,1646,-67],[-8,1660,-53],[15,1664,-52],[36,1649,-66],[47,1624,-91]],.010,.005),
                ([[-44,1630,-89],[-34,1655,-81],[-16,1675,-70],[1,1678,-66],[15,1667,-66],[24,1652,-73]],.0025,.0014)]:
                h=join(h,self.lifted_loop(np.asarray(guides)-self.centre*1000,w,d))
            if self.round:
                # Fill the hollow under the folded loop with two shorter swept locks.
                for g,w,d in [
                    ([[-47,1613,-109],[-40,1637,-99],[-24,1655,-82],[0,1663,-71],[28,1656,-75],[42,1635,-91],[28,1611,-115]],.014,.009),
                    ([[-42,1622,-105],[-25,1644,-98],[0,1653,-87],[26,1648,-89],[44,1625,-110]],.015,.008)]:
                    h=join(h,self.lifted_loop(np.asarray(g)-self.centre*1000,w,d))
        return h

def taper_locks(h):
    v=h['V']; x,y,z=v.T.copy()
    side=(h['region']==3)&(abs(x)>.045)&(z>-.025)
    fade=np.clip((1.514-y)/.061,0,1)*side
    tip=np.clip((1.422-y)/.069,0,1)*side
    # Gently squeeze in depth, then bend the last centimetre back toward the nape.
    v[:,2]+=-.017*fade-.39*(z-.070)*fade-.026*tip**2+.004*tip**5
    v[:,0]-=np.sign(x)*(.008*tip**2+.55*(abs(x)-.070)*tip)
    v[:,1]-=.013*tip**1.3
    moved=fade>0
    mesh=trimesh.Trimesh(v,h['F'],process=False)
    n=mesh.vertex_normals[moved].copy()
    n*=np.sign((n*h['N'][moved]).sum(1,keepdims=True)+1e-10)
    h['N'][moved]=n
    h['flow'][moved]=unit(h['flow'][moved]-n*(n*h['flow'][moved]).sum(1,keepdims=True))
    return h

if __name__=='__main__':
    q=argparse.ArgumentParser()
    q.add_argument('out');q.add_argument('--method',choices=['transfer','fold'],default='fold')
    for k,val in dict(y=1.601,z=-.099,width=.068,height=.067,depth=.052).items(): q.add_argument('--'+k,type=float,default=val)
    q.add_argument('--round',action='store_true');q.add_argument('--crown',action='store_true');q.add_argument('--locks',action='store_true')
    a=q.parse_args(); c=np.load('sources/c.npz'); f=c['F']
    scalp=subset(c,f[~np.isin(c['region'][f],[2,4]).any(1)])
    if a.locks:scalp=taper_locks(scalp)
    if a.method=='transfer':
        b=np.load('sources/b.npz');f=b['F']; knot=subset(b,f[(b['region'][f]==2).all(1)])
        knot['V']=(knot['V']-[0,1.606,-.079])*[1.04,1.03,.95]+[0,a.y,a.z];knot['region'][:]=4
    else: knot=Fold(a).build()
    np.savez(a.out,**join(scalp,knot))
