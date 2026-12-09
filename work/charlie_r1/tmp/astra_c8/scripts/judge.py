"""Build opposite-side blind packets, holding every control image byte-identical."""
import json,random,sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from ac_measure import cam
tag=sys.argv[1]
drawing=Path('../../../../assets/concepts/charlie_turn_r1')
turn=Image.open(drawing/'body_turn.png').convert('RGB')
rng=random.Random(808193); cases=[]
names=['front','three-quarter','profile','back']
boxes=[(119,56,280,220),(94,54,255,218),(28,54,204,223),(113,53,279,219)]
def loadturn(t,i):return Image.open(f'r_{t}/xcc_body_p{i}.png').convert('RGB')
for i,name in enumerate(names):
    lo,hi=cam[i]['crop']
    ref=turn.crop((lo,0,hi,turn.height))
    for label,box in [('turn',None),('detail',boxes[i])]:
        imgs=[loadturn('oc5u',i),ref,loadturn(tag,i)]
        if box: imgs=[im.crop(box).resize((338,338),Image.Resampling.LANCZOS) for im in imgs]
        else:
            imgs=[im.resize((round(im.width*720/im.height),720),Image.Resampling.LANCZOS) for im in imgs]
        cases.append((label+' '+name,imgs))
i=2;lo,hi=cam[i]['crop'];ref=turn.crop((lo,0,hi,turn.height))
imgs=[loadturn('oc5c',i),ref,loadturn(tag,i)]
cases.append(('oc5c profile',[im.crop(boxes[i]).resize((338,338),Image.Resampling.LANCZOS) for im in imgs]))
for name in ('head_front','head_q34_l','head_profile_l'):
    cases.append((name,[im.convert('RGB').resize((430,430),Image.Resampling.LANCZOS) for im in [Image.open(f'metric/out/oc5u/{name}.png'),Image.open(drawing/(name+'.png')),Image.open(f'metric/out/{tag}/{name}.png')]]))
sides=[0,1]*(len(cases)//2);rng.shuffle(sides)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
keys={}
for j,reader in enumerate(('cedar','maple')):
    folder=Path('judge')/reader;folder.mkdir(exist_ok=True,parents=True)
    order=list(range(len(cases)))+[-1,-2];rng.shuffle(order);records=[]
    for n,idx in enumerate(order,1):
        test=idx if idx>=0 else [1,8][-idx-1]
        label,(old,ref,new)=cases[test]
        left,right=(new,old) if sides[test]^j else (old,new)
        if idx<0:right=left.copy();assert right.tobytes()==left.tobytes()
        panel=Image.new('RGB',(left.width*3,left.height+32),'white')
        for c,(im,title) in enumerate(zip([left,ref,right],['A','Drawing','B'])):
            panel.paste(im,(c*left.width,32));ImageDraw.Draw(panel).text((c*left.width+6,5),title,font=font,fill='black')
        panel.save(folder/f'{n:02}.png')
        records.append(dict(panel=n,comparison=label if idx>=0 else 'control',candidate=('A' if sides[test]^j else 'B') if idx>=0 else 'same'))
    keys[reader]=records
Path('judge/key.json').write_text(json.dumps(keys,indent=1)+'\n')
