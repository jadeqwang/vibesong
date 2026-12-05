# sil_tips.py : spike tips + notches on the HAIR silhouette outline of drawings (profile_l/r top+back, front top, back top) -> out/sil_tips.json + out/sil_tips.jpg
# tip = outline point sticking out of the outline smoothed along its length (offset > TH px), local max; notch = the deepest point between two tips.
import sys, cv2, json, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
MK=np.load(HD+'/out/refmask.npz'); TH=8.0; SIG=40
YMAX={'head_profile_l':560,'head_profile_r':560,'head_front':230,'head_back':330,'head_q34_l':230,'head_q34_r':230}
out={}; tiles=[]
for v,ymax in YMAX.items():
    m=(MK[v+'_sil']&MK[v+'_hair']).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=len)[:,0,:].astype(float); n=len(c)
    k=np.exp(-0.5*(np.arange(-3*SIG,3*SIG+1)/SIG)**2); k/=k.sum()
    sm=np.stack([np.convolve(np.r_[c[-3*SIG:,i],c[:,i],c[:3*SIG,i]],k,'valid') for i in range(2)],1)
    tg=np.gradient(sm,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9; nrm=np.stack([tg[:,1],-tg[:,0]],1)
    # outward normal: away from the mask centroid
    def inm(p): x=int(np.clip(p[0],0,1023)); y=int(np.clip(p[1],0,1023)); return m[y,x]>0
    vote=np.mean([ (not inm(sm[i]+6*nrm[i])) and inm(sm[i]-6*nrm[i]) for i in range(0,n,3)]) - np.mean([ inm(sm[i]+6*nrm[i]) and (not inm(sm[i]-6*nrm[i])) for i in range(0,n,3)])
    if vote<0: nrm=-nrm
    print(v,'vote %.2f'%vote, 'n', n)
    off=np.sum((c-sm)*nrm,1)
    # only the part of the outline that is the hair against the background (not the face) and above ymax
    bgn=~MK[v+'_sil']; okp=np.array([bgn[min(1023,max(0,int(y+4*ny))),min(1023,max(0,int(x+4*nx)))] or bgn[min(1023,max(0,int(y-2))),min(1023,max(0,int(x)))] for (x,y),(nx,ny) in zip(c,nrm)]) & (c[:,1]<ymax)
    if v=='head_profile_l':
        sel=np.nonzero(c[:,1]<120)[0]; print('top pts',len(sel),'okp',okp[sel].mean(),'off max %.1f p90 %.1f'%(off[sel].max(),np.percentile(off[sel],90)))
    tips=[]
    for i in range(n):
        w=off[[(i+j)%n for j in range(-15,16)]]
        if okp[i] and off[i]>TH and off[i]==w.max(): tips.append(i)
    # merge close tips
    tt=[]
    for i in tips:
        if tt and min(abs(i-tt[-1]),n-abs(i-tt[-1]))<25:
            if off[i]>off[tt[-1]]: tt[-1]=i
        else: tt.append(i)
    rec=[]
    for a in range(len(tt)):
        i=tt[a]; L=max(tt[a-1] if a>0 else i-40,i-60); R=min(tt[a+1] if a+1<len(tt) else i+40,i+60)
        il=min(range(L+1,i) if L<i else range(i-40,i),key=lambda j:off[j%n]) if i-L>1 else i-10
        ir=min(range(i+1,R),key=lambda j:off[j%n]) if R-i>1 else i+10
        pl=c[il%n]; pr=c[ir%n]; rec.append(dict(tip=c[i].tolist(),nl=pl.tolist(),nr=pr.tolist(),off=float(off[i])))
    out[v]=rec
    im=cv2.imread(f'{R2}/{v}.png')//2+80
    for r in rec:
        cv2.circle(im,tuple(int(x) for x in r['tip']),5,(0,0,255),-1); cv2.line(im,tuple(int(x) for x in r['nl']),tuple(int(x) for x in r['nr']),(255,0,0),2)
    tiles.append(cv2.resize(im[:640],(400,250)))
    print(v,len(rec),'tips')
json.dump(out,open(HD+'/out/sil_tips.json','w'))
cv2.imwrite(HD+'/out/sil_tips.jpg',np.vstack([np.hstack(tiles[:3]),np.hstack(tiles[3:])]))
