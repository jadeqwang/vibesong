# mktex.py : procedural strand-comb alpha texture out/hair3_alpha.png (RGBA, tiles in u). v=1 (top row) opaque; strands thin out towards v=0.
import numpy as np, cv2
H3='/home/jade/Documents/vibesong/work/jade_r15/hair3'; N=1024; rng=np.random.default_rng(7)
a=np.zeros((N,N),np.float32); yy=np.arange(N)[:,None]/N   # 0 = top (v=1)
# clumps: each has an end depth; strands inside end near it
for c in range(46):
    cu=rng.uniform(0,N); cw=rng.uniform(10,46); ce=rng.uniform(0.38,0.97)**0.8
    for s in range(int(cw*0.9)):
        u=cu+rng.normal(0,cw*0.33); e=np.clip(ce+rng.normal(0,0.07),0.2,1.0); w=rng.uniform(1.1,2.6)
        drift=rng.normal(0,5.0); t=np.clip(yy/e,0,1)
        x=(u+(cu-u)*0.55*t**1.5+drift*t*t)                      # strands converge to the clump tip
        wid=w*(1-t**3)+0.25; al=(yy<=e)*np.clip(1.2-t**4,0,1)
        for k in (-N,0,N):
            d=np.abs(np.arange(N)[None,:]-(x+k)); a=np.maximum(a,al*np.clip((wid-d)/1.0+0.5,0,1))
a[:int(N*0.30)]=np.maximum(a[:int(N*0.30)],np.clip((0.30-yy[:int(N*0.30)])/0.10,0,1))   # top 20 % solid, ramp to the comb
img=np.zeros((N,N,4),np.uint8); img[...,:3]=255; img[...,3]=(np.clip(a,0,1)*255).astype(np.uint8)
cv2.imwrite(H3+'/out/hair3_alpha.png',img); cv2.imwrite(H3+'/out/hair3_alpha_chk.jpg',img[...,3])
print('coverage by row',[round(float(a[int(N*f)].mean()),2) for f in (0.1,0.3,0.5,0.7,0.9)])
