"""pixel helpers"""
from PIL import Image
import colorsys, sys
def load(p): return Image.open(p).convert('RGBA')
def hx(c): return '#%02x%02x%02x'%c[:3]
def rgb(h): h=h.lstrip('#'); return (int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),255)
def cls(p):
    """classify pixel to a char"""
    if p[3]==0: return '.'
    r,g,b=p[:3]; h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255); h*=360
    if v<0.12: return '#'           # black
    if s<0.25 and v<0.35: return 'k' # dark grey
    if 5<=h<=40 and s>0.75: 
        return 'O' if v>0.9 else ('o' if v>0.7 else 'r')   # orange hi/mid/dark
    if 40<h<=65 and s>0.5: return 'Y'
    if (h>=340 or h<5) and s>0.3 and v>0.5: return 'P'  # pink
    if 5<=h<=40 and s<=0.75 and v>0.4: return 's'   # skin
    if 180<=h<=260 and s>0.45 and v<0.45: return 'n' # navy
    if 195<=h<=240 and s>=0.45 and v>=0.45: return 'U' # saturated blue (eraser cap)
    if 180<=h<=230 and s<0.12: return 'W'
    if 180<=h<=230 and s<0.45: 
        return 'w' if v>0.82 else ('g' if v>0.6 else 'd')
    return '?'
def dump(im,x0,y0,x1,y1):
    px=im.load()
    print('    '+''.join(str((x//10)%10) if x%10==0 else ' ' for x in range(x0,x1)))
    print('    '+''.join(str(x%10) for x in range(x0,x1)))
    for y in range(y0,y1):
        print('%3d '%y+''.join(cls(px[x,y]) for x in range(x0,x1)))
if __name__=='__main__':
    im=load(sys.argv[1]); dump(im,*map(int,sys.argv[2:6]))
