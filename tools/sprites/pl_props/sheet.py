"""Contact sheet: old prop / effect (nearest 2x, as the engine showed it) above the new hi-res strip. usage: sheet.py [scale] [names...]"""
import json, sys
from PIL import Image, ImageDraw
OUT='assets/sprites/pixellab/props_hi/'; SRC='assets/sprites/'; OLD=json.load(open(SRC+'sprites.json'))['sprites']
m=json.load(open(OUT+'props_manifest.json')); s=int(sys.argv[1]) if len(sys.argv)>1 else 3; want=sys.argv[2:]
rows=[]
for p in m['props']:
    if want and p['name'] not in want: continue
    o=OLD[p['from_old_strip']]; im=Image.open(SRC+o['file']).convert('RGBA'); fr=[]
    for i in p['old_frames']:
        f=im.crop((i*o['frame_w'],0,(i+1)*o['frame_w'],o['frame_h']))
        if p['old_crop']: f=f.crop(tuple(p['old_crop']))
        fr.append(f.resize((f.width*2,f.height*2),Image.NEAREST))
    old=Image.new('RGBA',(sum(f.width for f in fr),fr[0].height)); x=0
    for f in fr: old.paste(f,(x,0)); x+=f.width
    rows.append((p['name'],old,Image.open(OUT+p['file']).convert('RGBA')))
cols=2; cw=max(r[1].width for r in rows)*s+12; H=[0]*cols; pl=[]
for n,a,b in rows:
    c=H.index(min(H)); pl.append((c,H[c])); H[c]+=(a.height+b.height)*s+24
o=Image.new('RGBA',(cw*cols,max(H)),(96,100,110,255)); d=ImageDraw.Draw(o)
for (n,a,b),(c,y) in zip(rows,pl):
    d.text((c*cw+4,y+2),n+'  (top: old at 2x nearest, bottom: new)',fill=(255,255,255,255))
    o.alpha_composite(a.resize((a.width*s,a.height*s),Image.NEAREST),(c*cw+4,y+14)); o.alpha_composite(b.resize((b.width*s,b.height*s),Image.NEAREST),(c*cw+4,y+18+a.height*s))
out='assets/sprites/pixellab/previews/props_hi_old_vs_new.png' if not want else sys.argv[-1]+'.png'
o.save(out if not want else '/tmp/claude-1000/-home-jade-Documents-vibesong/9298a0d7-8253-40de-9e13-8326bbe6ede3/scratchpad/pl/props_part.png'); print(o.size)
