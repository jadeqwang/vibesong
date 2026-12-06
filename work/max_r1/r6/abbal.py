"""r6/abbal.py OUTDIR TAG_X TAG_Y seed [views] : position-balanced blind A/B eye sheets (copy of charlie o8/abbal.py, Max paths, eye boxes from the drawing's mediapipe lid landmarks).
Each crop twice (X as A once, as B once), shuffled; key in OUTDIR/_secret/key.json. Score with r6/abscore.py."""
import sys,os,json,random,cv2,numpy as np
out,tx,ty,seed=sys.argv[1:5];os.makedirs(out+'/_secret',exist_ok=True);rnd=random.Random(int(seed))
views=sys.argv[5].split(',') if len(sys.argv)>5 else ['head_front','head_q34_l','head_q34_r','head_q34_high','head_q34_low','head_profile_l','head_profile_r','head_high_front','head_front_smile','head_front_sing','head_q34_smile','head_q34_sing']
EYES=[[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246],[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]]
items=[]
for v in views:
    lm=np.load(f'metric/ref/{v}_mp.npy') if os.path.exists(f'metric/ref/{v}_mp.npy') else None
    sides=(1,) if v=='head_profile_l' else (0,) if v=='head_profile_r' else (0,1)
    for i in sides:
        if lm is None or 'profile' in v:
            continue
        p=lm[EYES[i],:2];c=p.mean(0);w=max(np.ptp(p[:,0])*1.9,70);box=(int(c[0]-w/2),int(c[1]-w*.38),int(c[0]+w/2),int(c[1]+w*.38))
        for order in ([tx,ty],[ty,tx]):items.append((f'eye{i}',v,box,order))
rnd.shuffle(items);key={}
for n,(reg,v,box,order) in enumerate(items):
    x0,y0,x1,y1=box
    ims={t:cv2.imread(f'metric/out/{t}/{v}.png')[y0:y1,x0:x1] for t in (tx,ty)}
    dr=cv2.imread(f'../../assets/concepts/max_turn_r1/{v}.png')[y0:y1,x0:x1]
    name=f'{n:02d}_{reg}_{v}';key[name]={'A':order[0],'B':order[1],'crop':f'{reg}:{v}'}
    sc=300/max(x1-x0,y1-y0);P=[cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC) for a in (dr,ims[order[0]],ims[order[1]])]
    for a,l in zip(P,['DRAWING','A','B']):cv2.putText(a,l,(6,22),0,.7,(0,0,255),2)
    cv2.imwrite(f'{out}/{name}.jpg',np.vstack([np.pad(a,((0,4),(0,0),(0,0)),constant_values=255) for a in P]))
json.dump(key,open(out+'/_secret/key.json','w'),indent=1);print('ABBAL',len(items),'sheets in',out)
