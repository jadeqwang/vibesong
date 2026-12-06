"""Position-balanced blind A/B sheets: abbal.py OUTDIR TAG_X TAG_Y seed region:view:x0,y0,x1,y1 ...
Every crop appears twice (X as A once, X as B once), sheets shuffled and numbered; key in OUTDIR/_secret/key.json.
Score: a tag wins a crop only if picked in BOTH orders; split = tie (position bias)."""
import sys,os,json,random,cv2,numpy as np
out,tx,ty,seed=sys.argv[1:5];os.makedirs(out+'/_secret',exist_ok=True);rnd=random.Random(int(seed))
items=[]
for spec in sys.argv[5:]:
    reg,view,box=spec.split(':')
    for order in ([tx,ty],[ty,tx]):items.append((reg,view,box,order))
rnd.shuffle(items);key={}
for i,(reg,view,box,order) in enumerate(items):
    x0,y0,x1,y1=map(int,box.split(','))
    ims={t:cv2.imread(f'metric/out/{t}/{view}.png')[y0:y1,x0:x1] for t in (tx,ty)}
    dr=cv2.imread(f'../../assets/concepts/max_turn_r1/{view}.png')[y0:y1,x0:x1]
    name=f'{i:02d}_{reg}_{view}';key[name]={'A':order[0],'B':order[1],'crop':f'{reg}:{view}'}
    sc=360/max(x1-x0,y1-y0);P=[cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC) for a in (dr,ims[order[0]],ims[order[1]])]
    for a,l in zip(P,['DRAWING','A','B']):cv2.putText(a,l,(6,22),0,.7,(0,0,255),2)
    cv2.imwrite(f'{out}/{name}.jpg',np.hstack([np.pad(a,((0,0),(0,4),(0,0)),constant_values=255) for a in P]))
json.dump(key,open(out+'/_secret/key.json','w'),indent=1)
