"""Denim blotch measures: within eroded denim mask rows 520-840, L* low-frequency (sigma 5) stats; dark-blotch fraction =
share of pixels whose lowfreq L is > 8 below the view's own median. usage: oc_denimmeas.py TAG..."""
import cv2,json,sys,os,numpy as np
sys.path.insert(0,'.')
from ac_measure import masks,cam
from scipy.ndimage import binary_erosion,gaussian_filter
D=cv2.imread('../../../../assets/concepts/charlie_turn_r1/body_turn.png')
def meas(C,im):
    m=binary_erosion(C==3,iterations=5);m[:520]=0;m[840:]=0
    L=cv2.cvtColor(im,cv2.COLOR_BGR2LAB)[...,0].astype(float)*100/255;lo=gaussian_filter(L,5)
    med=np.median(lo[m]);return dict(L=round(float(med),1),std=round(float(lo[m].std()),2),dark8=round(float((lo[m]<med-8).mean()*100),2),p5=round(float(med-np.percentile(lo[m],5)),1))
out={}
for i,nm in enumerate(['front','q34','profile','back']):
    a,b=cam[i]['crop'];row={'drawing':meas(masks(i),D[:,a:b])}
    for t in sys.argv[1:]:
        if os.path.exists(f'r_{t}/xcc_body_p{i}.png'):row[t]=meas(masks(i,f'r_{t}id'),cv2.imread(f'r_{t}/xcc_body_p{i}.png'))
    out[nm]=row
print(json.dumps(out))
