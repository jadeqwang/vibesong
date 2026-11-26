import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; rows=[r.split(',') for r in sys.argv[2:]]
W=max(len(r) for r in rows); c=130; z=3
sh=Image.new('RGBA',(W*c,len(rows)*c),(40,40,48,255))
for j,r in enumerate(rows):
  for i,f in enumerate(r):
    im=Image.open(f).convert('RGBA'); sh.alpha_composite(im,(i*c+(c-im.width)//2,j*c+(c-im.height)//2))
    ImageDraw.Draw(sh).line([(i*c, j*c+3+104+(c-124)//2),(i*c+c-4, j*c+3+104+(c-124)//2)],fill=(255,0,0,80))
sh.resize((sh.width*z,sh.height*z),Image.NEAREST).save(out)
