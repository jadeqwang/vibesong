"""Repaint a selected anatomical region in the shared UV atlas. Protect front-visible texels in either profile."""
from pathlib import Path
import sys
import cv2
import numpy as np
from fitlib import Scene,T,DEV,W15,R2,vnormals,torch,dr,ctx,shot_to_cam,cam_basis,project,sh9,F,json

tag, region = sys.argv[1:3]
root=Path(W15)
st=np.load(root/f'build/{tag}_fit.npz')
scene=Scene(root/'build/r13d_base.npz')
body=T(st['Vb'])
tri=scene.btri.long()
normals=vnormals(body,scene.ntri)
sh=T(st['sh'])
shots={s['name']:s for s in json.load(open(root/f'build/{tag}_shots.json'))}
texture_file=str(root/f'build/{tag}_tex_final.png')
texture=cv2.imread(texture_file)
height,width=texture.shape[:2]
views=['head_front'] if region!='profile' else ['head_profile_l','head_profile_r']
# Triangles in folded anatomy share a tiny area of UVs. Only paint front-facing visible skin.
face_tri=tri[(scene.tri_inner<.5) & (body[tri][:,:,1].mean(1)>1.335)]
def depth_info(cam):
    basis=cam_basis(cam['yaw'],cam['pitch'],cam['roll'])
    face=face_tri[(torch.linalg.cross(body[face_tri[:,1]]-body[face_tri[:,0]],body[face_tri[:,2]]-body[face_tri[:,0]])@basis[2])>0]
    clip,_,depth=project(body,cam,2048)
    clip[:,1]*=-1
    rast,_=dr.rasterize(ctx(),clip[None],face.int(),(2048,2048))
    z,_=dr.interpolate(depth[:,None].contiguous()[None],rast,face.int())
    return basis,z[0,:,:,0]
front=shot_to_cam(shots['head_front'])
fb,fdepth=depth_info(front)
def visible(pos,cam,z):
    _,pix,depth=project(pos,cam,2048)
    xy=pix.long().clamp(0,2047)
    return (pix>=0).all(1)&(pix<2048).all(1)&(depth>=z[xy[:,1],xy[:,0]]-.0007),pix*.5
for view in views:
    cam=shot_to_cam(shots[view]); basis,depth=depth_info(cam)
    tnorm=torch.linalg.cross(body[tri[:,1]]-body[tri[:,0]],body[tri[:,2]]-body[tri[:,0]])
    sel=(scene.tri_inner<.5)&(tnorm@basis[2]>0)&(body[tri][:,:,1].mean(1)>1.335)&T(scene.cls['face'],torch.bool)
    triangles=tri[sel]
    uv=scene.buv.reshape(-1,3,2)[sel].reshape(-1,2)
    clip=torch.cat((uv*2-1,torch.zeros_like(uv[:,:1]),torch.ones_like(uv[:,:1])),1)
    idx=torch.arange(len(uv),device=DEV,dtype=torch.int32).reshape(-1,3)
    # Tile UV rows to avoid 4K full-atlas working buffers.
    ref=cv2.imread(str(Path(R2)/f'{view}.png'))
    lm=np.load(root/f'metric/ref/{view}_mp.npy')
    masks=np.load(root/f'metric/ref/{view}_masks.npz')
    weights=np.zeros(ref.shape[:2],np.float32)
    if region=='nose':
        cv2.ellipse(weights,tuple(lm[4,:2].astype(int)),(44,40),0,0,360,1,-1)
    elif region=='mouth':
        centre=lm[[61,291,13,14],:2].mean(0)
        cv2.ellipse(weights,tuple(centre.astype(int)),(71,34),0,0,360,1,-1)
    elif region=='brows':
        for ids in ([70,63,105,66,107],[300,293,334,296,336]):
            cv2.polylines(weights,[lm[ids,:2].astype(np.int32)],False,1,28)
    elif region=='profile':
        weights[:]=1
    else:
        raise ValueError(region)
    weights=cv2.GaussianBlur(weights,(0,0),6)*cv2.erode(masks['face'].astype(np.uint8),np.ones((5,5),np.uint8))
    if region=='profile':
        weights*=1-cv2.dilate((masks['sclera']|masks['dark']).astype(np.uint8),np.ones((5,5),np.uint8))
    count=0
    for lo in range(0,height,256):
        size=min(256,height-lo)
        cl=clip.clone(); cl[:,1]=((clip[:,1]+1)*height/2-lo)*2/size-1
        r,_=dr.rasterize(ctx(),cl[None],idx,(size,width))
        use=r[0,:,:,3]>0
        val,_=dr.interpolate(torch.cat([body,normals],1)[triangles].reshape(-1,6).contiguous()[None],r,idx)
        pos,n=val[0][use].split(3,dim=1)
        if not len(pos):continue
        n=F.normalize(n,dim=1)
        vis,pix=visible(pos,cam,depth)
        if region=='profile':
            vf,_=visible(pos,front,fdepth)
            vis &= ~(vf & (n@fb[2]>0))
        xx,yy=pix.round().long().clamp(0,1023).T
        w=T(weights)[yy,xx]*vis*((n@basis[2]-.18)/.45).clamp(0,1)
        pick=w>.005
        if not pick.any():continue
        norm=(n[pick]@basis.T)
        shade=(sh9(norm)[:,:,None]*sh).sum(1).clamp(.25,2)
        point=pix[pick].cpu().numpy()
        from scipy.ndimage import map_coordinates
        xy=[point[:,1]-.5,point[:,0]-.5]
        rgb=np.stack([map_coordinates(ref[:,:,ch],xy,order=1,mode='nearest') for ch in (2,1,0)],1)/255.
        linear=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)/shade.cpu().numpy()
        col=np.where(linear<.00313,linear*12.92,1.055*linear.clip(0,1)**(1/2.4)-.055)[:,::-1]*255
        y,x=torch.where(use);y=(height-1-lo-y[pick]).cpu().numpy();x=x[pick].cpu().numpy()
        weight=w[pick,None].cpu().numpy()
        texture[y,x]=np.rint(texture[y,x]*(1-weight)+col*weight).clip(0,255)
        count+=len(x)
    print(region,view,count,flush=True)
cv2.imwrite(texture_file,texture)
