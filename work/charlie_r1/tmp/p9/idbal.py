"""idbal.py TAG OUTDIR SEED: position-balanced identification pack from metric/out/TAG/judge pairs: every pair in both orders, shuffled.
Key OUTDIR/_secret/key.json {sheet:{pair,view,crop,render:'A'|'B'}}. Score with idscore.py."""
import sys,os,json,random,cv2,numpy as np
tag,out,seed=sys.argv[1],sys.argv[2],int(sys.argv[3]);rnd=random.Random(seed)
jd=f'metric/out/{tag}/judge';key=json.load(open(jd+'/_secret/key.json'));os.makedirs(out+'/_secret',exist_ok=True)
items=[]
for k in key:
    im=cv2.imread(f"{jd}/pair_{k['pair']:02d}.png");h,w=im.shape[:2];hw=(w-24)//2
    L,R=im[:,:hw],im[:,hw+24:]
    items.append((k,im,k['render']));sw=np.hstack([R,np.full((h,24,3),255,np.uint8),L]);items.append((k,sw,'B' if k['render']=='A' else 'A'))
rnd.shuffle(items);K={}
for i,(k,im,r) in enumerate(items):
    n=f'sheet_{i+1:02d}';cv2.imwrite(f'{out}/{n}.png',im);K[n]=dict(pair=k['pair'],view=k['view'],crop=k['crop'],render=r)
json.dump(K,open(out+'/_secret/key.json','w'),indent=1);print(len(K))
