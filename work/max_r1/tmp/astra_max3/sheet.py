"""Use the round-two sheet dimensions with only the drawing and retained model in each pair."""
import sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
from am_review import sheet_base,artg,bg,rule,txt,R
from am49_review import eyes,views

def sheet(standing,playing):
    out=Image.new('RGB',(2176,3416),bg);out.paste(sheet_base(standing,playing));d=ImageDraw.Draw(out)
    for i,(v,(_,box,_)) in enumerate(views.items()):
        y=2032+677*i;d.line((32,y,2144,y),fill=rule,width=2)
        txt(d,(32,y+40),'Guitar eyes  /  '+v,30,True)
        for x,label in [(32,'Drawing'),(1092,playing)]:txt(d,(x,y+85),label,22,True)
        draw=artg.crop(box)
        for k,dy in [(2,118),(4,325)]:
            m=eyes(playing,v,k)
            # Centre each full pair in its own column, keeping the detail rows' native scale.
            if k==2:
                r=ImageOps.contain(draw,m.size,R)
            else:
                # Same separation as the model's two 4x eye crops.
                boxes=([(1025,136,1053,159),(1060,134,1084,157)] if i==0 else [(412,130,443,153),(454,126,482,151)])
                r=Image.new('RGB',m.size,bg);xoff=0
                for j,b in enumerate(boxes):
                    width=(views[v][2][j][2]-views[v][2][j][0])*4
                    tile=ImageOps.contain(artg.crop(b),(width,m.height),R)
                    r.paste(tile,(xoff+(width-tile.width)//2,(m.height-tile.height)//2));xoff+=width+12
            txt(d,(33,y+dy+22),str(k)+'×',20,True)
            out.paste(r,(66+(986-r.width)//2,y+dy))
            out.paste(m,(1092+(1048-m.width)//2,y+dy))
    out.save('am_jade_sheet.jpg',quality=96,subsampling=0,optimize=True)
if __name__=='__main__':sheet(*sys.argv[1:])
