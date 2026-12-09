"""Measure the final registered normal/ID render, with the original drawing and oc02 comparators."""
import sys
from pathlib import Path
import cv2
import numpy as np
import json
from ac_measure import masks,cam
from shoe_measure import steps,width_band,sole_edge
tag=sys.argv[1]
def bottom(c,x):
    a=np.flatnonzero(c[460:521,x]==2)+460
    for run in np.split(a,np.where(np.diff(a)>1)[0]+1):
        if len(run)>12 and run[0]<=475:return run[-1]
    return -1
data={}
for i,view in enumerate(['front','q34','profile','back']):
    ref=masks(i);dboot=ref==4
    dboot[:840]=0
    for t in ['drawing','oc02',tag]:
        c=ref if t=='drawing' else masks(i,'r_'+t+'id')
        boot=c==4;boot[:840]=0
        curve,tar=sole_edge(boot),sole_edge(dboot)
        hit=(curve>=0)&(tar>=0)
        row=np.where(c[460]==2)[0];center=(row[0]+row[-1])/2;w=np.ptp(row)
        cols=range(int(center-.2*w),int(center+.2*w)+1)
        hem=[np.flatnonzero(c[:,x]==2).max() for x in cols if np.any(c[:,x]==2)]
        aa,bb=[np.array([bottom(cc,x) for x in range(c.shape[1])]) for cc in [ref,c]]
        valid=(aa>485)&(aa<513)&(bb>480)
        m=dict(boot_area=int(boot.sum()),boot_iou=round((boot&dboot).sum()/(boot|dboot).sum(),3),boot_edge_mae=round(abs(curve[hit]-tar[hit]).mean(),2),boot_low=int(curve.max()),hem_median=float(np.median(hem)),hem_edge_mae=round(abs(aa[valid]-bb[valid]).mean(),2))
        if i==0:m['front_medial_heel_rows']=width_band(boot,0)
        if i==3:m['back_heel_step']=steps(boot)
        if i==2:
            def edge(cc,y,cl):return int(np.where(cc[y]==cl)[0][-1])
            for cl,region,rows,probe in [(2,'tee',range(405,484),440),(3,'seat',range(503,623),520)]:
                m[region+'_rear_edge_mae']=round(np.mean([abs(edge(c,y,cl)-edge(ref,y,cl)) for y in rows]),2)
                m[region+'_x_at_'+str(probe)]=edge(c,probe,cl)
        data.setdefault(view,{})[t]=m
Path(tag+'_measures.json').write_text(json.dumps(data,indent=2)+'\n')
