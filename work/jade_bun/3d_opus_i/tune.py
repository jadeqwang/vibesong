"""Print shape measurements and two profile errors for the trial mesh."""
from pathlib import Path
import sys
import numpy as np
sys.path.append('../3d_opus_g')
import metrics, topline
from lib3d import VIEWS
def evaluate(path):
    h=np.load(path); v=h['V']; f=h['F']
    for view in VIEWS:
        m=metrics.prot(v,f,view)
        stats=[m['area'],m['c']]
        if 'profile' in view:
            a=topline.top3d(v,f,view); b=topline.topv5(view)
            lo,hi=(400,900) if view.endswith('_l') else (175,700)
            x=np.arange(lo,hi,5); x=x[(a[x]>0)&(b[x]>0)]
            stats.append(round(float(abs(a[x]-b[x]).mean()),1))
        print(view,*stats)
if __name__=='__main__': evaluate(sys.argv[1])
