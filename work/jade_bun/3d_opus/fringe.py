"""Radial contour edit of the original frontal temple edge, as a 3D warp."""
import numpy as np
import cv2
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from lib3d import cams

def ease(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def smooth_arch(v, new):
    cam=cams.cam('head_front'); k=cam.res*cam.s/cam.S
    center=np.array([513.,683.])
    tag=cv2.imread('renders/id_a/head_front.png').astype(int)
    hair=tag[:,:,1]-tag[:,:,2]>60
    angles=np.linspace(-92,92,769); r=np.arange(55.,320.,.33)
    rays=np.c_[np.sin(np.radians(angles)),-np.cos(np.radians(angles))]
    pixels=np.round(center+rays[:,None]*r[None,:,None]).astype(int)
    s=hair[pixels[:,:,1],pixels[:,:,0]]
    source=gaussian_filter1d(r[np.argmax(s,axis=1)],2)
    # Trace from the outer eye up to the part and down the other temple.
    # The endpoints sit clear of the lashes under the solved front camera.
    anchors=np.array([[350,698],[357,660],[372,630],[389,603],[402,575],
        [409,545],[415,515],[423,485],[434,459],[450,445],[469,438],
        [490,433],[510,429],[523,430],[542,434],[561,440],[577,451],
        [590,474],[599,503],[607,534],[616,566],[628,597],[644,628],
        [660,652],[677,680],[684,700]])-center
    degrees=np.degrees(np.arctan2(anchors[:,0],-anchors[:,1]))
    target=PchipInterpolator(degrees,np.linalg.norm(anchors,axis=1))(angles)
    uv,_=cam.project(v); q=uv-center; a=np.degrees(np.arctan2(q[:,0],-q[:,1]))
    radius=np.linalg.norm(q,axis=1)
    rr=np.interp(a,angles,source)
    dr=np.interp(a,angles,target-source)
    w=(1-ease(62,91,np.abs(a)))*ease(4,18,np.abs(a))
    w*=ease(.037,.085,v[:,2])*(1-ease(4,118,np.abs(radius-rr)))
    delta=dr*w
    u=q/np.maximum(radius[:,None],1.)
    new+=(delta*u[:,0]/k)[:,None]*cam.x-(delta*u[:,1]/k)[:,None]*cam.y
    # Preserve stand-off on the convex forehead as the hair moves medially.
    new[:,2]+=np.maximum(0,-delta)/k*.32
    return new
