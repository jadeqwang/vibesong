"""Render UV addresses on the ringlets to protect texels incident on the locked face silhouette."""
import sys
from pathlib import Path
import cv2
import numpy as np
from scipy.ndimage import binary_fill_holes
from ac_fabric import image_for,put_image
from male.xcc_glb import GLB

def face(im):
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int)
    skin=(lab[:,:,1]>137)&(lab[:,:,0]>90)&(lab[:,:,2]>140)
    skin=cv2.morphologyEx(skin.astype('uint8'),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    _,lab,st,_=cv2.connectedComponentsWithStats(skin)
    main=(lab==1+np.argmax(st[1:,4])).astype('uint8')
    return binary_fill_holes(cv2.morphologyEx(main,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))).astype('uint8')

def marker(b):
    src=image_for(b,'Charlie_Ringlets')
    y,x=np.indices(src.shape[:2])
    src[:,:,0]=255
    src[:,:,1]=np.round(255*y/(len(y)-1))
    src[:,:,2]=np.round(255*x/(x.shape[1]-1))
    put_image(b,'Charlie_Ringlets',src)
    b.save('tmp/uv.glb')

def protect(b,tag,out,mode="broad"):
    tight=mode!="broad"
    residual=mode=="residual"
    # Include a neighbourhood on the hair side, where MSAA gives unmixed UV coordinates.
    atlas=image_for(b,'Charlie_Ringlets')
    h,w=atlas.shape[:2]
    marked=np.zeros((h,w),np.uint8)
    for file in sorted(Path('metric/out/oc02').glob('head_*.png'))+[Path('metric/out/oc02/zz_neutral_blink.png')]:
        baseline=cv2.imread(str(file))
        result=cv2.imread(str(Path('metric/out')/tag/file.name))
        ids=cv2.imread(str(Path('tmp/uv')/file.name))
        assert result is not None and ids is not None,file.name
        mask=face(baseline)|face(result)
        changed=(baseline!=result).any(2)
        bad=(mask if tight else cv2.dilate(mask,np.ones((5,5),np.uint8))).astype(bool)&changed
        side=47 if residual else 9 if tight else 17
        band=cv2.dilate(bad.astype('uint8'),np.ones((side,side),np.uint8)).astype(bool)
        picks=ids[band&(ids[:,:,0]>=(180 if residual else 250))]
        if len(picks):
            marked[np.rint(picks[:,1]*(h/255.)).astype(int).clip(0,h-1),np.rint(picks[:,2]*(w/255.)).astype(int).clip(0,w-1)]=1
    dist=cv2.distanceTransform(1-marked,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    gain=np.clip((dist-(58 if residual else 24 if tight else 40))/(15 if tight else 30),0,1);gain*=gain*(3-2*gain)
    src=image_for(GLB('build/oc02.glb'),'Charlie_Ringlets')
    tex=src.astype(float)+(atlas.astype(float)-src)*gain[:,:,None]
    put_image(b,'Charlie_Ringlets',np.rint(tex).astype('uint8'))
    b.save(out)
    print('protected',int(np.sum(gain==0)),'texels')

if __name__=='__main__':
    if sys.argv[1]=='mark': marker(GLB('build/oc02.glb'))
    else: protect(GLB(sys.argv[2]),sys.argv[3],sys.argv[4],sys.argv[5] if len(sys.argv)>5 else 'broad')
