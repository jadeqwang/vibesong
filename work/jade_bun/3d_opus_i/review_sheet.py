"""The bun-a sheet places two v5/3D pairs per row; the last cell shows both rear views."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from lib3d import VIEWS,V5
directory=Path(sys.argv[1]);out=Path(sys.argv[2])
canvas=Image.new('RGB',(2048,2720),'white'); draw=ImageDraw.Draw(canvas)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',21)
def thumb(path,size):
    with Image.open(path) as im: return im.convert('RGB').resize(size,Image.Resampling.LANCZOS)
for i in range(8):
    x=i%2*1024; y=i//2*680
    if i<7:
        v=VIEWS[i]; label=v[5:]+'  (v5 painting | 3D, same camera)'
        for j,d in enumerate([Path(V5),directory]): canvas.paste(thumb(d/(v+'.png'),(512,640)),(x+512*j,y+40))
    else:
        label='3D only   Left and right back three-quarter views'
        for j,v in enumerate(['rear34_l','rear34_r']):
            canvas.paste(thumb(directory/(v+'.png'),(512,512)),(x+512*j,y+40))
    draw.text((x+9,y+5),label,fill='black',font=font)
canvas.save(out,quality=91,subsampling=0)
