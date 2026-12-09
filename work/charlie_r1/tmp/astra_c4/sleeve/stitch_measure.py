"""Sample fabric luminance inward from the tee-to-skin boundary of the near cuff."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import cv2,numpy as np
from ac_measure import cam,masks
drawing=cv2.imread('../../../../assets/concepts/charlie_turn_r1/body_turn.png')
def measure(i,img,C):
    spans=[(282,305),(257,283),(140,163),(276,301)]
    curves=[]
    for x in range(*spans[i]):
        ys=np.where((C[:-1,x]==2)&(C[1:,x]==1)&(np.arange(len(C)-1)>300)&(np.arange(len(C)-1)<375))[0]
        if not len(ys):continue
        y=ys[0];l=cv2.cvtColor(img[y-25:y+1,x:x+1],cv2.COLOR_BGR2Lab)[:,0,0]* (100/255)
        curves.append(l[::-1])
    if not curves:return None
    line=np.mean(curves,axis=0)
    return {'columns':len(curves),'L':np.round(line,2).tolist()}
if __name__=='__main__':
    out={}
    for t in sys.argv[1:]:
        out[t]=[]
        for i,c in enumerate(cam):
            if t=='drawing':
                a,b=c['crop'];im=drawing[:,a:b];C=masks(i)
            else:
                f=f'xcc_body_p{i}.png';im=cv2.imread(str(Path(t)/f))
                idp=Path(t)/('id_'+f)
                if idp.exists():
                    B,G,R=cv2.imread(str(idp)).astype(int).transpose(2,0,1)
                    C=np.zeros(G.shape,'u1');C[(B<15)&(np.minimum(G,R)-B>12)]=2;C[(C==0)&(R-G>12)&(G-B>7)]=1
                else:C=masks(i,t+'id')
            out[t].append(measure(i,im,C))
    print(json.dumps(out,indent=1))
