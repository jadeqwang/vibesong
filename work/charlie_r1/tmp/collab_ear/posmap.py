"""tmp/collab_ear/posmap.py : helpers. posmap(j,b,side) -> dict(box, P (h,w,3) model xyz per h02 texel, ok mask, loop, lobe anchor) for skin tris within RAD of the pinna boundary loop."""
import sys,numpy as np,cv2
sys.path.insert(0,'/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_ear'); sys.path.insert(0,'/home/jade/Documents/vibesong/work/charlie_r1/tmp/p13m')
from topo import *
from atlas import earroot,img
from lib import zbuf
def posmap(j,b,side,RAD=.07,W=4096,H=4096):
    S,loop=earroot(j,b); sg=-1 if side=='R' else 1; L=loop[loop[:,0]*sg>0]
    d,_=cKDTree(L).query(S['P']); near=(d[S['I']]<RAD).all(1); T=S['I'][near]
    px=np.stack([S['UV'][:,0]*W,S['UV'][:,1]*H],1); q=px[T].reshape(-1,2)
    x0,y0=np.floor(q.min(0)).astype(int)-4; x1,y1=np.ceil(q.max(0)).astype(int)+4; x0=max(x0,0);y0=max(y0,0);x1=min(x1,W);y1=min(y1,H)
    ib,bc,_=zbuf(px,np.zeros(len(px)),T,(x0,y0,x1,y1)); ok=ib>=0
    P=(S['P'][T[ib.clip(0)]]*bc[...,None]).sum(2)
    dl,_=cKDTree(L).query(P.reshape(-1,3)); dl=dl.reshape(ok.shape)
    lobe=L[L[:,1].argmin()]
    return dict(box=(x0,y0,x1,y1),P=P,ok=ok,loop=L,lobe=lobe,dloop=dl,S=S)
if __name__=='__main__':
    j,b,_=load(sys.argv[1]); T=img(j,b,mat='JadeSkinPaint'); fm=cv2.imread('../p14f/p14f08_mask.png',0)
    for side in 'RL':
        m=posmap(j,b,side); x0,y0,x1,y1=m['box']; c=T[y0:y1,x0:x1].copy(); P=m['P']; ok=m['ok']; lobe=m['lobe']; print(side,'box',m['box'],'lobe',lobe.round(4),'loop y',m['loop'][:,1].min().round(4),m['loop'][:,1].max().round(4),'z',m['loop'][:,2].min().round(4),m['loop'][:,2].max().round(4),'x',m['loop'][:,0].min().round(4),m['loop'][:,0].max().round(4))
        np.savez_compressed(f'dg/pos_{side}.npz',P=P.astype(np.float32),ok=ok,box=m['box'])
        dy=(P[...,1]-lobe[1])*1000; dz=(P[...,2]-lobe[2])*1000
        for v,col in ((dy,(255,255,0)),(dz,(0,255,255))):
            for lv in range(-60,61,10):
                e=cv2.Canny(((v>lv)&ok).astype(np.uint8)*255,50,150)>0; c[e&ok]=col if lv else (255,255,255)
        c[(fm[y0:y1,x0:x1]>0)]=(0,0,255)
        c[~ok]=c[~ok]//3
        f=1500/max(c.shape); cv2.imwrite(f'dg/pos_{side}.jpg',cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,92]); print(c.shape,f)
