# refmask.py : per view masks of the drawing -> out/refmask.npz (sil = not background, hair = dark hair matte), plus check sheet
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
sys.path.insert(0,W+'/metric'); from refprep import masks
def hairm(im):
    V=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)[...,2]; h=(V<92).astype(np.uint8); h=cv2.morphologyEx(h,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(h,connectivity=8)
    m=(lab==(1+np.argmax(st[1:,4]))) if n>1 else h.astype(bool)
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    ff=m.copy(); z=np.zeros((1026,1026),np.uint8); cv2.floodFill(ff,z,(0,0),2); return (ff!=2)   # highlights inside the hair are holes: fill
out={}; tiles=[]
for v in VALL:
    a=cv2.imread(f'{R2}/{v}.png'); s=~masks(a)['bg']; h=hairm(a)
    out[v+'_sil']=s; out[v+'_hair']=h
    t=a.copy(); t[h]=(0,0,255); t[~s]=(255,255,255); tiles.append(cv2.resize(t,(300,300)))
np.savez_compressed(HD+'/out/refmask.npz',**out)
cv2.imwrite(HD+'/out/refmask.jpg',np.vstack([np.hstack(tiles[:5]),np.hstack(tiles[5:]+[tiles[0]*0])]))
