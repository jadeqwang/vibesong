"""Same-size candidates on opposite sides of the approved drawing, with a hidden repeat."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
from am_review import standing,guitar,artg,txt,bg,R
from am49_review import views
here=Path('audit');old=Path('../astra_max2/audit')
def eyes(folder,angle,box,k=4):
    im=Image.open(folder/'detail'/f'eye_{angle}_{k}x.png')
    return im.crop(tuple(k*t for t in box))
def plate_data(kind,tag):
    base=old/'am49';test=here/tag
    if kind=='stand':
        a,b=standing(old/'am31/basebody'),standing(test/'basebody')
        for v in a:
            yield v,[p.crop((55,157,390,390)) for p in (a[v][1],a[v][0],b[v][1])]
    elif kind in ('play','stance'):
        mode='torso' if kind=='play' else 'full'
        a,b=guitar(base/'match',mode),guitar(test/'match',mode)
        for v in a:
            ims=a[v][1],a[v][0],b[v][1]
            yield v,[p.crop((12,40,340,235)) if kind=='play' else p for p in ims]
    elif kind=='eyes':
        for v,(angle,box,_) in views.items():
            crop=(195,145,504,242) if angle==0 else (241,155,493,240)
            yield v,[eyes(base,angle,crop),artg.crop(box),eyes(test,angle,crop)]
    elif kind=='line':
        for v,box,crop in [('Outer corner',(456,131,483,151),(456,152,509,214)),('Whole front eyes',views['Front'][1],(195,145,504,242))]:
            yield v,[eyes(base,0,crop),artg.crop(box),eyes(test,0,crop)]
def pack(kind,tag):
    rows=list(plate_data(kind,tag));rows.insert(1,('repeat',rows[0][1]))
    key={}
    for rid,swap in [('ash',False),('elm',True)]:
        dest=Path('blind')/tag/rid;dest.mkdir(parents=True,exist_ok=True);key[rid]={}
        for i,(v,(a,r,b)) in enumerate(rows):
            if v=='repeat':a=b
            flip=swap^(i%2==0)
            p=Image.new('RGB',(1152,530 if kind=='stance' else 315),bg);d=ImageDraw.Draw(p)
            for j,(lbl,im) in enumerate(zip(['A','Drawing','B'],[b,r,a] if flip else [a,r,b])):
                im=ImageOps.contain(im,(376,p.height-50),R)
                x=384*j
                txt(d,(x+12,20),lbl,20,True);p.paste(im,(x+(384-im.width)//2,40+(p.height-50-im.height)//2))
            fn=f'plate_{i+1:02d}.png';p.save(dest/fn)
            key[rid][fn]=dict(view=v,choices=['new','new'] if v=='repeat' else (['new','before'] if flip else ['before','new']))
    Path(f'audit/{tag}_key.json').write_text(json.dumps(key,indent=1))
if __name__=='__main__':pack(*sys.argv[1:])
