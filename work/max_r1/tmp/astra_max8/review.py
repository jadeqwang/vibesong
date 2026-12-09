"""Prepare side-swapped comparisons, exact controls and the release sheet."""
import os
import hashlib,json,random,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from sources import ref,base
from regions import boxes,VIEWS
D=Path('blind')
MODEL=os.getenv('AM8_REVIEW_TAG','am80')
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
def tile(view,build,kind):
    name='head_'+view+'.png'
    whole=kind=='head'; drawing=build=='drawing'
    root=ref if drawing else (base if build=='old' else (Path('audit')/MODEL/'scored')) if whole else Path('audit')/('om42a' if build=='old' else MODEL)/'detail2'
    im=Image.open(root/name).convert('RGB')
    if whole:return im.crop((105,0,925,850)).resize((410,425),Image.Resampling.LANCZOS)
    b=boxes(view);x=min(r[0] for r in b)-6;y=min(r[1] for r in b)-6;X=max(r[2] for r in b)+6;Y=max(r[3] for r in b)+6
    size=(2*(X-x),2*(Y-y))
    return im.crop((x,y,X,Y)).resize(size,Image.Resampling.LANCZOS) if drawing else im.crop((2*x,2*y,2*X,2*Y))
def place(images,title,labels):
    w=max(i.width for i in images);h=max(i.height for i in images);out=Image.new('RGB',(w*len(images)+12*(len(images)+1),h+58),'#242527');d=ImageDraw.Draw(out)
    d.text((12,5),title,font=font(17),fill='white')
    for j,(im,label) in enumerate(zip(images,labels)):
        x=12+(w+12)*j;out.paste(im,(x+(w-im.width)//2,35));d.text((x,36+h),label,font=font(14),fill='#dcdddd')
    return out
def stack(rows):
    im=Image.new('RGB',(max(r.width for r in rows),sum(r.height for r in rows)),'#242527');y=0
    for r in rows:im.paste(r,((im.width-r.width)//2,y));y+=r.height
    return im
def build():
    rng=random.Random(98403 if MODEL=='am83' else (190842 if MODEL=='am86' else 28144));key={}; rows=[]
    for kind in ('head','eyes'):
        trials=[(v,False) for v in VIEWS]+[(v,True) for v in rng.sample(VIEWS,2)]
        rng.shuffle(trials)
        for i,(v,control) in enumerate(trials):
            ident=('H' if kind=='head' else 'E')+str(i+1)
            side=rng.sample(['old','new'],2)
            if control:side=[side[0],side[0]]
            key[ident]={'view':v,'kind':kind,'control':control,'cedar':side,'larch':side[::-1]}
            for reader,pair in [('cedar',side),('larch',side[::-1])]:
                dest=D/reader;dest.mkdir(parents=True,exist_ok=True)
                tiles=[tile(v,pair[0],kind),tile(v,'drawing',kind),tile(v,pair[1],kind)]
                if control:assert tiles[0].tobytes()==tiles[2].tobytes()
                p=place(tiles,f'{ident}   {v.replace("_"," ")}',('Left','Drawing','Right'));p.save(dest/(ident+'.png'))
    Path('audit/key.json').write_text(json.dumps(key,indent=1))
    for v in VIEWS:
        rows.append(place([tile(v,'drawing','head'),tile(v,'new','head')],v.replace('_',' ').title(),('Drawing','am80')))
        rows.append(place([tile(v,'drawing','eyes'),tile(v,'new','eyes')],'Eyes at 2×',('Drawing','am80')))
    stack(rows).save('am_jade_sheet.jpg',quality=94)
if __name__=='__main__':build()
