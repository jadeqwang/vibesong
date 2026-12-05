"""Opaque nostril UV patch. Unique texels per MakeHuman quad preserve folded sill and pit surfaces."""
from pathlib import Path
import sys,json
import numpy as np
import cv2
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parents[1]
src,tag=sys.argv[1:3]
region=sys.argv[3] if len(sys.argv)>3 else 'nose'
b=np.load(root/f'build/{src}_base.npz')
raw=np.load(root/'build/r13d_base.npz')
v=b['Body/V']; tri=b['Body/tri']; tm=raw['Body/tri_mat']; centre=v[tri].mean(1)
skin=np.isin(tm,[list(raw['Body/mats']).index(n) for n in ('MH_Face','MH_Inner')])
sel=skin & (abs(centre[:,0])<.025) & (centre[:,1]>1.428) & (centre[:,1]<1.46) & (centre[:,2]>.096)
if region=='lip':
    sel=skin & (abs(centre[:,0])<.033) & (centre[:,1]>1.397) & (centre[:,1]<1.430) & (centre[:,2]>.098)
poly=b['Body/tri_poly']; chosen=np.unique(poly[sel])
# Use a superset of the feathered patch, so all outside edges preserve their source colours.
tile=32; columns=int(np.ceil(np.sqrt(len(chosen)))); size=2**int(np.ceil(np.log2(columns*tile)))
atlas=np.zeros((size,size,3),np.uint8); changed=np.full_like(b['Body/loop_uv'],-1.)
old=cv2.imread(str(root/f'build/{src}_tex_final.png'))
views={r['name']:r for r in json.load(open(root/f'build/{src}_shots.json'))}
sh=np.array(json.load(open(root/f'build/{src}_look.json'))['paint']['sh'])
refdir=root.parents[1]/'assets/concepts/charlie_turn_r1'
def frame(shot):
    y,p,r=np.deg2rad([shot[s] for s in ('yaw','pitch','roll')])
    back=np.array([np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p)])
    right=np.cross([0,1,0],back);right/=np.linalg.norm(right);up=np.cross(back,right)
    return np.stack([np.cos(r)*right+np.sin(r)*up,-np.sin(r)*right+np.cos(r)*up,back])
sources=[]
for view,weight in [('head_front',2.),('head_q34_l',1.),('head_q34_r',1.)]:
    shot=views[view];image=cv2.GaussianBlur(cv2.imread(str(refdir/f'{view}.png')),(0,0),.8 if region=='lip' else 1.1)
    sources.append((frame(shot),np.array(shot['target']),1024/shot['ortho'],image,weight))
def sample(im,xy):
    xy=xy.astype(np.float32)
    return cv2.remap(im,xy[:,0:1],xy[:,1:2],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0].astype(float)
def smooth(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def srgb(x):return np.where(x<=.0031308,12.92*x,1.055*x.clip(0,1)**(1/2.4)-.055)
def lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
square=np.array([[3,3],[28,3],[28,28],[3,28]],float)
for i,id in enumerate(chosen):
    ids=np.where(poly==id)[0];loops=np.unique(b['Body/tri_loop'][ids]); corner=square[:len(loops)]
    x0=(i%columns)*tile;y0=(i//columns)*tile
    coords=corner+[x0,y0];changed[loops]=(coords+.5)/size;changed[loops,1]=1-changed[loops,1]
    im=np.zeros((tile,tile,3),np.uint8);known=np.zeros((tile,tile),bool)
    for j in ids:
        ls=b['Body/tri_loop'][j];q=corner[np.searchsorted(loops,ls)];yy,xx=np.mgrid[0:tile,0:tile];bary=(np.stack([xx,yy],-1)-q[0])@np.linalg.inv(q[1:]-q[0]);bc=np.dstack([1-bary.sum(2),bary]);inside=bc.min(2)>=-1e-8;w=bc[inside];pos=w@v[tri[j]];norm=w@b['Body/loop_n'][ls];norm/=np.maximum(1e-8,np.linalg.norm(norm,axis=1,keepdims=True))
        uv=w@b['Body/loop_uv'][ls];uv[:,1]=1-uv[:,1];base=sample(old,uv*[old.shape[1],old.shape[0]]-.5)
        colors=np.zeros_like(base); weights=np.zeros((len(base),1))
        for basis,target,ppm,img,priority in sources:
            cam=(pos-target)@basis.T; xy=cam[:,:2]*[ppm,-ppm]+511.5
            rgb=sample(img,xy)[:,::-1]/255
            x,y,z=(norm@basis.T).T
            harm=np.stack([np.ones_like(x),y,z,x,x*y,y*z,3*z*z-1,x*z,x*x-y*y],1)@sh
            # Gentle shade compensation in steep nostril folds; avoid amplifying grazing-angle noise.
            col=255*srgb(lin(rgb)/harm.clip(.68,1.35))[:,::-1]
            share=priority*np.maximum(z,.12)[:,None]**3
            weights+=share;colors+=share*col
        blend=smooth((.024-abs(pos[:,0]))/.007)*smooth((pos[:,1]-1.429)/.005)*smooth((1.459-pos[:,1])/.006)*smooth((pos[:,2]-.097)/.009)
        if region=='lip':
            blend=smooth((.032-abs(pos[:,0]))/.007)*smooth((pos[:,1]-1.398)/.007)*smooth((1.429-pos[:,1])/.006)*smooth((pos[:,2]-.099)/.006)
        im[inside]=np.rint(base*(1-blend[:,None])+colors/weights*blend[:,None]).clip(0,255);known|=inside
    nearest=distance_transform_edt(~known,return_distances=False,return_indices=True);atlas[y0:y0+tile,x0:x0+tile]=im[tuple(nearest)]
cv2.imwrite(str(root/f'build/{tag}_{region}.png'),atlas)
np.savez(root/f'build/{tag}_{region}.npz',poly=chosen,uv=changed)
print(len(chosen),'nasal quads',size,'square atlas')
