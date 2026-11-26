"""Preview sheets for the Jade v3 hi canon character.
usage: sheets.py <rotations_dir> <out_prefix>            -> <prefix>_rot0.png (S,SE,E,NE) / _rot1.png (N,NW,W,SW), 2x nearest
       sheets.py --ba <orig_dir> <new_dir> <out_prefix>  -> before/after sheet per direction (<prefix>_ba_<dir>.png) + one overview
       sheets.py --crop <png> <x0> <y0> <x1> <y1> <scale> <out>"""
import sys
from PIL import Image, ImageDraw
BG=(70,72,84,255)
ORDER=['south','south-east','east','north-east','north','north-west','west','south-west']
def cell(path, scale, box=None):
    im=Image.open(path).convert('RGBA')
    if box: im=im.crop(box)
    im=im.resize((im.size[0]*scale,im.size[1]*scale),Image.NEAREST)
    bg=Image.new('RGBA',im.size,BG); bg.alpha_composite(im); return bg
def row(cells, gap=0, labels=None):
    w=sum(c.size[0] for c in cells)+gap*(len(cells)-1); h=max(c.size[1] for c in cells)
    top=14 if labels else 0
    sh=Image.new('RGBA',(w,h+top),BG); x=0; d=ImageDraw.Draw(sh)
    for i,c in enumerate(cells):
        sh.paste(c,(x,top))
        if labels: d.text((x+4,2),labels[i],fill=(255,255,120,255))
        x+=c.size[0]+gap
    return sh
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='--ba':
        od,nd,pre=a[1:4]; rows=[]
        for n in ORDER:
            r=row([cell(f'{od}/{n}.png',3),cell(f'{nd}/{n}.png',3)],gap=6,labels=[n+' BEFORE (jade_v3_hi)',n+' AFTER (jade_v3_hi_canon)'])
            r.save(f'{pre}_ba_{n}.png'); rows.append(r)
        # overview: 4 columns x 2 rows of before/after pairs at 2x
        cells=[row([cell(f'{od}/{n}.png',2),cell(f'{nd}/{n}.png',2)],gap=4,labels=[n+' before',n+' after']) for n in ORDER]
        w=cells[0].size[0]; h=cells[0].size[1]
        ov=Image.new('RGBA',(w*2+8,h*4),BG)
        for i,c in enumerate(cells): ov.paste(c,((i%2)*(w+8),(i//2)*h))
        ov.save(f'{pre}_before_after_all.png')
    elif a[0]=='--crop':
        p=a[1]; box=tuple(map(int,a[2:6])); sc=int(a[6]); cell(p,sc,box).save(a[7])
    else:
        d,pre=a[0:2]
        row([cell(f'{d}/{n}.png',2) for n in ORDER[:4]]).save(pre+'_rot0.png')
        row([cell(f'{d}/{n}.png',2) for n in ORDER[4:]]).save(pre+'_rot1.png')
