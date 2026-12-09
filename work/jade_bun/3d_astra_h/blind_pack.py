"""Lossless, side-swapped judge panels. The back painting anchors the two unpainted rear angles."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib, io, json, random, os
from lib3d import V5,VIEWS
root=Path(os.environ.get('BUN_JUDGE_DIR','out/judges'))
rng=random.Random(int(os.environ.get('BUN_BLIND_SEED',611287)))
dirs=dict(b=Path('../3d_astra/renders/final'),d=Path('../3d_astra_d/renders/d'),
          f=Path('../3d_astra_f/renders/f'),h=Path(os.environ.get('BUN_RENDER_DIR','renders/h')))
views=VIEWS+['rear34_l','rear34_r']
tasks=[]
for version in ('b','d','f'):
    flips=[0,1]*5
    rng.shuffle(flips)
    for view,flip in zip(views,flips):
        pair=(version,'h')
        tasks.append((view,pair[::-1] if flip else pair))
for version,view in zip(['d','f','h'],['head_profile_r','rear34_l','head_back']):
    tasks.append((view,(version,version)))
rng.shuffle(tasks)

def tile(path,rear):
    with Image.open(path) as im:
        crop=im.convert('RGB').crop((0,0,1024,815) if rear else (0,95,1024,910))
        buf=io.BytesIO()
        crop.resize((382,304),Image.Resampling.LANCZOS).save(buf,format='PNG')
        return buf.getvalue()

font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
key={}; hashes={}
for reader in [1,2]:
    folder=root/f'reader{reader}';folder.mkdir(parents=True,exist_ok=True)
    key[reader]={}
    for i,(view,pair) in enumerate(tasks):
        if i%3==0: panel=Image.new('RGB',(1146,1002),'white')
        row=f'R{i+1:02d}'; left,right=pair if reader==1 else pair[::-1]
        key[reader][row]=dict(view=view,left=left,right=right)
        rear=view.startswith('rear')
        target='head_back' if rear else view
        frame=tile(dirs[left]/(view+'.png'),rear)
        other=frame if left==right else tile(dirs[right]/(view+'.png'),rear)
        if left==right:
            dest=root/'controls'/row;dest.mkdir(parents=True,exist_ok=True)
            for side,data in [('left',frame),('right',other)]:
                (dest/(side+'.png')).write_bytes(data)
            assert (dest/'left.png').read_bytes()==(dest/'right.png').read_bytes()
            hashes[row]=hashlib.sha256(frame).hexdigest()
        y=(i%3)*334
        label='back painting (nearest view)' if rear else 'painting'
        ImageDraw.Draw(panel).text((6,y+4),f'{row}    LEFT                                          {label.upper()}                                          RIGHT',fill='black',font=font)
        for j,data in enumerate([frame,tile(Path(V5)/(target+'.png'),False),other]):
            panel.paste(Image.open(io.BytesIO(data)),(382*j,y+30))
        if left==right:
            assert panel.crop((0,y+30,382,y+334)).tobytes()==panel.crop((764,y+30,1146,y+334)).tobytes()
        if i%3==2:panel.save(folder/f'panel_{i//3+1:02d}.png')
(root/'key.json').write_text(json.dumps(key,indent=2))
(root/'control_sha256.json').write_text(json.dumps(hashes,indent=2))
