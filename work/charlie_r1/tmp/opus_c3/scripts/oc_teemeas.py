"""Tee measures per view: drawing vs render tags. usage: oc_teemeas.py TAG [TAG...] (uses r_TAG, r_TAGid; ac18 from astra)"""
import cv2,json,sys,numpy as np
sys.path.insert(0,'.')
from ac_measure import masks
from scipy.ndimage import binary_erosion,gaussian_filter
D=cv2.imread('../../../../assets/concepts/charlie_turn_r1/body_turn.png')
from ac_measure import cam
def L_of(im):return cv2.cvtColor(im,cv2.COLOR_BGR2LAB)[...,0].astype(float)*100/255
def meas(C,im):
    tee=C==2;L=L_of(im);r={}
    m=binary_erosion(tee,iterations=7);m[:275]=0;m[486:]=0
    lo=gaussian_filter(L,6);r['lowfreq_std']=round(float(lo[m].std()),2)
    fine=gaussian_filter(L,1)-gaussian_filter(L,7);r['fine_rms']=round(float(np.sqrt((fine[m]**2).mean())),2)
    r['tee_L']=round(float(L[m].mean()),1)
    # hem: lowest tee row per column (columns where tee present below row 420)
    cols=np.where(tee[420:560].any(0))[0]
    if len(cols):
        low=np.array([420+np.flatnonzero(tee[420:560,c]).max() for c in cols]);x0,x1=cols.min(),cols.max();w=x1-x0
        cen=abs(cols-(x0+x1)/2)<.2*w;side=(abs(cols-(x0+x1)/2)>.38*w)
        r['hem_center']=float(np.median(low[cen]));r['hem_side_drop']=round(float(np.median(low[side])-np.median(low[cen])),1)
        sm=np.convolve(np.pad(low,7,mode='edge'),np.ones(15)/15,'valid');r['hem_rough']=round(float(np.sqrt(((low-sm)**2)[5:-5].mean())),2)
    return r
out={}
for i,nm in enumerate(['front','q34','profile','back']):
    a,b=cam[i]['crop'];row={'drawing':meas(masks(i),D[:,a:b])}
    for t in sys.argv[1:]:
        rd=f"r_{t}"
        import os
        if not os.path.exists(f"{rd}/xcc_body_p{i}.png"):continue
        row[t]=meas(masks(i,rd+'id'),cv2.imread(f'{rd}/xcc_body_p{i}.png'))
    out[nm]=row
print(json.dumps(out))
