"""Cap & hair measures in the four body views, same colour classifier on drawing and renders (rows < collar).
cap = largest tan component (L>130,8<b<45,a<11.5); hair = L<75 non-background above the collar row (first tee row).
usage: oc_headmeas.py TAG...  (r_TAG/xcc_body_p{i}.png, r_TAGid for the tee row)"""
import cv2,json,sys,os,numpy as np
sys.path.insert(0,'.')
from ac_measure import cam,masks
D=cv2.imread('../../../../assets/concepts/charlie_turn_r1/body_turn.png')
def classify(img,C):
    tee_rows=np.where((C==2).any(1))[0];collar=int(tee_rows[0]) if len(tee_rows) else 230
    lab=cv2.cvtColor(img,cv2.COLOR_BGR2LAB).astype(int);L=lab[...,0];A=lab[...,1]-128;B=lab[...,2]-128
    bg=(abs(img.astype(int)-img[5,5].astype(int)).max(2)<12)
    cap=(L>130)&(B>8)&(B<45)&(A<11.5);cap[collar:]=0
    n,lb,st,_=cv2.connectedComponentsWithStats(cap.astype('uint8'));cap=lb==(1+np.argmax(st[1:,4]))
    hair=(L<75)&~bg;hair[collar-2:]=0
    return cap,hair,L,collar
def meas(img,C,view):
    cap,hair,L,collar=classify(img,C);r={}
    ys,xs=np.nonzero(cap);x0,x1=xs.min(),xs.max();r['cap_area']=int(cap.sum());r['cap_top']=int(ys.min())
    if view==2: rear=xs>x0+.6*(x1-x0)          # profile faces left; rear = right 40%
    elif view==1: rear=xs>x0+.65*(x1-x0)
    else: rear=abs(xs-(x0+x1)/2)<.2*(x1-x0)
    r['cap_rear_low']=int(ys[rear].max()) if view!=0 else None
    # cap lower edge (per column max cap row) slope across the cap: rear minus front lowest edge
    r['cap_width']=int(x1-x0+1)
    hy,hx=np.nonzero(hair);r['hair_area']=int(hair.sum());r['hair_L']=round(float(L[hair].mean()*100/255),1)
    r['hair_width']=int(hx.max()-hx.min()+1);r['hair_low']=int(hy.max())
    below=hair&(np.arange(hair.shape[0])[:,None]>r['cap_rear_low'] if view else hair);r['hair_below_cap']=int(below.sum())
    r['collar']=collar
    return r
out={}
for i,nm in enumerate(['front','q34','profile','back']):
    a,b=cam[i]['crop'];row={'drawing':meas(D[:,a:b],masks(i),i)}
    for t in sys.argv[1:]:
        p=f'r_{t}/xcc_body_p{i}.png'
        if os.path.exists(p):row[t]=meas(cv2.imread(p),masks(i,f'r_{t}id' if os.path.exists(f'r_{t}id') else 'r_ac18id'),i)
    out[nm]=row
print(json.dumps(out))
