"""Top outline (first hair row per column) of 3D hair raster vs v5 painting, per profile view."""
import sys, json, numpy as np, cv2
from lib3d import raster, LM, V5, hair_mask_v5
def top3d(V,F,view):
    m=raster([(V,F,1)],view)>0; ys=np.where(m.any(0),m.argmax(0),-1); return ys
def topv5(view):
    m,_=hair_mask_v5(view); m[LM[view]['chin']:]=False; return np.where(m.any(0),m.argmax(0),-1)
if __name__=='__main__':
    h=np.load(sys.argv[1])
    for v in ['head_profile_l','head_profile_r']:
        a=top3d(h['V'],h['F'],v); b=topv5(v)
        print(v,'H',LM[v]['chin']-LM[v]['top'])
        print(' x   :',' '.join(f'{x:4d}' for x in range(150,950,25)))
        print(' 3d  :',' '.join(f'{a[x]:4d}' for x in range(150,950,25)))
        print(' v5  :',' '.join(f'{b[x]:4d}' for x in range(150,950,25)))
def shell_top(view):
    import metrics
    metrics.prot(np.zeros((3,3)),np.array([[0,1,2]]),view) if view not in metrics._cache else None
    s=metrics._cache[view]; return np.where(s.any(0),s.argmax(0),-1)
