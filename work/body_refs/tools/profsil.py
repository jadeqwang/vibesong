# Profile silhouette rows: per row front (min x) / back (max x) of the figure inside an x-window. Character faces image-left.
# usage: profsil.py IMG x0 x1 y0 y1 OUT.png -> prints nothing; saves overlay; returns arrays via import
import sys, numpy as np, cv2
def rows(img, x0, x1, y0, y1, thr=22):
    im=cv2.imread(img).astype(int); sub=im[y0:y1, x0:x1]
    bg=np.median(np.concatenate([sub[:, :6].reshape(-1,3), sub[:, -6:].reshape(-1,3)]),0)
    m=(np.abs(sub-bg).sum(2)>thr).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m); k=1+np.argmax(st[1:,4]); m=(lab==k).astype(np.uint8)
    F=np.full(y1-y0,np.nan); B=np.full(y1-y0,np.nan)
    for r in range(y1-y0):
        c=np.where(m[r])[0]
        if len(c): F[r]=c[0]+x0; B[r]=c[-1]+x0
    return F,B,m
if __name__=='__main__':
    img,x0,x1,y0,y1,out=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
    F,B,m=rows(img,x0,x1,y0,y1); im=cv2.imread(img)
    for r in range(len(F)):
        if not np.isnan(F[r]): im[y0+r,int(F[r])]=(0,0,255); im[y0+r,int(B[r])]=(255,0,0)
    cv2.imwrite(out,im[y0:y1,x0:x1])
