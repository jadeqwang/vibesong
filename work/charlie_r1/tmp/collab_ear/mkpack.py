"""tmp/collab_ear/mkpack.py OUT DIR_PIN DIR_CAND SEED SIZE name [name ...] : blind A/B pack. Each sheet = same camera, A left | B right, at SIZE px each.
OUT/p1 and OUT/p2 hold every item once, in OPPOSITE left/right order; within each, the candidate is on the left in half the sheets (position-balanced).
Key in OUT/_secret/key.json. Items with < 30 differing pixels are skipped (printed).
mkpack.py score OUT answers_p1.json answers_p2.json : tally (candidate-pin-tie per judge; items where both judges agree)."""
import sys,os,json,random,cv2,numpy as np
if sys.argv[1]=='score':
    out=sys.argv[2]; key=json.load(open(out+'/_secret/key.json')); res={}
    for p,f in zip(('p1','p2'),sys.argv[3:5]):
        a=json.load(open(f)); t=dict(cand=0,pin=0,tie=0); side=dict(A=0,B=0,TIE=0)
        for s,k in key[p].items():
            v=a.get(s,'TIE').upper(); side[v if v in side else 'TIE']+=1
            w='tie' if v not in 'AB' else ('cand' if k[v]=='cand' else 'pin'); t[w]+=1; res.setdefault(k['item'],{})[p]=w
        print(p,t,'picked sides',side)
    both=dict(cand=[],pin=[],split=[])
    for it,r in sorted(res.items()):
        a,b=r.get('p1'),r.get('p2'); both['cand' if a==b=='cand' else 'pin' if a==b=='pin' else 'split'].append(f'{it}({a[0]}{b[0]})' if a!=b else it)
    print('both agree: cand',len(both['cand']),'pin',len(both['pin']),'split/tie',len(both['split'])); print('PIN wins:',both['pin']); print('split:',both['split']); sys.exit()
out,dp,dc,seed,size=sys.argv[1:6]; size=int(size); rnd=random.Random(int(seed)); items=[]
for n in sys.argv[6:]:
    A=cv2.imread(f'{dp}/{n}.png'); B=cv2.imread(f'{dc}/{n}.png')
    if A is None or B is None: print('missing',n); continue
    d=int((np.abs(A.astype(int)-B.astype(int)).max(2)>6).sum())
    if d<30: print('skip',n,d); continue
    items.append((n,A,B))
rnd.shuffle(items); flip=[i%2==0 for i in range(len(items))]; rnd.shuffle(flip); key=dict(p1={},p2={})
for p,inv in (('p1',False),('p2',True)):
    os.makedirs(f'{out}/{p}',exist_ok=True); order=list(range(len(items))); rnd.shuffle(order)
    for si,i in enumerate(order):
        n,A,B=items[i]; cl=flip[i]^inv; L,R=(B,A) if cl else (A,B)
        P=[cv2.resize(x,(size,size),interpolation=cv2.INTER_AREA) for x in (L,R)]
        for x,l in zip(P,'AB'): cv2.putText(x,l,(8,28),0,.9,(0,0,255),2,cv2.LINE_AA)
        s=f's{si:02d}'; cv2.imwrite(f'{out}/{p}/{s}.jpg',np.hstack([P[0],np.full((size,6,3),255,np.uint8),P[1]]),[cv2.IMWRITE_JPEG_QUALITY,95])
        key[p][s]=dict(item=n,A='cand' if cl else 'pin',B='pin' if cl else 'cand')
os.makedirs(out+'/_secret',exist_ok=True); json.dump(key,open(out+'/_secret/key.json','w'),indent=1)
print(len(items),'items; cand left in p1:',sum(v['A']=='cand' for v in key['p1'].values()),'p2:',sum(v['A']=='cand' for v in key['p2'].values()))
