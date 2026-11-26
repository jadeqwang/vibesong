import sys
from PIL import Image, ImageDraw
# usage: zoom.py out.png scale x0 y0 x1 y1 img1 img2 ...
out=sys.argv[1]; sc=int(sys.argv[2]); box=tuple(map(int,sys.argv[3:7])); files=sys.argv[7:]
w=(box[2]-box[0])*sc; h=(box[3]-box[1])*sc
sheet=Image.new('RGBA',(w*len(files)+4*(len(files)-1),h+0),(70,72,84,255))
for i,f in enumerate(files):
    im=Image.open(f).convert('RGBA').crop(box).resize((w,h),Image.NEAREST)
    bg=Image.new('RGBA',(w,h),(70,72,84,255)); bg.alpha_composite(im)
    d=ImageDraw.Draw(bg)
    # grid ticks every 10 px
    for x in range(box[0]//10*10,box[2],10):
        if x>=box[0]:
            d.line([((x-box[0])*sc,0),((x-box[0])*sc,6)],fill=(255,255,0,255)); d.text(((x-box[0])*sc+2,6),str(x),fill=(255,255,0,255))
    for y in range(box[1]//10*10,box[3],10):
        if y>=box[1]:
            d.line([(0,(y-box[1])*sc),(6,(y-box[1])*sc)],fill=(255,255,0,255)); d.text((8,(y-box[1])*sc-4),str(y),fill=(255,255,0,255))
    sheet.paste(bg,(i*(w+4),0))
sheet.save(out)
