"""Final QA sheets of the built strips (what the engine reads), one per hero, with the anchor drawn as a red cross.
usage: final_qa.py"""
import json
from PIL import Image, ImageDraw
ROOT='assets/sprites/pixellab/'; m=json.load(open(ROOT+'anim_manifest.json')); s=2
for hero in ('jade','max','charlie'):
    es=[e for e in m['entries'] if e['hero']==hero]; rows=[]
    for e in es:
        fr=[Image.open(f"{ROOT}{e['src']}/frame_{k:03d}.png").convert('RGBA') for k in range(e['frames'])]
        rows.append((e,fr))
    cols=(2 if hero=='jade' else 3); cellw=max(sum(f.width*s+4 for f in fr) for e,fr in rows)+8
    # pack rows into columns greedily
    H=[0]*cols; place=[]
    for e,fr in rows:
        c=H.index(min(H)); place.append((c,H[c])); H[c]+=fr[0].height*s+16
    o=Image.new('RGBA',(cellw*cols,max(H)),(96,100,110,255)); d=ImageDraw.Draw(o)
    for (e,fr),(c,y) in zip(rows,place):
        x=c*cellw+4; d.text((x,y+2),f"{e['old_strip']} [{e['dir']}] {e['qa']}",fill=(255,255,255,255))
        for f in fr:
            g=f.copy(); ax,ay=e['anchor']; p=g.load()
            for k in range(-2,3):
                if 0<=ax+k<g.width and 0<=ay<g.height: p[ax+k,ay]=(255,0,0,255)
                if 0<=ay+k<g.height: p[ax,ay+k]=(255,0,0,255)
            o.alpha_composite(g.resize((g.width*s,g.height*s),Image.NEAREST),(x,y+14)); x+=g.width*s+4
    out=f'{ROOT}previews/pl_first_half_{hero}.png'; o.save(out); print(out,o.size)
