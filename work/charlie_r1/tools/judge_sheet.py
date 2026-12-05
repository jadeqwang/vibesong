from pathlib import Path
from PIL import Image,ImageDraw
import sys
source,dest=map(Path,sys.argv[1:3]);dest.mkdir(exist_ok=True,parents=True)
pairs=sorted(source.glob('pair_*.png'))
for start in range(0,len(pairs),4):
    page=Image.new('RGB',(900,4*268),'white');draw=ImageDraw.Draw(page)
    for k,path in enumerate(pairs[start:start+4]):
        im=Image.open(path).convert('RGB');im.thumbnail((870,244))
        page.paste(im,((900-im.width)//2,268*k+22))
        draw.text((12,268*k+4),f'Pair {int(path.stem.split("_")[-1]):02d}   left = A    right = B',fill='black')
    page.crop((0,0,900,268*min(4,len(pairs)-start))).save(dest/f'panel{1+start//4}.jpg',quality=93)
