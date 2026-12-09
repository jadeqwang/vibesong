"""Stack each shuffled card set with neutral case numbers outside the panels."""
from pathlib import Path
from PIL import Image,ImageDraw
import sys
for arg in sys.argv[1:]:
    for folder in sorted((Path('readers')/arg).glob('r[12]')):
        files=sorted(folder.glob('card*.png'));images=[Image.open(p) for p in files]
        h=sum(i.height+24 for i in images);w=max(i.width for i in images)
        board=Image.new('RGB',(w,h),'white');draw=ImageDraw.Draw(board);y=0
        for k,im in enumerate(images,1):
            draw.text((8,y+2),f'CASE {k}',fill='black');board.paste(im,(0,y+24));y+=im.height+24
        board.save(folder/'review.jpg',quality=95)
