"""Blind packets: per tag, region crops A | DRAWING | B (A/B = ac18 vs candidate, sides random & reversed between readers),
plus an identical-pair control. usage: oc_blind.py OUTDIR SEED"""
import sys,json,random,cv2,numpy as np
sys.path.insert(0,'.')
from ac_measure import cam
out,seed=sys.argv[1],int(sys.argv[2]);rng=random.Random(seed)
D=cv2.imread('../../../../assets/concepts/charlie_turn_r1/body_turn.png')
V=['front','three-quarter','profile','back']
REG=dict(torso=(215,560),boots=(840,972),head=(40,245))
PAIRS0=[('lumbar','l2',1,'torso'),('lumbar','l2',2,'torso'),('shoulder','s4',0,'torso'),('shoulder','s4',1,'torso'),('shoulder','s4',3,'torso'),
       ('sole','k3',0,'boots'),('sole','k3',1,'boots'),('sole','k3',2,'boots'),('sole','k3',3,'boots'),
       ('cap','d2',1,'head'),('cap','d2',2,'head'),('cap','d2',3,'head')]
import os as _o
PAIRS=PAIRS0 if _o.environ.get('OCR','1')=='1' else [('lumbar','l1',1,'torso'),('lumbar','l1',2,'torso'),('cap','d1',1,'head'),('cap','d1',2,'head'),('cap','d1',3,'head')]
def panel(i,reg,left,right):
    a,b=cam[i]['crop'];y0,y1=REG[reg];d=D[y0:y1,a:b]
    L=cv2.imread(f'r_{left}/xcc_body_p{i}.png')[y0:y1];R=cv2.imread(f'r_{right}/xcc_body_p{i}.png')[y0:y1]
    gap=np.full((d.shape[0],12,3),255,np.uint8)
    p=np.hstack([L,gap,d,gap,R]);s=600/p.shape[0] if reg!='boots' else 1100/p.shape[1]
    p=cv2.resize(p,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    lab=np.full((40,p.shape[1],3),255,np.uint8)
    for txt,x in (('A',int(p.shape[1]*.16)),('DRAWING',int(p.shape[1]*.42)),('B',int(p.shape[1]*.82))):cv2.putText(lab,txt,(x,30),cv2.FONT_HERSHEY_SIMPLEX,1,(0,0,0),2)
    return np.vstack([lab,p])
import os
keys={}
for reader,flip in (('reader1',False),('reader2',True)):
    os.makedirs(f'{out}/{reader}',exist_ok=True);items=list(PAIRS)+[('control','ac18',rng.choice([1,2,3]),'head' if _o.environ.get('OCR','1')!='1' else 'torso')]
    order=list(range(len(items)));rng.shuffle(order);key=[]
    base_sides=[rng.random()<.5 for _ in PAIRS]
    for n,k in enumerate(order,1):
        tag,cand,i,reg=items[k]
        if tag=='control':left=right='ac18';side='same'
        else:
            candA=base_sides[k]^flip;left,right=(cand,'ac18') if candA else ('ac18',cand);side='A' if candA else 'B'
        cv2.imwrite(f'{out}/{reader}/{n:02d}.png',panel(i,reg,left,right),[cv2.IMWRITE_PNG_COMPRESSION,3])
        key.append(dict(n=n,tag=tag,view=V[i],region=reg,candidate_side=side))
    keys[reader]=key
json.dump(keys,open(f'{out}/key.json','w'),indent=1);print('ok',{r:len(k) for r,k in keys.items()})
