"""Assemble lossless, registered native-resolution samples for review and the single Jade sheet."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
from am_review import sheet_base,artg,bg,rule,txt,R,second

views={'Three-quarter':(-16,(1018,133,1086,160),[(247,156,350,237),(412,156,492,237)]),
       'Front':(0,(407,127,483,157),[(197,149,321,238),(393,149,502,238)])}

def eyes(tag,view,k):
    angle,_,boxes=views[view]
    im=Image.open(Path('audit')/tag/'detail'/f'eye_{angle}_{k}x.png').convert('RGB')
    assert im.size==(640*k,360*k)
    pics=[im.crop(tuple(k*c for c in box)) for box in boxes]
    if k==2:
        return im.crop(tuple(k*c for c in (boxes[0][0],boxes[0][1],boxes[1][2],boxes[0][3])))
    out=Image.new('RGB',(sum(p.width for p in pics)+12,pics[0].height),bg)
    out.paste(pics[0]);out.paste(pics[1],(pics[0].width+12,0));return out

def sheet(tag):
    top=sheet_base('am31',tag);out=Image.new('RGB',(2176,3416),bg);out.paste(top);d=ImageDraw.Draw(out)
    y=2032
    for view,(_,box,_) in views.items():
        d.line((32,y,2144,y),fill=rule,width=2);txt(d,(32,y+40),f'Guitar eyes  /  {view}',30,True)
        ref=artg.crop(box);rw=min(226,ref.width*3);out.paste(ref.resize((rw,round(rw*ref.height/ref.width)),R),(30,y+115))
        for x,n in [(32,'Drawing'),(268,'Before  /  am32'),(1226,'After  /  '+tag)]:txt(d,(x,y+84),n,21,True)
        for k,yy in [(2,y+119),(4,y+324)]:
            if k==4:txt(d,(32,yy+22),'4×',25,True)
            else:txt(d,(32,yy+130),'2×',25,True)
            for x,t in [(266,'am32'),(1224,tag)]:
                im=eyes(t,view,k);out.paste(im,(x,yy))
        y+=677
    out.save('am_jade_sheet.jpg',quality=96,subsampling=0,optimize=True)

def pack(tag):
    root=Path('blind')/tag;keys={}
    for reader,flip in [('linden',False),('mica',True),('chert',False)]:
        folder=root/reader;folder.mkdir(parents=True,exist_ok=True);keys[reader]={}
        for idx,(view,ctrl) in enumerate([('Three-quarter',False),('Front',False),('Three-quarter',True)]):
            rev=flip^(idx==1)
            tags=[tag,'am32'] if rev else ['am32',tag]
            if ctrl or reader=='chert':tags=['am32','am32'] if flip else [tag,tag]
            panel=Image.new('RGB',(1500,550),bg);d=ImageDraw.Draw(panel)
            _,box,_=views[view];ref=artg.crop(box);x=750-ref.width*2
            panel.paste(ref.resize((ref.width*4,ref.height*4),R),(x,42))
            txt(d,(x,22),'Drawing',20,True)
            for j,(label,t) in enumerate(zip(['A','B'],tags)):
                im=eyes(t,view,4);im.thumbnail((720,355),R);x=10+j*750
                txt(d,(x,200),label,26,True);panel.paste(im,(x,231))
            fn=f'plate_{idx+1:02d}.png';panel.save(folder/fn);keys[reader][fn]=tags
    Path(f'audit/{tag}_blind_key.json').write_text(json.dumps(keys,indent=2))
if __name__=='__main__':{'sheet':sheet,'pack':pack}[sys.argv[1]](sys.argv[2])
