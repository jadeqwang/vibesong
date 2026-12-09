"""bun b vs bun c. Seven target views plus one hidden identical-pair control; inverse orders across readers."""
import sys, random, json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from lib3d import VIEWS,V5
root=Path('out/judges_c'); root.mkdir(exist_ok=True)
rng=random.Random(51177)
tag=sys.argv[1]; tasks=[(v,False) for v in VIEWS]+[(VIEWS[3],True)]
rng.shuffle(tasks); first=[0,1]*4; rng.shuffle(first)
key={}
for reader in [1,2]:
    banks=[Image.new('RGB',(1152,4*484),'white') for _ in range(2)]
    mapping={}
    for i,(v,control) in enumerate(tasks):
        prefix='R'+str(i+1)
        idx=first[i]^(reader-1); order=[Path('../3d_astra/renders/final'),Path('renders')/tag]
        if idx: order.reverse()
        if control: order[1]=order[0]
        mapping[prefix]={'view':v,'control':control,'left':'c' if order[0]==Path('renders')/tag else 'b'}
        bank=banks[i//4]; y=i%4*484
        # A common crop, locked across the corresponding three images, preserves scale.
        for j,p in enumerate([order[0],Path(V5),order[1]]):
            with Image.open(p/(v+'.png')) as im:
                box=(0,72,1024,1280)
                crop=im.crop(box).resize((384,453),Image.Resampling.LANCZOS)
                bank.paste(crop,(j*384,y+31))
        ImageDraw.Draw(bank).text((8,y+5),prefix+'      LEFT                                 PAINTING                                 RIGHT',fill='black',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16))
    for j,im in enumerate(banks): im.save(root/f'panel{reader}_{j+1}.jpg',quality=94)
    key[str(reader)]=mapping
(root/'key.json').write_text(json.dumps(key,indent=2))
