"""Side-swapped A/drawing/B comparisons with hidden identical-pair controls."""
from pathlib import Path
import random,json,sys
import cv2,numpy as np
from PIL import Image,ImageOps,ImageDraw
from am_review import guitar,font
from am_standing import registered,art

def rgb(a):return Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGR2RGB))

def deck(tag):
    old=Path('../opus_max4/audit/om42a/basebody');new=Path('audit')/tag/'basebody'
    oldg=Path('../astra_max3/audit/am59/match');newg=Path('audit')/(tag+'g')/'match'
    rows=[]
    for (v,d,a,m,_),(_,_,b,_,_) in zip(registered(old),registered(new)):
        center=int(np.mean(np.where(d[282])[0][[0,-1]]))
        for kind,y,h,w in [('figure',15,963,410),('seam',227,146,278)]:
            box=np.s_[y:y+h,center-w//2:center+w//2]
            rows.append((v+' '+kind,rgb(a[box]),rgb(art[box]),rgb(b[box])))
    for kind,mode in [('figure','full'),('seam','torso')]:
        a=guitar(oldg,mode);b=guitar(newg,mode)
        for v,(ref,im) in a.items():
            ims=[im,ref,b[v][1]]
            if mode=='torso':
                ims=[img.crop((25,(40 if i==1 else 52),178,(215 if i==1 else 227))) for i,img in enumerate(ims)]
            rows.append(('guitar '+v+' '+kind,*ims))
    for n in (3,9):
        _,a,r,b=rows[n];rows.append(('repeat',b,r,b))
    random.Random(9021).shuffle(rows)
    key={}
    order=list(range(14));random.Random(512).shuffle(order)
    for rid,swap in [('r1',False),('r2',True)]:
        dest=Path('blind')/tag/rid;dest.mkdir(parents=True,exist_ok=True);key[rid]={}
        for i,(v,a,r,b) in enumerate(rows):
            flip=swap^(order[i]%2==0)
            full=(r.height>600)
            size=(320,600) if full else (494,355)
            panel=Image.new('RGB',(3*(size[0]+10)+10,size[1]+50),'#f8f7f4');draw=ImageDraw.Draw(panel)
            for j,(label,img) in enumerate(zip(['A','Drawing','B'],[b,r,a] if flip else [a,r,b])):
                area=ImageOps.contain(img,size,Image.Resampling.LANCZOS)
                x=10+j*(size[0]+10)
                panel.paste(area,(x+(size[0]-area.width)//2,44+(size[1]-area.height)//2))
                draw.text((x+3,9),label,font=font(20,True),fill='#233636')
            fn=f'plate_{i+1:02d}.jpg';panel.save(dest/fn,quality=96,subsampling=0)
            key[rid][fn]=dict(view=v,A='same' if v=='repeat' else ('new' if flip else 'before'),B='same' if v=='repeat' else ('before' if flip else 'new'))
    Path(f'audit/{tag}_key.json').write_text(json.dumps(key,indent=1))
if __name__=='__main__':deck(sys.argv[1])
