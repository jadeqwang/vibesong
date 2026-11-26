"""Build assets/sprites/pixellab/anim_manifest.json (schema: engine/checkpoints/art2d_pl.md) from the SPEC table below.
For every entry the picked source frames are copied (optionally cleaned / re-aligned) into
  <hero folder>/strips/<old_strip>/<dir>/frame_00N.png      (one uniform canvas per entry, never touching the PixelLab downloads)
so the engine reads final frames in old-strip frame order (no frame_map needed).
align: 'ground' = keep as generated (feet on the group's ground row); 'air' = shift each frame so its lowest opaque row
sits `lift` texels above the ground row (jump frames: the engine moves the actor, the strip must not bake height);
'grip' = shift each frame so the top-most opaque blob (the gripping fist) is at the anchor (dangle strips: anchor = fist).
clean: drop small detached blobs (stray flying caps, sparkles) below `clean` px area.
usage: build_manifest.py"""
import json, os, glob, sys
from PIL import Image
ROOT='assets/sprites/pixellab/'
OLD=json.load(open('assets/sprites/sprites.json'))['sprites']
J='jade_v4/Idle/animations/'; JD='jade_v4/HairDown/animations/'; M='max_v2/Idle/animations/'; C='charlie_v3/Idle/animations/'
# old_strip: (hero, hero_folder, src_dir, [source frame indices in OLD frame order], opts)
SPEC={}
def add(old, hero, src, frames, **o): SPEC[old+'|'+o.get('dir','east')]=(hero, src, frames, o)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'spec.py')).read())

def group_ground(d): return max(alpha_bbox(Image.open(q).convert('RGBA'))[3]-1 for q in glob.glob(f'{ROOT}{d}/frame_*.png'))
def comps(im, min_area):
    """remove detached opaque blobs smaller than min_area (8-connected); returns cleaned copy"""
    W,H=im.size; px=im.load(); seen=set(); out=im.copy(); op=out.load()
    for y in range(H):
        for x in range(W):
            if px[x,y][3]<128 or (x,y) in seen: continue
            st=[(x,y)]; seen.add((x,y)); blob=[]
            while st:
                a,b=st.pop(); blob.append((a,b))
                for dx in (-1,0,1):
                    for dy in (-1,0,1):
                        n=(a+dx,b+dy)
                        if 0<=n[0]<W and 0<=n[1]<H and n not in seen and px[n][3]>=128: seen.add(n); st.append(n)
            if len(blob)<min_area:
                for p in blob: op[p]=(0,0,0,0)
    return out
def is_hair(c): return c[3]>=128 and max(c[:3])<78 and (max(c[:3])-min(c[:3]))<40
def is_pencilish(c):
    if c[3]<128: return False
    r,g,b=c[:3]
    return (r>190 and g>120 and b<110) or (r>200 and b>90 and g<140) or (b>180 and r<140) or (min(r,g,b)>170) or (r>200 and 90<g<190 and b<80)
Y=(246,186,36,255); FER=(206,212,224,255); PINK=(236,84,140,255); BLUE=(92,150,230,255); HAIRC=(14,11,16,255)
def fix_pencils(im, order):
    """Jade hair-up canon: erase whatever pencil pixels the generator drew on/above the bun and redraw two short yellow
    pencils in a V, caps UP, order = (left cap, right cap). Bun top = first row with a run of >=5 hair pixels."""
    W,H=im.size; px=im.load(); t=c=None
    for y in range(H):
        run=best=0; bx=0
        for x in range(W):
            if is_hair(px[x,y]):
                run+=1
                if run>best: best=run; bx=x
            else: run=0
        if best>=5: t=y; c=bx-best//2; break
    if t is None or t<4: return im
    for y in range(max(0,t-7),t+3):
        for x in range(c-7,c+8):
            if 0<=x<W and is_pencilish(px[x,y]) or (0<=x<W and y<t and px[x,y][3]>=128 and not is_hair(px[x,y])):
                px[x,y]=(0,0,0,0) if y<t else HAIRC
    # stray dark outline pixels left above the bun inside the box
    for y in range(max(0,t-7),t):
        for x in range(c-7,c+8):
            if 0<=x<W and px[x,y][3]>=128: px[x,y]=(0,0,0,0)
    L,R=order
    for (x,y,col) in [(c-1,t-1,Y),(c-2,t-1,Y),(c-2,t-2,FER),(c-3,t-3,L),(c-2,t-3,L),(c+1,t-1,Y),(c+2,t-1,Y),(c+2,t-2,FER),(c+2,t-3,R),(c+3,t-3,R)]:
        if 0<=x<W and 0<=y<H: px[x,y]=col
    return im
def shift(im,dx,dy):
    o=Image.new('RGBA',im.size,(0,0,0,0)); o.alpha_composite(im,(0,0)) if (dx,dy)==(0,0) else o.paste(im,(dx,dy)); return o
def alpha_bbox(im):
    a=im.split()[3].point(lambda v:255 if v>=128 else 0); return a.getbbox()
entries=[]; report=[]
for key,(hero,src,frames,o) in SPEC.items():
    old=key.split('|')[0]; d=o.get('dir','east'); fr=[]
    for i in frames:
        p=f'{ROOT}{i[0]}/frame_{i[1]:03d}.png' if isinstance(i,tuple) else f'{ROOT}{src}/frame_{i:03d}.png'
        im=Image.open(p).convert('RGBA')
        if isinstance(i,tuple):  # frame borrowed from another group: align its ground row + canvas centre to the main group's
            main=Image.open(sorted(glob.glob(f'{ROOT}{src}/frame_*.png'))[0]); mg=group_ground(src); og=group_ground(i[0])
            c=Image.new('RGBA',main.size,(0,0,0,0)); c.alpha_composite(im,(0,0)) if (im.size==main.size and mg==og) else c.paste(im,(main.width//2-im.width//2, mg-og)); im=c
        if o.get('wood'):  # Max: pale cream guitar body -> the natural wood tan of his idle/strum guitar
            q=im.load()
            for yy in range(im.height):
                for xx in range(im.width):
                    r,g,b,a=q[xx,yy]
                    if a>=128 and r>205 and g>180 and 100<b<205 and r-b>45: q[xx,yy]=(int(r*0.88),int(g*0.74),int(b*0.60),a)
        if o.get('kill_white'):
            px=im.load()
            for y in range(im.height):
                for x in range(im.width):
                    if px[x,y][3]>0 and min(px[x,y][:3])>=250: px[x,y]=(0,0,0,0)
        if o.get('clean'): im=comps(im,o['clean'])
        if o.get('pencils') and len(fr) in o.get('pencil_frames',range(99)): im=fix_pencils(im,(BLUE,PINK) if o['pencils']=='east' else (PINK,BLUE))
        fr.append(im)
    W,H=fr[0].size; ground=o.get('ground')
    if ground is None:  # lowest opaque row over the source GROUP (all frames in the folder) = the ground row
        ground=max(alpha_bbox(Image.open(p).convert('RGBA'))[3]-1 for p in glob.glob(f'{ROOT}{src}/frame_*.png'))
    ax=o.get('ax',W//2); anchor=[ax,ground]
    al=o.get('align','ground')
    if al=='air':
        lift=o.get('lift',[0]*len(fr)); fr=[shift(f,0,(ground-lift[k])-(alpha_bbox(f)[3]-1)) for k,f in enumerate(fr)]
    elif al=='grip':
        # top-most opaque row; fist x = mean x of opaque pixels in the top 3 rows
        out=[]; gx,gy=o.get('grip',(W//2,8))
        for f in fr:
            b=alpha_bbox(f); px=f.load(); xs=[x for y in range(b[1],b[1]+3) for x in range(W) if px[x,y][3]>=128]
            out.append(shift(f,gx-round(sum(xs)/len(xs)),gy-b[1]))
        fr=out; anchor=[gx,gy-o.get('grip_dy',0)]
    hero_folder=src.split('/')[0]; dst=f'{hero_folder}/strips/{old}/{d}'; os.makedirs(ROOT+dst,exist_ok=True)
    for p in glob.glob(f'{ROOT}{dst}/frame_*.png'): os.remove(p)
    for k,f in enumerate(fr): f.save(f'{ROOT}{dst}/frame_{k:03d}.png')
    om=OLD.get(old,{})
    e={'hero':hero,'old_strip':old,'dir':d,'pixellab_anim':src.split('animations/')[1] if 'animations/' in src else src,'src':dst,'frames':len(fr),
       'fps':o.get('fps',om.get('fps',8)),'loop':o.get('loop',om.get('loop',True)),'canvas':[W,H],'anchor':anchor,'frame_map':o.get('frame_map'),
       'qa':o.get('qa','?'),'note':o.get('note','')}
    if o.get('attach'): e['attach']=o['attach']
    if o.get('extra'): e['extra']=True
    entries.append(e); report.append(f"{old:26s} {d:5s} {len(fr)}f src={src} frames={frames} anchor={anchor} qa={e['qa']}")
json.dump({'version':1,'generated_by':'tools/sprites/pl_anims/build_manifest.py (+spec.py)','west':'no west entries: engine mirrors east (Max/Charlie west rotations show the guitar edge-on/from behind)','entries':entries},open(ROOT+'anim_manifest.json','w'),indent=1)
print('\n'.join(report)); print(len(entries),'entries')
