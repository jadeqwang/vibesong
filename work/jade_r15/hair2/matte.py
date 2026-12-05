# matte.py : hair alpha matte of each turnaround drawing (hair = 1, skin/background/outfit = 0), brows / eyes / lashes removed -> out/matte_<view>.png (+ _chk.jpg)
import sys, cv2; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/hair2'); from h2lib import *
sys.path.insert(0,W+'/metric'); from refprep import masks
def matte(v):
    im=cv2.imread(f'{R2}/{v}.png'); V=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)[...,2].astype(np.float32)/255
    a=np.clip((0.50-V)/(0.50-0.22),0,1); m=masks(im)
    hard=(a>0.6).astype(np.uint8); op=cv2.morphologyEx(hard,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
    n,lab,st,_=cv2.connectedComponentsWithStats(op,connectivity=8); k=1+np.argmax(st[1:,4]); hair=lab==k
    feat=np.zeros_like(hair)
    for j in range(1,n):
        x,y,w,h,ar=st[j]
        if j!=k and ar<6000 and y+h<700: feat|=lab==j      # brows, irises, lash lines: compact dark blobs inside the face
    E=cv2.dilate(feat.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))).astype(bool)
    a2=a*(~E)
    # outfit: nothing below the collar counts unless it is the big hair mass; keep only matte connected to the hair mass
    n,lab,st,_=cv2.connectedComponentsWithStats((a2>0.25).astype(np.uint8),connectivity=8); keep=np.zeros_like(hair)
    ids=np.unique(lab[hair&(a2>0.25)]); keep=np.isin(lab,ids[ids>0]); a2=a2*cv2.dilate(keep.astype(np.uint8),np.ones((5,5),np.uint8))
    return a2,E,im
if __name__=='__main__':
    for v in V5:
        a,E,im=matte(v); cv2.imwrite(f'{H2}/out/matte_{v}.png',(a*255).astype(np.uint8))
        o=im.astype(np.float32); o=o*(1-a[...,None]*0.8)+np.array([0,255,0])*a[...,None]*0.8; o[E]=o[E]*0.5+np.array([0,0,255])*0.5
        cv2.imwrite(f'{H2}/out/matte_{v}_chk.jpg',o[150:720,200:850].astype(np.uint8))
def matte_final(v):
    """matte with the hair interior solid (sheen is not a hole). brows/eyes are removed later in 3D on the model (cap bake)"""
    im=cv2.imread(f'{R2}/{v}.png'); V=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)[...,2].astype(np.float32)/255
    a=np.clip((0.50-V)/(0.50-0.22),0,1); hard=(a>0.5).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(hard,connectivity=8); k=1+np.argmax(st[1:,4]); hair=(lab==k).astype(np.uint8)
    # sheen is not a hole: fill only small enclosed bright specks and the deep interior; skin slivers between strands (open to the face) stay
    nh,labh,sth,_=cv2.connectedComponentsWithStats(1-hair,connectivity=4); fill=hair.copy()
    for j in range(1,nh):
        if sth[j,4]<250: fill[labh==j]=1
    deep=cv2.erode(cv2.morphologyEx(hair,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
    inner=np.maximum(cv2.erode(fill,np.ones((3,3),np.uint8)),deep)*np.maximum(fill,deep)
    n2,lab2,_,_=cv2.connectedComponentsWithStats((a>0.15).astype(np.uint8),connectivity=8); ids=np.unique(lab2[hair>0]); conn=np.isin(lab2,ids[ids>0])   # thin strands stay if they touch the hair mass
    a=a*cv2.dilate(conn.astype(np.uint8),np.ones((3,3),np.uint8)); a=np.maximum(a,inner.astype(np.float32))
    a=np.maximum(a,cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))*0.999)   # +2 px: covers the hairline ghost line left in the skin texture
    a[690:]=a[689][None]     # below the collar the drawing shows the outfit: continue the hair columns straight down
    return a
