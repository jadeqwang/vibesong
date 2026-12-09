"""Render two counterbalanced sets of comparisons, on the published cameras."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,random
from lib3d import VIEWS,V5
root=Path('out/judges');root.mkdir(exist_ok=True)
rng=random.Random(91209)
dirs={'b':Path('../3d_astra/renders/final'),'c':Path('../3d_opus/renders/c'),'d':Path('../3d_astra_d/renders/d'),'e':Path('renders/e')}
tasks=[]
for other in ['b','c','d']:
    flips=[True,False]*4;rng.shuffle(flips)
    for i,v in enumerate(VIEWS+[rng.choice(VIEWS)]):
        pair=[other,'e'] if i<7 else [other,other]
        if flips[i]:pair.reverse()
        tasks.append((v,pair))
rng.shuffle(tasks);key={}
for r in [1,2]:
    pack=root/f'reader{r}';pack.mkdir(exist_ok=True)
    key[r]={}
    for i,(v,pair) in enumerate(tasks):
        if i%4==0: panel=Image.new('RGB',(1152,1936),'white')
        left,right=pair if r==1 else pair[::-1]
        row=f'R{i+1:02d}';key[r][row]=dict(view=v,left=left,right=right)
        y=(i%4)*484;ImageDraw.Draw(panel).text((8,y+5),f'{row}        LEFT                                    PAINTING                                     RIGHT',fill='black',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16))
        for j,folder in enumerate([dirs[left],Path(V5),dirs[right]]):
            with Image.open(folder/(v+'.png')) as im:
                panel.paste(im.crop((0,72,1024,1280)).resize((384,453),Image.Resampling.LANCZOS),(j*384,y+30))
        if i%4==3: panel.save(pack/f'panel_{1+i//4}.jpg',quality=95,subsampling=0)
(root/'key.json').write_text(json.dumps(key,indent=2))
