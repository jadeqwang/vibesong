"""Recover the ringlet atlas coordinates contributing to a partially covered face-boundary pixel."""
from pathlib import Path
import sys
import cv2
import numpy as np
from ac_fabric import image_for,put_image
from male.xcc_glb import GLB
from scipy.ndimage import binary_fill_holes
from uv_guard import face

def linear(rgb):
    x=rgb.astype(float)/255
    return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x):
    x=np.clip(x,0,1)
    return np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)
def build(source,tag,out):
    b=GLB(source)
    img=image_for(b,'Charlie_Ringlets')
    h,w=img.shape[:2]
    guard=np.zeros((h,w),np.uint8)
    for base in sorted(Path('metric/out/oc02').glob('head_*.png'))+[Path('metric/out/oc02/zz_neutral_blink.png')]:
        a=cv2.imread(str(base));p=cv2.imread(str(Path('metric/out')/tag/base.name))
        hit=((a!=p).any(2)&(face(a)|face(p)).astype(bool))
        if not hit.any():continue
        z0,z1=[cv2.imread(str(Path('tmp/uvflat')/(base.stem+str(v)+'.png'))) for v in [0,1]]
        uv=cv2.imread(str(Path('tmp/uv')/base.name))
        zone=cv2.dilate(hit.astype('uint8'),np.ones((9,9),np.uint8)).astype(bool)
        lo,hi,test=[linear(x[zone]) for x in [z0,z1,uv]]
        span=hi-lo
        valid=span.min(1)>.04
        coord=srgb((test[valid]-lo[valid])/span[valid])
        guard[np.rint(coord[:,1]*(h-1)).astype(int),np.rint(coord[:,2]*(w-1)).astype(int)]=1
    dst=cv2.distanceTransform(1-guard,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    blend=np.clip((dst-29)/18,0,1);blend=blend*blend*(3-2*blend)
    before=image_for(GLB('build/oc02.glb'),'Charlie_Ringlets')
    tex=np.rint(before.astype(float)+(img.astype(float)-before)*blend[:,:,None]).astype('uint8')
    put_image(b,'Charlie_Ringlets',tex);b.save(out)
    print('protected texels',np.sum(blend==0))
if __name__=='__main__':build(*sys.argv[1:4])
