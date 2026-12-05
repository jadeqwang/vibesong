# judge_pairs.py TAG [seed] : shuffled reference/render zoom pairs (hairline, temple, profile temple, profile ear) -> out/judge_TAG/pNN.jpg + key.json (do not show the key to the judge)
import sys, cv2, glob, json, os, numpy as np
H3='/home/jade/Documents/vibesong/work/jade_r15/hair3'; T=sys.argv[1]; rng=np.random.default_rng(int(sys.argv[2]) if len(sys.argv)>2 else 11)
O=f'{H3}/out/judge_{T}'; os.makedirs(O,exist_ok=True); key={}
refs=sorted(glob.glob(f'{H3}/out/{T}_z_*_ref.png')); order=rng.permutation(len(refs))
for n,i in enumerate(order):
    r=cv2.imread(refs[i]); m=cv2.imread(refs[i].replace('_ref.png','_ren.png')); sw=bool(rng.integers(2))
    a,b=(m,r) if sw else (r,m); gap=np.full((640,24,3),255,np.uint8)
    im=np.hstack([a,gap,b]); cv2.putText(im,'A',(12,36),cv2.FONT_HERSHEY_SIMPLEX,1.1,(0,255,255),3); cv2.putText(im,'B',(676,36),cv2.FONT_HERSHEY_SIMPLEX,1.1,(0,255,255),3)
    cv2.imwrite(f'{O}/p{n:02d}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,93]); key[f'p{n:02d}']=dict(render='A' if sw else 'B',crop=os.path.basename(refs[i])[len(T)+3:-8])
json.dump(key,open(f'{H3}/out/judge_{T}_key.json','w'),indent=1); print(len(key),'pairs ->',O)
