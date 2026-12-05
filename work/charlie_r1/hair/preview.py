from pathlib import Path
import ctypes
import numpy as np
from PIL import Image
from scipy import ndimage
import cv2,json
from prepare import W,D,K,U0,V0,Z0,ref
raster=ctypes.CDLL(str(W/'raster.so')).raster
def render(xyz,t,H=1024,WW=1024):
    p=np.ascontiguousarray(xyz,np.float32);t=np.ascontiguousarray(t,np.int32)
    dep=np.zeros((H,WW),np.float32); idx=np.zeros_like(dep,np.int32); weights=np.zeros((*dep.shape,2),np.float32)
    raster(WW,H,len(t),*[ctypes.c_void_p(q.ctypes.data) for q in (p,t,dep,idx,weights)])
    return dep,idx,weights
def load(part):
    d=np.load(W/f'{part}.npz');return d['v'],d['tri'],d['uv'],np.array(Image.open(W/f'{part}.jpg'))
def proj(v,yaw,shift):
    s,c=np.sin(np.deg2rad(yaw)),np.cos(np.deg2rad(yaw))
    return np.column_stack((U0+(c*v[:,0]+s*v[:,1])/K+shift[0],V0-(v[:,2]-Z0)/K+shift[1],s*v[:,0]-c*v[:,1]))
def combine(objs,yaw,sh):
    out=np.full((1024,1024,3),[205,205,205],np.uint8);buf=np.full((1024,1024),-np.inf); parts=np.zeros(buf.shape,int)
    for i,(v,t,uv,im) in enumerate(objs,1):
        d,ids,w=render(proj(v,yaw,sh),t);sel=d>buf;buf[sel]=d[sel];parts[sel]=i
        ws=w[sel];ws=np.c_[1-ws.sum(1),ws];uvp=(uv[ids[sel]]*ws[:,:,None]).sum(1)
        out[sel]=im[np.clip(((1-uvp[:,1])*len(im)).astype(int),0,len(im)-1),np.clip((uvp[:,0]*im.shape[1]).astype(int),0,im.shape[1]-1)]
    return out,parts
def main():
    sets=[load('fringe'),load('cap'),load('crown')]
    # Registered G's face below the hairline only for offline sculpt inspection. No rendered reference pixels.
    from prepare import get_g
    v,t,uv,col,im=get_g('g_h')
    ctr=v[t].mean(1);color=col[t].mean(1);skin=(color[:,0]>.35)&(ctr[:,2]<1.54)&(ctr[:,2]>1.36)&(color[:,0]-color[:,2]>.08)&(ctr[:,1]<.08)
    sets.insert(0,(v,t[skin],uv[skin],im));blocks=[]
    cfg=json.load(open(D/'eval/hy31_mv6/scores_tex.json'))
    for name,yaw in [('front',0),('q34_l',25),('q34_r',-30),('profile_l',90),('back',180),('front_nocap',0)]:
        m=cfg.get(name,cfg['front']);sh=np.array(m['shift'])-[4,0]
        out,parts=combine([sets[0],sets[3]] if name.endswith('nocap') else sets[:3],yaw,sh)
        refim=Image.open(ref/f'head_{name}.png').convert('RGB')
        image=Image.fromarray(out);image.save(W/f'preview_{name}.jpg');blocks.append((image,refim))
    canvas=Image.new('RGB',(300*len(blocks),420))
    for i,p in enumerate(blocks):
        for j,im in enumerate(p):canvas.paste(im.crop((80,0,944,605)).resize((300,210)),(300*i,j*210))
    canvas.save(W/'preview.jpg',quality=90)
if __name__=='__main__':main()
