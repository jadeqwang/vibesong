"""Diagnostic: sleeve texels coloured by armhole angle theta of nearest armhole point (hue), body black."""
import sys,cv2,numpy as np
from scipy.spatial import cKDTree
from shirtparts import *
g,P0,F,L=load(sys.argv[1]);n=2048;P=posed(sys.argv[1],P0)
E=np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),1);u,c=np.unique(E,axis=0,return_counts=True);bnd=u[c==1]
isS=np.isin(L,SLEEVE);isB=np.isin(L,BODY);dd,_=cKDTree(P[isB]).query(P)
sb=bnd[isS[bnd[:,0]]&isS[bnd[:,1]]];arm=sb[(dd[sb[:,0]]<.006)&(dd[sb[:,1]]<.006)]
t=np.linspace(0,1,12)[:,None,None];S=(P[arm[:,0]][None]*(1-t)+P[arm[:,1]][None]*t).reshape(-1,3)
centre={s:S[np.sign(S[:,0])==s].mean(0) for s in (1,-1)}
Xs,Ms=texels(g,F,L,SLEEVE,points=P);ys,xs=np.where(Ms);Xv=Xs[Ms];d,ni=cKDTree(S).query(Xv);q=S[ni]
c=np.array([centre[int(s)] for s in np.sign(q[:,0])])
th=np.degrees(np.arctan2(q[:,1]-c[:,1],q[:,2]-c[:,2]))
hsv=np.zeros((n,n,3),np.uint8);hsv[ys,xs,0]=((th+180)/360*179).astype(np.uint8);hsv[ys,xs,1]=255;hsv[ys,xs,2]=255
# stripes of d every 10mm: darken slightly so distance readable
hsv[ys,xs,2]=np.where((d*1000)%10<1.5,140,255)
tex=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)
_,Mb=texels(g,F,L,BODY);tex[Mb]=0
write(g,image_ref(g,'MaxShirt'),tex);g.save(sys.argv[2])
