"""Contact sheets for PixelLab frames. usage: sheet.py out.png scale [--cols N] img1 img2 ...  (nearest upscale, grey bg, baseline ticks)"""
import sys
from PIL import Image
def sheet(paths, out, scale=4, cols=None, bg=(96,100,110,255)):
    ims=[Image.open(p).convert('RGBA') for p in paths]
    cols=cols or len(ims)
    w=max(i.width for i in ims)*scale; h=max(i.height for i in ims)*scale
    rows=(len(ims)+cols-1)//cols
    S=Image.new('RGBA',(cols*(w+4)+4,rows*(h+4)+4),bg)
    for k,i in enumerate(ims):
        i=i.resize((i.width*scale,i.height*scale),Image.NEAREST)
        S.alpha_composite(i,(4+(k%cols)*(w+4),4+(k//cols)*(h+4)))
    S.save(out); return S.size
if __name__=='__main__':
    a=sys.argv[1:]; out=a[0]; scale=int(a[1]); a=a[2:]; cols=None
    if a[0]=='--cols': cols=int(a[1]); a=a[2:]
    print(out, sheet(a,out,scale,cols))
