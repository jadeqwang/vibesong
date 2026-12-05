"""Balanced primary battery. Retain the original >50% mask-coverage rule and add a central chin crop per primary."""
import sys,json,random
from pathlib import Path
import cv2,numpy as np
root=Path(__file__).resolve().parents[1];tag=sys.argv[1];rd=root/f'metric/out/{tag}';out=rd/'judge';out.mkdir(exist_ok=True);(out/'_secret').mkdir(exist_ok=True)
sys.path.insert(0,str(root/'hair'))
from score import project,render
sys.path[:0]=[str(root/'metric'),str(root/'tools')]
from fitlib import defreckle
from refprep import masks
d=np.load(root/f'build/{tag}_base.npz');items=[]
for sh in json.load(open(root/f'build/{tag}_shots.json'))[:3]:
    v=sh['name'];r=cv2.imread(str(root.parents[1]/f'assets/concepts/charlie_turn_r1/{v}.png'));r=defreckle(r,masks(r))[0]
    m=cv2.imread(str(rd/(v+'.png')));assert m is not None
    fg=np.full(r.shape[:2],False);depth=np.full(r.shape[:2],-np.inf)
    for n in ['Body','Eyes','Teeth','Tongue','CharlieCurls','CharlieCap']:
        od,_,_=render(project(sh,d[n+'/V']),d[n+'/tri']);sel=od>depth;depth[sel]=od[sel];fg[sel]=n not in ['CharlieCurls','CharlieCap']
    fg=cv2.erode((fg&masks(r)['face']).astype('uint8'),np.ones((5,5),'uint8')).astype(bool)
    r[~fg]=128;m[~fg]=128;l=np.load(root/f'metric/ref/{v}_mp.npy')[:,:2]
    e1=l[[33,133]].mean(0);e2=l[[362,263]].mean(0);nose=l[1];mouth=l[[13,14]].mean(0);chin=l[152]
    ys,xs=np.where(fg)
    boxes={'face':[xs.min(),l[[105,334],1].min()-50,xs.max(),chin[1]+20]}
    def add(name,c,w,h):boxes[name]=[c[0]-w/2,c[1]-h/2,c[0]+w/2,c[1]+h/2]
    add('eyes',(e1+e2)/2,400,170);add('eye_a',e1,190,170);add('eye_b',e2,190,170);add('nose',nose-[0,20],200,170);add('mouth',mouth,230,150)
    add('jaw',(mouth+chin)/2+[0,10],380,200);add('cheek',(e1+mouth)/2+[-60 if e1[0]<mouth[0] else 60,20],220,220)
    add('chin_centre',.52*mouth+.48*chin,150,115)
    for k,box in boxes.items():
        x,y,X,Y=np.maximum(0,np.array(box).astype(int));sel=np.s_[y:Y,x:X]
        if fg[sel].mean()<.5:continue
        items.append((v,k,r[sel],m[sel]))
rng=random.Random(137);rng.shuffle(items);labels=(['A','B']*((len(items)+1)//2))[:len(items)];rng.shuffle(labels)
key=[]
for i,((v,k,a,b),label) in enumerate(zip(items,labels),1):
    a,b=(b,a) if label=='A' else (a,b)
    H=232;W=round(H*a.shape[1]/a.shape[0]);W=min(W,560)
    img=np.hstack([cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),np.full((H,16,3),255,'uint8'),cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC)])
    cv2.imwrite(str(out/f'pair_{i:02d}.png'),img);key.append(dict(pair=i,view=v,crop=k,render=label))
(out/'_secret/key.json').write_text(json.dumps(key,indent=1));print('primary pairs',len(items))
