"""Opus J5 copy of Astra jacket.py: only the TEXTURE is used (spliced into the GLB). PATCH_K scales the 1420 patch, PATCH_TURN its forward turn (rad, Astra .48). Writes tmp/jacket_tex_<tag>.png.
Loft open jacket panels and tailored sleeves. Each pattern piece owns its own UV tile."""
import numpy as np, cv2, json, sys
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
sys.path.insert(0,'tools')
import cam, garm
from jbglb import gl
old=np.load('../collab_body/garm/xjb09/jacket.npz')
import os
dec=json.load(open('decals.json'))
PK=float(os.environ.get('PATCH_K','1'));PT=float(os.environ.get('PATCH_TURN','.48'));TAG=os.environ.get('TAG','x')
dec['patch']['dot_d']*=PK
VS=[];FS=[];UV=[];SL=[];WW=[]
atlas=np.zeros((2048,2048,3),np.uint8)
def line(x,w):return np.exp(-np.minimum(abs(x)/w,12)**2)
def ss(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def loft(q,st,range_):return PchipInterpolator(st,range_)(np.clip(q,st[0],st[-1]))
def torso(u,v):
    st=[0,.085,.14,.32,.56,.72,.81,.90,.925,1]
    z=loft(v,st,[.997,1.026,1.04,1.09,1.162,1.225,1.270,1.311,1.314,1.334])
    rx=loft(v,st,[.131,.132,.135,.138,.144,.153,.158,.082,.080,.068])
    front=loft(v,st,[-.119,-.120,-.122,-.125,-.130,-.097,-.061,-.042,-.042,-.043])
    back=loft(v,st,[.090,.091,.094,.097,.100,.110,.124,.111,.110,.100])
    opening=loft(v,st,[.051,.05,.05,.05,.05,.05,.048,.031,.030,.026])
    amin=np.arcsin(opening/rx)
    a=amin+(2*np.pi-2*amin)*u
    cy=(front+back)*.5; ry=(back-front)*.5
    # Small shoulder rise on the medial yoke, and a gently dipped back hem.
    z=z-.011*np.cos(a*2)*line(v-.815,.065)-(.023*(.5-.5*np.cos(a))+.010*np.sin(a)**2-.005*np.maximum(np.cos(a),0)**2)*(1-ss(v/.25))
    z=z+.005*np.cos(a)*ss((v-.92)/.08)
    z+=.012*ss((v-.67)/.19)*(1-ss((v-.92)/.08))*ss((.63-np.cos(a))/.65)
    d=.0025*np.cos(16*a+5*v)*line(v-.17,.11)+.0018*np.cos(10*a-4*v)*line(v-.52,.24)
    # A rounded rectangular cross section clears the whole bust breadth and releases to a straight hem.
    cs=np.cos(a)
    y=cy-(ry+d)*np.sign(cs)*abs(cs)**(1-.61*ss((v-.012)/.13)*(1-ss((v-.63)/.2)))
    y-=.013*line(z-1.115,.070)*ss(cs/.4)
    # Let the back rib band pass outside the waistband on both rear quarters.
    rear=ss((-.08-cs)/.42)*(1-ss(v/.17))
    return np.stack([(rx+d+.016*rear)*np.sin(a),y+.010*rear,z],-1),a
def sleeve(u,v,side):
    # From cuff (v=0) to shoulder point. Axis bends at the elbow.
    st=[0,.075,.095,.14,.24,.46,.70,.80,.88,.95,1]
    z=loft(v,st,[.787,.825,.829,.849,.9,.997,1.113,1.166,1.213,1.257,1.284])
    cx=loft(v,st,[.269,.265,.265,.260,.248,.225,.198,.186,.176,.169,.153])
    cy=loft(v,st,[-.031,-.025,-.024,-.020,-.008,.014,.020,.022,.024,.025,.024])
    radius=loft(v,st,[.026,.029,.039,.045,.048,.049,.050,.052,.053,.042,.005])
    a=u*2*np.pi
    radius+=.0035*line(v-.69,.21)
    cx-=.0045*line(v-.69,.21)
    radius=radius+.0065*line(v-.078,.045)*ss((-np.cos(a)-.2)/.5)
    # Gather cloth on either side of the cuff without corrugating the entire arm.
    d=.0038*np.cos(8*a+1.2*np.sin(14*v))*line(v-.121,.060)+.003*np.sin(4*a+7*v)*line(v-.32,.16)
    d+=.0035*line(v-.23-.055*np.sin(a+1),.028)-.0025*line(v-.27-.055*np.sin(a+1),.022)
    z=z-.009*np.cos(a)*np.sin(np.pi*v)+.010*np.cos(a)*(1-ss(v/.17))
    return np.stack([side*(cx+(radius+d)*np.cos(a)),cy+(radius*1.24+d)*np.sin(a),z],-1),a
def art(c,P,gate,key):
    dc=dec[key]; im=cv2.imread(dc['img'],cv2.IMREAD_UNCHANGED)
    im=cv2.resize(im,(256,max(1,round(256*im.shape[0]/im.shape[1]))),interpolation=cv2.INTER_AREA)
    pp=cam.project(gl(P.reshape(-1,3)),dc['view'])[0].reshape(P.shape[:-1]+(2,))
    size=dc['dot_d']; x=(pp[...,0]-dc['dot_c'][0])/size+.5; y=(pp[...,1]-dc['dot_c'][1])/(size*im.shape[0]/im.shape[1])+dc['dot_cy_frac']
    rgba=cv2.remap(im,(x*im.shape[1]-.5).astype('f'),(y*im.shape[0]-.5).astype('f'),cv2.INTER_LINEAR)
    a=rgba[...,3:4]/255*gate[...,None]; ink=rgba[...,:3].astype(float)
    if key in ('chest','back'):
        ink*=np.where(((ink[...,0]-ink[...,2])>15)[...,None],[.84,.76,.76],1)
    return c*(1-a)+ink*a
def piece(side,x0,x1,y0,y1):
    isarm=side!=0
    def surface(u,v):return sleeve(u,v,side) if isarm else torso(u,v)
    nx,ny=(80,64) if isarm else (144,100)
    u,v=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny))
    P,a=surface(u,v); idx=np.arange(nx*ny).reshape(ny,nx)
    a0,b,c,d=idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]
    f=np.concatenate([np.stack([a0,b,c],-1).reshape(-1,3),np.stack([a0,c,d],-1).reshape(-1,3)])
    if side<0:f=f[:,::-1]
    p=P.reshape(-1,3)
    # Remove the torso side faces concealed by sleeves above the underarm.
    if not isarm:
        # Retain the underlying shoulder top, whose epaulets sit on the ridge.
        pass
    mask=old['sleeve'] if isarm else ~old['sleeve']
    _,ii=cKDTree(old['V'][mask]).query(p,k=4)
    dist=np.linalg.norm(old['V'][mask][ii]-p[:,None],axis=-1); wt=1/(dist+.003)**2; wt/=wt.sum(1,keepdims=True)
    w=(old['W'][mask][ii]*wt[:,:,None]).sum(1)
    # The back stand and yoke attach to the clavicle. Transfer the humeral contribution
    # to its parent inside the back neckline so arm elevation cannot drag the collar.
    if not isarm:
        transfer=ss((p[:,2]-1.256)/.035)*ss((p[:,1]-.03)/.04)*ss((.146-abs(p[:,0]))/.032)
        bones=list(old['names'])
        for shoulder in ('Left','Right'):
            arm=bones.index(shoulder+'Arm'); clavicle=bones.index(shoulder+'Shoulder')
            share=w[:,arm]*transfer
            w[:,arm]-=share;w[:,clavicle]+=share
    VS.append(p);FS.append(f+sum(map(len,VS[:-1])));WW.append(w);SL.append(np.full(len(p),isarm))
    uv=np.stack([(x0+.5+u*(x1-x0-1))/2048,1-(y0+.5+(1-v)*(y1-y0-1))/2048],-1).reshape(-1,2);UV.append(uv[f])
    # Texture directly on the unrolled panel. No projection of silhouettes or baked lighting.
    u,v=np.meshgrid(np.linspace(0,1,x1-x0),np.linspace(1,0,y1-y0))
    P,a=surface(u,v); x,y,z=P.transpose(2,0,1)
    if isarm:
        h=z-.27*(abs(x)-.198)
        stripe=(h>1.073)&(h<1.123)
        cuff=v<.084
        shade=1-.22*line(v-.084,.006)-.09*line(v-.010,.004)+.036*np.cos(a*75)*cuff
        shade-=.08*line(np.sin(a+.06),.025)*np.clip(v/.09,0,1)
        shade+=.035*np.cos(8*a+v*4)*line(v-.17,.13)
        cap=v-(.931+.042*np.cos(a))
        shade-=.17*line(cap,.004)+.045*line(cap-.014,.003)
        shade+=.035*line(cap+.008,.004)
        for vc,phase in [(.19,.5),(.27,2.4),(.36,1.7),(.50,1.2)]:
            fold=v-vc-.060*np.cos(a+phase)
            shade-=.068*line(fold,.014)*(.4+.6*np.cos(a-phase)**2)
            shade+=.033*line(fold-.021,.023)
    else:
        stripe_h=z+.014*(1-np.cos(a))
        stripe=(stripe_h>1.136)&(stripe_h<1.179)&(np.cos(a)>0)
        edge=np.minimum(u,1-u)*(2*np.pi-.7)*.120
        shade=1-.20*line(v-.088,.005)-.13*line(v-.014,.004)+.034*np.cos(240*a)*(v<.085)
        shade-=.17*line(v-.923,.005)+.16*line(v-.986,.004)
        shade-=.20*line(edge-.008,.0012)+.25*line(edge,.002)
        shade+=.027*np.cos(14*a-v*4)*line(v-.25,.22)
        # Topstitched armhole on the front/back yokes.
        seam=np.abs(np.sin(a))-(.82+.10*ss((.70-v)/.20))
        shade-=.26*line(seam,.017)*ss((v-.40)/.12)*(1-ss((v-.80)/.10))
        shade+=.055*line(seam-.020,.010)*ss((v-.40)/.12)*(1-ss((v-.80)/.10))
    base=np.where(stripe[...,None],[45,111,202],[190,193,198])
    C=np.clip(base*shade[...,None],0,255)
    if not isarm:
        C=art(C,P,np.cos(a)>.3,'chest');C=art(C,P,np.cos(a)<-.45,'back')
        # Zip tapes, teeth and facing seam directly on both cut edges.
        C=np.where(((edge<.0044)&(v<.913))[...,None],np.stack([99+19*np.sin(z*2150)]*3,-1),C)
    elif side==1:# Turn the patch slightly toward the open front while retaining the drawn diameter.
        if os.environ.get('PATCH_ROT'):  # Opus J5: true turn around the sleeve tube (sample the surface at a+PT) instead of the y-shift approximation
            shifted,_=sleeve(u+PT/(2*np.pi),v,side)
        else:
            shifted=P.copy()
            shifted[...,1]+=.068*(np.sin(a+PT)-np.sin(a))
        C=art(C,shifted,np.cos(a+PT)>float(os.environ.get('PATCH_GATE','.27')),'patch')
    atlas[y0:y1,x0:x1]=np.clip(C,0,255).astype(np.uint8)
    atlas[y0-2:y0,x0:x1]=atlas[y0:y0+1,x0:x1];atlas[y1:y1+2,x0:x1]=atlas[y1-1:y1,x0:x1]
    atlas[y0-2:y1+2,x0-2:x0]=atlas[y0-2:y1+2,x0:x0+1];atlas[y0-2:y1+2,x1:x1+2]=atlas[y0-2:y1+2,x1-1:x1]
piece(0,4,2044,4,1016);piece(1,4,1020,1024,2044);piece(-1,1028,2044,1024,2044)
0 and np.savez('garm/jacket.npz',V=np.concatenate(VS),F=np.concatenate(FS),UV=np.concatenate(UV),W=np.concatenate(WW),sleeve=np.concatenate(SL),names=old['names'])
cv2.imwrite(f'tmp/jacket_tex_{TAG}.png',atlas)
