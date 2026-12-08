"""Draft the pockets, webbing, closures and cloth on continuous leg-pattern coordinates.
Coordinates travel with the cloth and do not depend on view direction or displaced normals.
"""
import numpy as np,sys,os,json
sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body')
OUT=sys.argv[1]  # output stem, e.g. pockets/v0 -> v0_pants.npz, v0_pants.png
PK=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}
import cv2
from waist_fit import fit
from hem_last import fit_hem
from scipy.ndimage import gaussian_filter1d

BASE='../collab_body/garm/xjb09/pants0.npz'
G=dict(np.load(BASE)); grids=G['V'].reshape(2,300,161,3).copy()
N=2048
atlas=np.empty((N,N,3),np.uint8)
def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def panel(x,z,x0,x1,z0,z1,corner=.004):
    # Signed distance (positive inside) to a rectangular panel with rounded corners.
    dx=abs(x-(x0+x1)/2)-(x1-x0)/2+corner
    dz=abs(z-(z0+z1)/2)-(z1-z0)/2+corner
    return corner-np.hypot(np.maximum(dx,0),np.maximum(dz,0))-np.minimum(np.maximum(dx,dz),0)
def line(d,w): return np.exp(-np.minimum(abs(d)/w,12)**2)
def pattern(th,z,x,side,color=False):
    th=(th+np.pi)%(2*np.pi)-np.pi
    X=th*.117
    front=np.sin(th)<0
    # Angular panel draft stays continuous over the original UV seam at the outer leg.
    depth=np.zeros_like(z)
    shade=np.ones_like(z)
    shade-=.26*line(X-.064,.0018)+.13*line(X-.068,.0009)
    shade-=.30*line(z-.017,.0018)
    pmask=np.zeros_like(z)
    lw=PK.get('lw',1.0)   # scale of seam line widths (1 = Astra's aj12)
    for (z0,z1,ww,flap,xo,zl) in PK.get('pockets',[(.466,.742,.100,.057,.060,.568),(.151,.350,.092,.060,.060,None)]):
        # Shallow bellows and an overlapping flap with rounded front corners.
        xp=X+xo-.008*(z-z0)
        body=panel(xp,z,-ww,ww,z0,z1,PK.get('corner',.004))
        lip=z1-flap+PK.get('lipcurve',.010)*(xp/ww)**2
        cover=np.minimum(panel(xp,z,-ww-.003,ww+.003,z0,z1+.002,PK.get('fcorner',.007)),z-lip)
        pmask=np.maximum(pmask,smooth((body+.006)/.008))
        # Wide, gentle dip under the patch so its face sits near the old leg line (no outward silhouette bump).
        depth-=PK.get('sink',0)*smooth((body+PK.get('sinkm',.03))/PK.get('sinkm',.03))
        if PK.get('fshadow',0):
            # Soft drop shadow cast by the flap onto the pocket face just below the lip.
            shade-=PK['fshadow']*smooth((z-lip+.009)/.007)*smooth((lip-z)/.0015)*(body>0)
        depth+=PK.get('bd',.011)*smooth(body/PK.get('br',.008))+PK.get('cd',.005)*smooth(cover/PK.get('cr',.004))
        shade-=PK.get('ek',1)*.51*line(body+.001*lw,.0028*lw)+.21*line(body-.0045*lw,.001*lw)
        shade+=PK.get('hk',1)*.11*line(body-.002*lw,.0011*lw)
        shade-=PK.get('ek',1)*.45*line(cover+.001*lw,.0032*lw)+.18*line(cover-.004*lw,.00085*lw)
        shade+=PK.get('hk',1)*.12*line(cover-.0015*lw,.0009*lw)
        if PK.get('stitch',0):
            # Double top-stitching inset from the pocket and flap edges (drawing: fine light dashed seams).
            dash=(np.sin(np.where(abs(abs(xp)-ww)<.006,z,xp)*2200)>-.2)
            for b_,ins in ((body,.0035),(cover,.0030)):
                shade+=PK['stitch']*dash*line(b_-ins,.00045)*(b_>0)
        if zl is not None:
            lower=zl+.008*(xp/ww)**2
            inside=(body>0)&(z<z1-flap)
            shade-=.30*line(z-lower,.0025*lw)*inside
            shade+=.09*line(z-lower-.002*lw,.0015*lw)*inside
            depth+=PK.get('ld',.004)*smooth((z-lower)/PK.get('lr',.003))*smooth(body/.005)
        shade+=PK.get('face',.065)*smooth(body/.004)
        shade-=PK.get('gusset',.13)*line(abs(xp)-ww+.014,.0025)*smooth((z-z0)/.015)*smooth((lip-z)/.015)
    flat=1-PK.get('flat',0)*pmask   # pocket faces are taut patches: damp cloth undulation under them
    # Belt follows the curved waist. Fly and rear welt pockets use physical front/back coordinates.
    beltline=.936+.009*(abs(x)/.15)**2
    belt=smooth((z-beltline)/.0016)
    depth+=.0025*belt
    shade-=.35*line(z-beltline+.001,.002)
    fly=abs(x+.003)
    shade-=front*.45*line(fly,.0022)*smooth((z-.701)/.032)
    if side==1:
        track=.006+.016*smooth((z-.713)/.055)
        shade-=front*.35*line(x-track,.0015)*smooth((z-.704)/.012)*smooth((beltline-z)/.008)
    slash=abs(x)-(.106+.094*(.945-z))
    shade-=front*.40*line(slash,.0023)*((z>.772)&(z<beltline))
    rear=panel(abs(x),z,.038,.135,.852+.035*abs(x),.885+.035*abs(x),.005)
    shade-=~front*.47*line(rear,.002)
    depth+=(~front)*.0025*smooth(rear/.004)
    # Smooth cloth tension, knee diagonals, and an asymmetric ankle stack.
    t=th + (.25 if side<0 else 0)
    twist=4.4*t+2.8*z+1.4*np.sin(5*z)
    depth+=flat*.006*np.cos(twist)*smooth((.9-z)/.4)
    shade+=flat*.105*np.cos(twist)*smooth((.95-z)/.43)
    for zc,amp,w,off in [(.057,.013,.017,.4),(.112,.016,.019,2.2),(.186,.008,.026,1.4),(.416,.003,.03,2.6),(.71,.003,.022,1.8)]:
        center=zc+(.031 if zc<.2 else .052)*np.cos(t*2+off)+.018*np.sin(1.0*t+side+.8*off)
        d=z-center
        depth+=flat*.79*amp*(line(d,w)-.48*line(d+w*1.18,w*.65))
        shade+=flat*amp*6.5*(line(d,w)-1.65*line(d+w*.98,w*.65))
    # Replace the flare's ruler-straight ankle edge with a gathered, shoe-supported hem.
    depth-=.021*(1-smooth((z+.003)/.072))
    if color:
        base=np.zeros(z.shape+(3,),np.float32)+[58,43,35] # BGR indigo
        def paint(m,c): base[:]+=np.asarray(m,dtype=np.float32)[...,None]*(np.array(c)-base)
        paint(belt,[35,31,31])
        paint(belt*(.24*line(z-beltline-.003,.001)+.24*line(z-.967,.001)),[93,83,77])
        # Two belt loops each side of the hip, plus the center back keeper.
        loops=np.minimum(.009-abs(abs(x)-np.where(front,.068,.076)),np.minimum(z-beltline+.011,.976-z))
        loops=np.maximum(loops,np.minimum(.006-abs(x),np.minimum(z-beltline+.005,.975-z))*(~front)-front*.1)
        paint(smooth((loops+.001)/.002),[53,42,37])
        shade-=.48*line(loops,.0016)
        button=np.hypot(x-.001,z-.951)
        paint(front*(button<.007),[25,24,23]);paint(front*line(button-.0054,.0011),[112,105,96])
    for is_front in (True,):
        if is_front and side<0: continue
        if is_front:
            # Follow one meridian on the wearer's left thigh, with a slight lean.
            u=np.where(front,x-(.085+.056*(.95-z)),1.)
            zlo,zhi=.474,.946
            bw=.014
            heights=(.747,.687)
        else:
            u=X+.078+.022*(z-.45)
            zlo,zhi=.275,.574
            bw=.0115
            heights=(.490,)
        strap=panel(u,z,-bw,bw,zlo,zhi,.0015)
        leather=(~np.asarray(is_front))&(z>.543)
        depth+=.0025*smooth(strap/.002)
        if color:
            paint(smooth((strap+.001)/.0016),[46,117,219])
            paint(smooth((strap+.001)/.0016)*leather,[40,35,32])
            shade-=.26*line(strap+.0004,.0012)
            shade+=.13*line(strap-.002,.00075)
            stitch=(abs(abs(u)-bw+.002)<.00055)&(np.sin(z*1800)>0)&(strap>0)
            paint(.6*stitch,[86,150,222])
        for zz in heights:
            out=panel(u,z,-bw-.003,bw+.003,zz-.013,zz+.013,.004)
            hole=panel(u,z,-bw+.0019,bw-.0019,zz-.007,zz+.007,.002)
            frame=np.minimum(out,-hole)
            bar=np.minimum(out,.003-abs(z-zz+.001))
            hardware=np.maximum(frame,bar)
            depth+=.0045*smooth(hardware/.0015)
            if color:
                paint(smooth((out+.0008)/.0015),[33,30,28])
                paint(smooth(hole/.0015),[79,68,59])
                paint(smooth(hardware/.001),[32,29,26])
                paint(.80*line(out-.002,.0012)+.36*line(hole,.0011),[102,95,88])
    if color:
        rng=np.random.default_rng(3)
        grain=rng.normal(1,.024,z.shape)
        weave=1+PK.get('weave',.024)*np.sin(2*np.pi*(X*PK.get('wfx',290)+z*PK.get('wfz',250)))
        if PK.get('grain2',0):
            # Coarser slub noise (~2-3 mm) so the twill reads at camera distance instead of averaging to flat rubber.
            g2=cv2.GaussianBlur(rng.normal(0,1,z.shape).astype(np.float32),(0,0),2.2); grain=grain+PK['grain2']*g2/g2.std()
        return np.clip(base*(shade*weave*grain)[...,None],4,245).astype(np.uint8)
    return depth

for leg,side in enumerate((1,-1)):
    V=grids[leg]
    th=np.broadcast_to(np.linspace(0,2*np.pi,161),V.shape[:2])
    s=np.broadcast_to(np.linspace(0,1,300)[:,None],th.shape)
    z=V[...,2].copy()
    cen=(V[:,:160,:2].max(1)+V[:,:160,:2].min(1))/2
    rad=V[...,:2]-cen[:,None,:]; rad/=np.maximum(np.linalg.norm(rad,axis=2,keepdims=True),1e-8)
    # Remove the old regular ripple in the lower 20 cm before forming the new stack.
    filt=gaussian_filter1d(V[...,:2],6,axis=0,mode='nearest')
    V[...,:2]+=(filt-V[...,:2])*smooth((.24-z)/.08)[...,None]
    V[...,2]-=.027*smooth((z-.82)/.18)
    hem=-.025+.079*np.maximum(-np.sin(th-.17),0)**2.3+.006*np.cos(2*th+side)
    V[...,2]+=(hem-V[0:1,:,2])*(1-smooth(s/.22))
    # Fold both halves into a single pelvis above the crotch. The inseams meet on the center planes.
    hip=smooth((s-.646)/.13)
    ang=(th+np.pi)%(2*np.pi)-np.pi
    wid=np.max(abs(V[...,0]),axis=1)[:,None]
    ymin=V[...,1].min(1)[:,None]; ymax=V[...,1].max(1)[:,None]
    yc=(ymin+ymax)/2;yr=(ymax-ymin)/2
    av=np.clip((abs(ang)/np.pi)*1.016,0,1)*np.pi/2
    V[...,0]=(1-hip)*V[...,0]+hip*(side*wid*np.cos(av))
    V[...,1]=(1-hip)*V[...,1]+hip*(yc+np.sign(ang)*yr*np.sin(av))
    fit(V)
    z=V[...,2]; dep=pattern(th,z,V[...,0],side)
    dep*=1-hip*np.clip((abs(ang)-2.65)/.40,0,1)
    V[...,:2]+=rad*dep[...,None]
    # Draw in the back and side of the cuff over the existing heel. The front breaks above the tongue.
    taper=1-smooth(s/.165)
    V[...,1]-=taper*(.038*np.maximum(np.sin(th),0)**1.15+.034*np.maximum(-np.sin(th),0)**1.2)
    V[...,0]+=taper*(side*.163-V[...,0])*.06
    V[...,0]+=side*.019*taper*np.maximum(-np.sin(th),0)
    fit_hem(V,side)
    V[:,-1]=V[:,0]
    texw=N//2
    theta=np.broadcast_to((np.arange(texw)+.5)/texw*2*np.pi,(N,texw))
    xx=np.broadcast_to(((np.arange(texw)+.5)/texw*160)[None],theta.shape).astype('f')
    yy=np.broadcast_to((1-(np.arange(N)+.5)/N)[:,None]*299,theta.shape).astype('f')
    lookup=cv2.remap(V.astype('f'),xx,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    start=N//2 if side>0 else 0
    atlas[:,start:start+texw]=pattern(theta,lookup[...,2],lookup[...,0],side,True)
# Remove the doubled internal crotch wall above the saddle and join the shell edges.
F=G['F']; col=F%161; row=(F%48300)//161
keep=~((row.min(1)>=201)&(col.min(1)>=79)&(col.max(1)<=81))
newf=[]; newuv=[]; W=G['W'].reshape(2,300,161,-1)
for c in (79,81):
    for j in range(201,300):
        grids[:,j,c,0]=0
        grids[:,j,c,1:]=grids[:,j,c,1:].mean(0)
        W[:,j,c]=W[:,j,c].mean(0)
# Weld the coincident seams in index space while retaining separate left/right texture islands.
F=F[keep].copy()
for c in (79,81):
    ids=(F>=48300)&((F%48300)//161>=201)&(F%161==c)
    F[ids]-=48300
G['UV']=G['UV'][keep]; G['F']=F;G['W']=W.reshape(-1,W.shape[-1])
G['V']=grids.reshape(-1,3)
np.savez(OUT+'_pants.npz',**G)
cv2.imwrite(OUT+'_pants.png',atlas)
