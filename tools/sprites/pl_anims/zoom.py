"""Zoomed crop with pixel-coordinate grid labels. usage: zoom.py in.png out.png x0 y0 x1 y1 [scale]"""
import sys
from PIL import Image, ImageDraw
def zoom(inp,out,x0,y0,x1,y1,s=16):
    im=Image.open(inp).convert('RGBA').crop((x0,y0,x1,y1))
    W,H=im.size; M=22
    o=Image.new('RGBA',(W*s+M,H*s+M),(96,100,110,255))
    o.alpha_composite(im.resize((W*s,H*s),Image.NEAREST),(M,M))
    d=ImageDraw.Draw(o)
    for x in range(W):
        if (x0+x)%2==0: d.text((M+x*s+1,4),str(x0+x),fill=(255,255,255,255))
        d.line([(M+x*s,M),(M+x*s,H*s+M)],fill=(0,0,0,40))
    for y in range(H):
        d.text((2,M+y*s+2),str(y0+y),fill=(255,255,255,255))
        d.line([(M,M+y*s),(W*s+M,M+y*s)],fill=(0,0,0,40))
    o.save(out)
if __name__=='__main__':
    a=sys.argv; zoom(a[1],a[2],*map(int,a[3:7]),*(map(int,a[7:8])))
