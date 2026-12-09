"""Opus ROM green proxy count, after the original neck exclusion, and connected areas."""
from pathlib import Path
import sys,json
import cv2,numpy as np
def count(folder):
    out={}
    for f in sorted(Path(folder).glob('*_proxy.png')):
        im=cv2.imread(str(f)).astype(int)
        b,g,r=im.transpose(2,0,1)
        mask=np.minimum(g-b,g-r)>15
        mask[:145]=False
        stats=cv2.connectedComponentsWithStats(mask.astype('u1'))[2][1:]
        out[f.stem[:-6]]=dict(px=int(mask.sum()),patches=sorted(map(int,stats[:,4]),reverse=True))
    return out
if __name__=='__main__':print(json.dumps({s:count(s) for s in sys.argv[1:]},indent=2))
