"""QA sheet: every manifest entry that has attach points, frames at 3x with each attach point as a magenta/cyan/green dot
and the anchor as a red cross. usage: attach_qa.py [names...] -> previews/pl_first_half_attach.png"""
import json, sys
from PIL import Image, ImageDraw
ROOT='assets/sprites/pixellab/'; m=json.load(open(ROOT+'anim_manifest.json')); s=3; want=sys.argv[1:]
COL=[(255,0,255,255),(0,255,255,255),(0,255,0,255),(255,255,0,255)]
rows=[]
for e in m['entries']:
    if (want and e['old_strip'] not in want) or (not want and 'attach' not in e): continue
    fr=[]
    for k in range(e['frames']):
        g=Image.open(f"{ROOT}{e['src']}/frame_{k:03d}.png").convert('RGBA'); p=g.load()
        def dot(x,y,c):
            for dx in (-1,0,1):
                for dy in (-1,0,1):
                    if 0<=x+dx<g.width and 0<=y+dy<g.height and (dx==0 or dy==0): p[x+dx,y+dy]=c
        dot(*e['anchor'],(255,0,0,255))
        for n,(key,v) in enumerate(sorted((a,b) for a,b in e.get('attach',{}).items() if not a.startswith('_'))):
            pt=v[k]
            for q in (pt if isinstance(pt[0],list) else [pt]): dot(q[0],q[1],COL[n%4])
        fr.append(g)
    bb=None
    for f in fr:
        b=f.getbbox(); bb=b if bb is None else (min(bb[0],b[0]),min(bb[1],b[1]),max(bb[2],b[2]),max(bb[3],b[3]))
    bb=(max(0,bb[0]-3),max(0,bb[1]-3),bb[2]+3,bb[3]+3); fr=[f.crop(bb) for f in fr]
    rows.append((e,fr))
cols=4; per=(len(rows)+cols-1)//cols; cw=max(sum(f.width*s+4 for f in fr) for e,fr in rows)+8
H=[0]*cols; pl=[]
for e,fr in rows:
    c=H.index(min(H)); pl.append((c,H[c])); H[c]+=fr[0].height*s+16
o=Image.new('RGBA',(cw*cols,max(H)),(96,100,110,255)); d=ImageDraw.Draw(o)
for (e,fr),(c,y) in zip(rows,pl):
    x=c*cw+4; d.text((x,y+2),f"{e['old_strip']} {sorted(k for k in e.get('attach',{}) if not k.startswith('_'))}",fill=(255,255,255,255))
    for f in fr: o.alpha_composite(f.resize((f.width*s,f.height*s),Image.NEAREST),(x,y+14)); x+=f.width*s+4
o.save(ROOT+'previews/pl_first_half_attach.png'); print(o.size)
