"""Fraction of the source decal facing and visible in four calibrated cameras.
Integrate the Jacobian of the single artwork's UV map, independent of its white/black ink.
Use a sleeve-ID pass to remove actual silhouette/hair occlusion. UVs at the longitudinal seam
are periodic. Interior map points are never counted twice on these two sleeve fits.
"""
import ast,json
from panels import *
from splice import Splice
from scipy.interpolate import PchipInterpolator
from jbglb import gl
import cam
def old_map(u,v):
    source=ast.parse((OPUS/'oj_patch_tex.py').read_text())
    defs=[n for n in source.body if isinstance(n,ast.FunctionDef) and n.name in ('ss','line','loft','sleeve')]
    ns=dict(np=np,PchipInterpolator=PchipInterpolator)
    exec(compile(ast.Module(body=defs,type_ignores=[]),'oj_patch_tex','exec'),ns)
    shift=.70
    virt,_=ns['sleeve'](u+shift/(2*np.pi),1-v,1)
    xy,_=cam.project(gl(virt.reshape(-1,3)),'profile')
    x,y=xy.reshape(*u.shape,2).transpose(2,0,1)
    return ((x-941.2)/(41.8*1.15)+.5,(y-326.8)/(41.8*1.15)+.5,np.cos(2*np.pi*u+shift)>-.2)
def calc(tag,idtag):
    g=Splice('build/'+tag+'.glb');uv=g.attr('JadeJacket2','TEXCOORD_0')*2048
    ids=np.flatnonzero((uv[:,1]>1023)&(uv[:,0]<1022))
    grid=ids[np.lexsort((uv[ids,0],np.round(uv[ids,1],2)))].reshape(64,80)
    uvgrid=g.attr('JadeJacket2','POSITION')[grid]
    # Restrict the integration to the upper arm; sample at actual atlas resolution.
    yy,xx=np.mgrid[1140:1480,4:1019];u=(xx-4)/1015;v=(yy-1024)/1019
    pos=cv2.remap(uvgrid.astype('f'),(u*79).astype('f'),(v*63).astype('f'),cv2.INTER_LINEAR)
    if tag=='base':x,y,gate=old_map(u,v)
    else:
        x=(.024+.017-pos[:,:,2])/.082;y=.5+(1.125-pos[:,:,1])/.091
        a=(u*2*np.pi+np.pi)%(2*np.pi)-np.pi;gate=(a>=-1.75)&(a<1.2)
    # Position derivatives from the actual rings avoid remap's 1/32-pixel quantisation.
    from scipy.ndimage import map_coordinates
    pos=np.stack([map_coordinates(uvgrid[:,:,i],[v*63,u*79],order=1,mode='nearest') for i in range(3)],-1).astype(float)
    if tag!='base':x=(.041-pos[:,:,2])/.082;y=.5+(1.125-pos[:,:,1])/.091
    dv,du=np.gradient(pos,axis=(0,1));normal=np.cross(dv,du)
    if normal[160,0,0]<0:normal=-normal
    path=json.loads((OPUS/'decals.json').read_text())['patch']['img']
    art=cv2.imread(path,-1);alpha=cv2.remap(art[:,:,3],(x*art.shape[1]-.5).astype('f'),(y*art.shape[0]-.5).astype('f'),cv2.INTER_LINEAR)/255
    xv,xu=np.gradient(x);yv,yu=np.gradient(y)
    jac=abs(xu*yv-xv*yu)*gate*alpha
    out={}
    for view in C.views:
        look=cam.basis(cam.YAW[view])[2];fr=(normal@look)>0
        xy,_=cam.project(pos.reshape(-1,3),view);xy[:,0]-=C.centers[C.views.index(view)]-224
        xy=np.rint(xy).astype(int);im=C.render('audit/'+idtag,view).astype(int)
        mask=im[:,:,1]-np.maximum(im[:,:,2],im[:,:,0])>35
        # Include a one-pixel AA rim; sampling is in registered drawing pixels.
        mask=cv2.dilate(mask.astype('uint8'),np.ones((3,3),'uint8'))>0
        vis=mask[xy[:,1],xy[:,0]].reshape(x.shape)
        out[view]=dict(frontfacing_pct=round(100*float(jac[fr].sum()/jac.sum()),1),
                       visible_pct=round(100*float(jac[fr&vis].sum()/jac.sum()),1))
    return dict(integrated_alpha=float(jac.sum()),source_alpha=float(art[:,:,3].mean()/255),views=out)
if __name__=='__main__':
    print(json.dumps({'base':calc('base','base_arm_id'),'final':calc('aj60','final_arm_id')},indent=1))
