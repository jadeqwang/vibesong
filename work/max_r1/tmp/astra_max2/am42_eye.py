"""Fit a hold-only quarter-eye insert to the socket and the existing directional eye shader."""
import io,sys
import cv2
import numpy as np
from PIL import Image
from scipy.interpolate import RBFInterpolator, PchipInterpolator
from scipy.ndimage import gaussian_filter
from am43_fit import Layers
from am49_optics import sample,pigment,smooth,attach
from xmg_rig import Rig
import xmc_glbappend2 as append

# Coordinates on the existing fixed eye camera, traced on the model.
# The first polygon is the damaged orbital region, the second curve pair the drawing's lids.
eyes={
'RightEye':(
 [(245,173),(257,166),(290,164),(320,166),(342,177),(348,193),(346,213),(331,224),(309,231),(280,228),(259,216),(248,197)],
 [259,266,282,299,316,331,340],[190,189,189,189,189,190,193],[190,197,207,214,215,207,193],
 [317.5,203,15,17,-.16]),
'LeftEye':(
 [(417,196),(430,179),(450,169),(470,165),(480,168),(480,196),(474,217),(460,224),(436,228),(418,220),(414,212)],
 [423,428,438,450,458,465,472],[204,199,193,189,186,184,184],[204,208,212,212,208,200,184],
 [454,198,10.8,16.8,-.19])}

def build_insert(S,side,im):
    polygon,xx,upper,lower,iris=eyes[side]
    poly=np.array(polygon);lo=poly.min(0)-9;hi=poly.max(0)+9;span=hi-lo
    # Normalized signed coverage in native camera pixels. Reconstruct the complexion
    # across just the orbital opening using healthy pixels from the sculpt's own rim.
    h,w=im.shape[:2];mask=np.zeros((h,w),np.uint8);cv2.fillPoly(mask,[poly.astype('int32')],255)
    edge=cv2.distanceTransform(255-mask,cv2.DIST_L2,5)
    skin=(im[:,:,0].astype(float)-im[:,:,2]>32)
    yy,xxx=np.where((edge>2)&(edge<11)&skin);sel=np.arange(0,len(yy),7)
    coords=np.c_[xxx[sel],yy[sel]]
    field=RBFInterpolator(coords,gaussian_filter(im.astype(float),(1.4,1.4,0))[yy[sel],xxx[sel]],smoothing=540.,kernel='thin_plate_spline',neighbors=min(120,len(coords)))
    res=5
    X,Y=np.meshgrid(np.arange(lo[0],hi[0],1/res)+.5/res,np.arange(lo[1],hi[1],1/res)+.5/res)
    # Evaluate the slow complexion field on a small grid; the lash, iris and seam
    # are independently sampled at five texels per native camera pixel.
    gx,gy=np.meshgrid(np.arange(lo[0],hi[0]+2,2),np.arange(lo[1],hi[1]+2,2))
    base=field(np.c_[gx.ravel(),gy.ravel()]).reshape(*gx.shape,3)
    col=sample(base,(X-lo[0])/2,(Y-lo[1])/2)
    t=np.clip((X-xx[0])/(xx[-1]-xx[0]),0,1);taper=np.sin(np.pi*t)
    sx=np.clip(X,xx[0],xx[-1]);top=PchipInterpolator(xx,upper)(sx);bot=PchipInterpolator(xx,lower)(sx)
    above=Y-top;below=bot-Y;ends=np.minimum(X-xx[0],xx[-1]-X)
    cx,cy,rx,ry,tilt=iris;u=(X-cx-tilt*(Y-cy))/rx;v=(Y-cy)/ry
    def mix(a,b,t):return a+(b-a)*t[...,None]
    # Flesh rolls from the crease into the lash. A soft inferior margin keeps
    # both ends continuous without an additional outline or coplanar lid mesh.
    col*=1-(.100*np.exp(-((above+6.7)/2.6)**2)*taper+.105*np.exp(-((below+2.1)/3.4)**2)*taper)[...,None]
    col+=np.array([8.,6.,3.])*np.exp(-((above+3.8)/2.5)**2)[...,None]*taper[...,None]
    sclera=mix(np.array([239.,229.,221.]),np.array([166.,134.,113.]),.28*np.exp(-np.maximum(above,0)/4)+.26*(1-taper)**2+.10*np.exp(-np.maximum(below,0)/3))
    atlas=pigment(S.r.g,S.r.g.J['meshes'][1]['primitives'][0])
    irgb=sample(atlas,(192 if side=='RightEye' else 576)+56*u,192+56*v)
    sclera=mix(sclera,irgb,1-smooth((np.hypot(u,v)-.91)/.10))
    col=mix(col,sclera,smooth((np.minimum.reduce([above,below,ends])+.55)/1.1))
    lash=np.exp(-((above+.35)/(.53+1.5*taper**.55))**2)*smooth((ends+1)/2.4)
    col=mix(col,np.array([55.,35.,27.]),.90*lash)
    # Short tapered upper lashes share the free edge and lie against the lid.
    for base in ([.10,.17,.25] if side=='RightEye' else [.76,.83,.90]):
        point=xx[0]+base*(xx[-1]-xx[0]);rise=1.2
        offset=X-point;length=3.2 if side=='RightEye' else 2.0
        amount=np.clip(offset/(-length if side=='RightEye' else length),0,1)
        line=Y-(PchipInterpolator(xx,upper)(point)-rise*amount)
        stroke=np.exp(-(line/(.24+.41*(1-amount)))**2)*np.sin(np.pi*amount)**.55
        col=mix(col,np.array([65.,41.,30.]),.47*stroke)
    water=np.exp(-((below+.2)/(.50+.4*taper))**2)*smooth(ends/2.5)
    col=mix(col,np.array([150.,103.,82.]),.45*water)
    # Feather the complexion within the actual face silhouette, including the
    # narrow temporal corner of the far eye. The silhouette comes from the body-only render.
    inner=cv2.distanceTransform(mask,cv2.DIST_L2,5)
    signed=inner-edge
    def read(a):return cv2.remap(a.astype('float32'),X.astype('float32'),Y.astype('float32'),cv2.INTER_LINEAR)
    alpha=smooth((read(signed)+3.5)/7)
    fg=np.max(abs(im.astype(int)-im[-1,-1].astype(int)),axis=2)>9
    fgdist=cv2.distanceTransform(fg.astype('uint8'),cv2.DIST_L2,5)
    alpha*=smooth((read(fgdist)-.35)/2.2)
    tex=Image.fromarray(np.uint8(np.clip(np.dstack([col,255*alpha]),0,255)))
    # Sample the posed face along a small fixed grid. Bridge the recessed backing
    # from surrounding tissue; preserve projection while the surface turns in depth.
    nx,ny=28,20;U,V=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny))
    uv=np.c_[U.ravel(),V.ravel()];xy=lo+uv*span;start,ray=S.rays(xy)
    d=S.layer_depth(xy);ix=np.rint(xy).astype(int);onrim=(edge[ix[:,1],ix[:,0]]>0)&np.isfinite(d)&(d<.085)&fg[ix[:,1],ix[:,0]]
    predicted=RBFInterpolator(xy[onrim],d[onrim],smoothing=1200.)(xy)
    depth=np.minimum(np.where(np.isfinite(d),d,np.inf),predicted)-.0035
    world=start+ray*depth[:,None]
    cx,cy,rx,ry,tilt=iris
    a=np.hypot((xy[:,0]-cx-tilt*(xy[:,1]-cy))/rx,(xy[:,1]-cy)/ry)
    # Only the interior pigment follows the eye joint. Pin the lash and
    # canthi to Head so changes in pitch cannot pull the free margin into a V.
    xxcl=np.clip(xy[:,0],xx[0],xx[-1])
    upper_distance=xy[:,1]-PchipInterpolator(xx,upper)(xxcl)
    lower_distance=PchipInterpolator(xx,lower)(xxcl)-xy[:,1]
    edge_distance=np.minimum(upper_distance,lower_distance)
    wt=(1-smooth((a-.60)/.65))*.24*smooth(edge_distance/5.0)
    r=S.r;J=np.zeros((len(xy),4),int);J[:,0]=r.bi['Head'];J[:,1]=r.bi[side]
    W=np.zeros_like(J,float);W[:,0]=1-wt;W[:,1]=wt
    A=(r.mats(S.pose)[J]*W[:,:,None,None]).sum(1);R=A[:,:3,:3]
    rest=np.linalg.solve(R,(world-A[:,:3,3])[:,:,None])[:,:,0]
    direction=np.array([np.sin(np.deg2rad(-16)),0.,np.cos(np.deg2rad(-16))])
    normals=np.linalg.solve(R,np.broadcast_to(direction[:,None],(len(R),3,1)))[:,:,0]
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    faces=[]
    for j in range(ny-1):
        for i in range(nx-1):
            a=j*nx+i;faces.extend(((a,a+nx,a+1),(a+1,a+nx,a+nx+1)))
    hidden=r.pos[side]+.000001*(rest-r.pos[side])
    uv=np.clip(uv,.000001,.999999);uv[:,0]+=2
    return dict(name='MaxQuarterLid'+side,V=hidden,N=normals,J=J,W=W,UV=uv,F=np.asarray(faces),material=dict(name='JadeLashPaintAaw1BridgeMaxHold'+side,alphaMode='BLEND',doubleSided=True)),rest,tex

def build(out):
    src='build/am32.glb';S=Layers(src,'build/am32_pose.json');parts=[];images=[];goals={}
    im=np.asarray(Image.open('audit/am40/probe/eye_-16_0_body.png').convert('RGB'))
    for side in eyes:
        part,rest,img=build_insert(S,side,im);name=part['name'];part['material']['tex']=len(images)
        buf=io.BytesIO();img.save(buf,'PNG');images.append((name,buf.getvalue()));parts.append(part);goals[name]=rest
    temp='audit/am42_parts.glb';append.append(src,temp,parts,images)
    g=Rig(temp,meshes=()).g;clip=next(a for a in g.J['animations'] if a['name']=='Max Guitar Hold')
    for node,n in enumerate(g.J['nodes']):
        if n.get('name') in goals:
            m=g.J['meshes'][n['mesh']];pr=m['primitives'][0]
            attach(g,m,node,clip,[goals[n['name']]-g.get(pr['attributes']['POSITION'])])
    g.save(out)
if __name__=='__main__':build(sys.argv[1])
