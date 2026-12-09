"""Exact RGB proof for each canonical head camera. Row 700 is the project collar gate."""
import json
from panels import *

def check(baseline,tag):
    result={}
    for shot in json.loads((OPUS/'audit/head_shots.json').read_text())[1:]:
        v=shot['name'];images=[]
        for t in (baseline,tag):
            path=HERE/'audit/proof'/t/(v+'.png')
            im=cv2.imread(str(path))
            if im is None: raise FileNotFoundError(path)
            images.append(im)
        delta=np.any(images[0]!=images[1],axis=2);yy=np.where(delta)[0]
        result[v]=dict(above_collar=int(delta[:700].sum()),whole_frame=int(delta.sum()),
                       first_changed_row=int(yy.min()) if len(yy) else None)
    return result
if __name__=='__main__':
    print(json.dumps({t:check(sys.argv[1],t) for t in sys.argv[2:]},indent=1))
