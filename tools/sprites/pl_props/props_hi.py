"""Hi-res (2x density) hero props + effects for the PixelLab first half -> assets/sprites/pixellab/props_hi/ + props_manifest.json.
Every output frame is EXACTLY 2x the old frame (or 2x the crop the engine cuts for an effect), same frame count/order, anchor x2.
Method (code redraw, 0 gens): old frame -> Scale2x twice (4x) -> mode-downsample to 2x (smooth diagonals) -> thin every outline to ONE
fine pixel (inner half takes a darkened fill colour = soft inner edge) -> re-palette (cap = Charlie v3's beige tweed ramp) ->
edge light / shade pass + sparse tweed dither -> optional overrides from props_hi/_gen/<name>_<frame>.png (PixelLab redraws).
usage: props_hi.py"""
import json, os, sys
from collections import Counter
from PIL import Image
SRC='assets/sprites/'; OUT='assets/sprites/pixellab/props_hi/'; OLD=json.load(open(SRC+'sprites.json'))['sprites']
os.makedirs(OUT,exist_ok=True)
T=(0,0,0,0)
def lum(c): return 0.299*c[0]+0.587*c[1]+0.114*c[2]
def scale2x(im):
    W,H=im.size; s=im.load(); o=Image.new('RGBA',(W*2,H*2)); d=o.load()
    g=lambda x,y: s[min(max(x,0),W-1),min(max(y,0),H-1)]
    for y in range(H):
        for x in range(W):
            P=s[x,y]; A=g(x,y-1); B=g(x+1,y); C=g(x-1,y); D=g(x,y+1)
            d[2*x,2*y]=A if (C==A and C!=D and A!=B) else P
            d[2*x+1,2*y]=B if (A==B and A!=C and B!=D) else P
            d[2*x,2*y+1]=C if (D==C and D!=B and C!=A) else P
            d[2*x+1,2*y+1]=D if (B==D and B!=A and D!=C) else P
    return o
def mode_down(im):
    W,H=im.size; s=im.load(); o=Image.new('RGBA',(W//2,H//2)); d=o.load()
    for y in range(H//2):
        for x in range(W//2):
            c=Counter([s[2*x,2*y],s[2*x+1,2*y],s[2*x,2*y+1],s[2*x+1,2*y+1]]).most_common()
            d[x,y]=c[0][0] if c[0][1]>=2 else s[2*x,2*y]
    return o
def smooth2x(im):
    px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x,y][3]<128: px[x,y]=T
            else: px[x,y]=px[x,y][:3]+(255,)
    return mode_down(scale2x(scale2x(im)))
def is_out(c): return c[3]>0 and lum(c)<34
def thin_outline(im, inner=0.62):
    """outline pixels that do not touch transparency (8-neigh) become a darkened copy of the nearest fill colour"""
    W,H=im.size; s=im.copy().load(); d=im.load()
    def get(x,y): return s[x,y] if 0<=x<W and 0<=y<H else T
    for y in range(H):
        for x in range(W):
            c=s[x,y]
            if not is_out(c): continue
            nb=[get(x+dx,y+dy) for dx in (-1,0,1) for dy in (-1,0,1) if dx or dy]
            if any(n[3]==0 for n in nb): continue
            fills=[n for n in nb if n[3]>0 and not is_out(n)]
            if not fills: continue          # interior of a solid dark shape: keep
            f=Counter(fills).most_common(1)[0][0]
            d[x,y]=(int(f[0]*inner),int(f[1]*inner),int(f[2]*inner),255)
    return im
def thin_lines(im):
    """free-standing dark strokes (motion lines, the graphite line) are 2 px after scaling: peel the lower/right half"""
    W,H=im.size; s=im.copy().load(); d=im.load()
    def o(x,y): return 0<=x<W and 0<=y<H and is_out(s[x,y])
    def t(x,y): return not (0<=x<W and 0<=y<H) or s[x,y][3]==0
    for y in range(H):
        for x in range(W):
            if not o(x,y): continue
            # 2-px-wide stroke with transparency on both sides -> drop the right / bottom pixel
            if (o(x-1,y) and t(x-2,y) and t(x+1,y)) or (o(x,y-1) and t(x,y-2) and t(x,y+1)): d[x,y]=T
    return im
CAP={(210,165,110):(214,198,175),(193,146,92):(190,171,150),(178,131,78):(168,148,128),(159,114,64):(146,126,110),(138,96,53):(118,99,87),
     (94,60,28):(84,66,58),(44,27,11):(52,38,34),(1,0,0):(38,26,27),(23,14,6):(38,26,27),(12,7,3):(38,26,27)}
RAMP=[(52,38,34),(84,66,58),(118,99,87),(146,126,110),(168,148,128),(190,171,150),(214,198,175),(230,217,197)]
def near(c,table):
    return min(table,key=lambda k:(k[0]-c[0])**2+(k[1]-c[1])**2+(k[2]-c[2])**2)
def cap_palette(im):
    px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            c=px[x,y]
            if c[3]==0: continue
            k=near(c,list(CAP)); n=CAP[k]
            if k in ((1,0,0),(23,14,6),(12,7,3)) or lum(c)>40: px[x,y]=n+(255,)
            else:  # darkened inner-edge colours from thin_outline: map by luminance onto the low ramp
                px[x,y]=(RAMP[0] if lum(c)<60 else RAMP[1])+(255,)
    return im
def cap_shade(im):
    """one ramp step lighter under a top / left edge, one darker above a bottom / right edge, sparse tweed flecks"""
    W,H=im.size; s=im.copy().load(); d=im.load()
    def kind(x,y):
        if not (0<=x<W and 0<=y<H) or s[x,y][3]==0: return 'T'
        return 'O' if s[x,y][:3]==(38,26,27) else 'F'
    for y in range(H):
        for x in range(W):
            if kind(x,y)!='F' or s[x,y][:3] not in RAMP: continue
            i=RAMP.index(s[x,y][:3])
            if i<2: continue   # hollow / underside stays flat dark
            up=kind(x,y-1)=='O' or kind(x-1,y-1)=='O' and kind(x,y-2)!='F'
            dn=kind(x,y+1)=='O' or kind(x+1,y)=='O'
            if up and i<len(RAMP)-1 and not dn: i+=1
            elif dn and i>2: i-=1
            elif ((x*7+y*13)%11==0) and i>2: i-=1          # tweed fleck
            elif ((x*5+y*3)%17==0) and i<len(RAMP)-2: i+=1
            d[x,y]=RAMP[i]+(255,)
    return im
def glow(im):
    """effects: 1 fine-px lighter core inside 2-px-wide bright strokes is not possible; instead soften stair-steps only (smooth2x did)"""
    return im
def frame(name,i):
    m=OLD[name]; im=Image.open(SRC+m['file']).convert('RGBA'); return im.crop((i*m['frame_w'],0,(i+1)*m['frame_w'],m['frame_h']))
def keyed(im,key):
    px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x,y][3] and not key(*px[x,y][:3]): px[x,y]=T
    return im
def drop_dark_blobs(im):
    W,H=im.size; px=im.load(); seen=set()
    for y in range(H):
        for x in range(W):
            if px[x,y][3] and (x,y) not in seen:
                st=[(x,y)]; seen.add((x,y)); blob=[]
                while st:
                    a,b=st.pop(); blob.append((a,b))
                    for dx in (-1,0,1):
                        for dy in (-1,0,1):
                            n=(a+dx,b+dy)
                            if 0<=n[0]<W and 0<=n[1]<H and n not in seen and px[n][3]: seen.add(n); st.append(n)
                if not any(max(px[q][:3])-min(px[q][:3])>80 for q in blob) or len(blob)<6:
                    for q in blob: px[q]=T
    return im
def arcs_key(fr):
    """keep the cyan arc pixels + the dark pixels hugging them (their outline), recoloured deep teal"""
    W,H=fr.size; s=fr.copy().load(); d=fr.load(); cy=lambda c: c[3] and c[2]>170 and c[1]>130 and c[0]<110
    for y in range(H):
        for x in range(W):
            c=s[x,y]
            if cy(c): continue
            near=any(cy(s[x+dx,y+dy]) for dx in (-1,0,1) for dy in (-1,0,1) if 0<=x+dx<W and 0<=y+dy<H)
            d[x,y]=(8,74,112,255) if (c[3] and lum(c)<40 and near) else T
    return fr
F35={'S':'111100111001111','P':'111101111100100','E':'111100111100111','C':'111100100100111','T':'111010010010010','A':'111101111101101','B':'110101110101110'}
def text(px,x,y,t,col,sc=1):
    for ch in t:
        g=F35[ch]
        for i,b in enumerate(g):
            if b=='1':
                for a in range(sc):
                    for c in range(sc): px[x+(i%3)*sc+a,y+(i//3)*sc+c]=col
        x+=4*sc
def page(kind):
    """hand-built 40x48 pages (fine-pixel redraw of the 20x24 old ones): 1 px outline, paper shade on the right / bottom"""
    W,H=40,48; im=Image.new('RGBA',(W,H),T); px=im.load()
    paper={'zitie':(250,240,216),'tab':(250,250,250),'spec':(250,250,252)}[kind]; sh=tuple(int(c*0.86) for c in paper); OUTL=(30,30,34,255)
    for y in range(H):
        for x in range(W):
            edge=x in (0,W-1) or y in (0,H-1)
            px[x,y]=OUTL if edge else (sh+(255,) if (x>=W-3 or y>=H-3) else paper+(255,))
    def rect(x0,y0,x1,y1,c,fill=True):
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                if fill or x in (x0,x1) or y in (y0,y1): px[x,y]=c+(255,)
    if kind=='zitie':
        R=(224,64,64); K=(30,26,28); G=(240,170,160)
        rect(4,4,14,5,R); rect(30,4,34,5,R)
        rect(5,10,34,41,R,False); rect(6,11,33,40,R,False)
        for i in range(7,33,2): px[i,25]=G+(255,); px[i,26]=G+(255,)
        for i in range(12,40,2): px[19,i]=G+(255,); px[20,i]=G+(255,)
        # 画 : top bar, 田 box with cross, open tray below
        rect(11,14,28,15,K)
        rect(13,18,26,29,K,False); rect(14,19,25,28,K,False); rect(19,18,20,29,K); rect(13,23,26,24,K)
        rect(9,20,10,36,K); rect(29,20,30,36,K); rect(9,35,30,36,K)
    elif kind=='tab':
        K=(30,30,34); G=(150,150,158); R=(224,64,64)
        text(px,5,4,'TAB',K,2)
        for i in range(6): rect(6,18+i*4,34,18+i*4,G)
        rect(6,18,6,38,K); rect(34,18,34,38,K); rect(19,18,20,38,G)
        for (x,y) in [(9,21),(13,25),(24,21),(28,29),(10,33),(25,33),(15,37)]: rect(x,y,x+2,y+1,K)
        rect(29,19,33,20,R); rect(29,23,33,24,R); rect(5,42,18,43,R)
    else:
        B=(44,92,200); Wt=(255,255,255); K=(30,30,34); G=(150,150,158); GR=(52,196,96)
        rect(1,1,38,14,B); text(px,5,3,'SPEC',Wt,2)
        for i,(l,c) in enumerate([(22,K),(16,G),(24,G),(14,G)]):
            y=19+i*6; rect(4,y,7,y+3,GR if i!=2 else G); rect(4,y,7,y+3,(20,110,50) if i!=2 else (110,110,118),False); rect(11,y+1,11+l,y+2,c)
    return im
def largest_blob(im):
    W,H=im.size; px=im.load(); seen=set(); blobs=[]
    for y in range(H):
        for x in range(W):
            if px[x,y][3] and (x,y) not in seen:
                st=[(x,y)]; seen.add((x,y)); blob=[]
                while st:
                    a,b=st.pop(); blob.append((a,b))
                    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        n=(a+dx,b+dy)
                        if 0<=n[0]<W and 0<=n[1]<H and n not in seen and px[n][3]: seen.add(n); st.append(n)
                blobs.append(blob)
    blobs.sort(key=len)
    for b in blobs[:-1]:
        for q in b: px[q]=T
    return im
def build(fr,kind):
    if kind=='arcs': fr=arcs_key(fr)
    if kind=='fxc':   # colour-only effects (notes, rainbow): no dark pixels belong to them
        q=fr.load()
        for y in range(fr.height):
            for x in range(fr.width):
                if q[x,y][3] and (lum(q[x,y])<70 or max(q[x,y][:3])-min(q[x,y][:3])<40): q[x,y]=T
        return smooth2x(fr)
    if kind=='cap1':
        q=fr.load()
        for y in range(fr.height):
            for x in range(fr.width):
                if y<2 or (q[x,y][3] and (q[x,y][2]>q[x,y][0] or (q[x,y][0]>215 and q[x,y][2]>100))): q[x,y]=T
        fr=largest_blob(fr); kind='cap'
    im=smooth2x(fr)
    if kind in ('fx','arcs','line'): im=drop_dark_blobs(im) if kind=='fx' else im
    if kind=='line':
        s=im.copy().load(); d=im.load()
        for y in range(im.height-1):
            for x in range(im.width):
                if s[x,y][3] and y>0 and s[x,y-1][3] and not s[x,y+1][3]: d[x,y]=T
        return im
    if kind=='arcs': return im
    im=thin_outline(im)
    if kind=='cap': im=thin_lines(im); im=cap_palette(im); im=cap_shade(im)
    elif kind=='line': im=thin_lines(im)
    return im
# name -> (source strip, frames, crop in old px or None, colour key or None, kind, anchor in old px, note)
A=lambda n: OLD[n]['anchor']
JOBS={
 'charlie_prop_parachute': ('charlie_prop_parachute',[0,1],None,None,'cap',A('charlie_prop_parachute'),'hat canopy (also the kaizo shield dome, frame 0)'),
 'prop_hat_canopy': ('prop_hat_canopy',[0],None,None,'cap',A('prop_hat_canopy'),'open hat canopy'),
 'charlie_prop_trampoline': ('charlie_prop_trampoline',[0,1,2],None,None,'cap',A('charlie_prop_trampoline'),'0 rest / 1 squash / 2 spring'),
 'charlie_prop_boomerang': ('charlie_prop_boomerang',[0,1,2,3],None,None,'cap',A('charlie_prop_boomerang'),'big spinning cap'),
 'charlie_hat_boomerang': ('charlie_hat_boomerang',[0,1,2],None,None,'cap',A('charlie_hat_boomerang'),'thrown cap projectile'),
 'charlie_prop_hat_stack': ('charlie_prop_hat_stack',[0],None,None,'cap',A('charlie_prop_hat_stack'),'not drawn in 0-86.4 s; included for completeness'),
 'prop_page_zitie': ('prop_page_zitie',[0],None,None,'page',A('prop_page_zitie'),''),
 'prop_page_tab': ('prop_page_tab',[0],None,None,'page',A('prop_page_tab'),''),
 'prop_page_spec': ('prop_page_spec',[0],None,None,'page',A('prop_page_spec'),''),
 # effects = exactly the crops core/art2d.js FX cuts from the old strips (anchor = crop-local old registration point)
 'fx_max_power_chord_flash': ('max_power_chord',[1],[33,0,64,44],None,'fx',[34-33,27],'muzzle flash; engine FX.max_power_chord crop [33,0,64,44], old muzzle point (34,27)'),
 'fx_max_sustain_arcs': ('max_sustain',[0,1],None,None,'arcs',A('max_sustain'),'cyan sound arcs, full old frame, feet-registered'),
 'fx_jade_sing_notes': ('jade_sing',[0,1],[43,0,56,22],None,'fxc',[28-43,43],'orange notes; crop [43,0,56,22]; anchor = old feet anchor relative to the crop'),
 'fx_jade_draw_rainbow': ('jade_draw_rainbow',[0],[41,0,72,26],None,'fxc',[40-41,11],'rainbow arc; crop [41,0,72,26], old pencil tip (40,11)'),
 'fx_jade_draw_graphite': ('jade_draw_graphite',[0],[47,14,72,22],None,'line',[46-47,18-14],'graphite line; crop [47,14,72,22], old pencil tip (46,18)'),
 'fx_charlie_hat_pull_cap': ('charlie_hat_pull',[1,1,1],[18,33,40,44],None,'cap1',[20-18,43-33],'cap on the ground, the cap of old frame 1 (hands keyed out) repeated x3 so the ground cap does not jump; crop [18,33,40,44]; anchor = old feet anchor relative to the crop'),
}
man={'version':1,'generated_by':'tools/sprites/pl_props/props_hi.py','note':'every strip = horizontal frames, frame size exactly 2x the old frame / old crop, anchor 2x; draw at 0.5 world units per texel','props':[]}
for name,(src,frames,crop,key,kind,anc,note) in JOBS.items():
    outs=[]
    for k,i in enumerate(frames):
        f=frame(src,i)
        if key: f=keyed(f,key)
        if crop: f=f.crop(tuple(crop))
        im=page(name.split('_')[-1]) if kind=='page' else build(f,kind)
        g=f'{OUT}_gen/{name}_{k}.png'
        if os.path.exists(g):
            # PixelLab redraw of the main shape (edit_image_pro_flash on the code redraw): keep the code frame's detached motion
            # lines, swap the main blob for the redraw, re-registered to the code blob's bottom-centre
            gi=Image.open(g).convert('RGBA')
            if gi.size==im.size:
                q=gi.load()
                for yy in range(gi.height):
                    for xx in range(gi.width): q[xx,yy]=q[xx,yy][:3]+(255,) if q[xx,yy][3]>=128 else T
                gi=largest_blob(gi); code_main=largest_blob(im.copy()); cb=code_main.getbbox(); gb=gi.getbbox()
                lines=im.copy(); lp=lines.load(); mp=code_main.load()
                for yy in range(im.height):
                    for xx in range(im.width):
                        if mp[xx,yy][3]: lp[xx,yy]=T
                dx=round((cb[0]+cb[2])/2-(gb[0]+gb[2])/2); dy=cb[3]-gb[3]
                sh=Image.new('RGBA',im.size,T); sh.paste(gi,(dx,dy)); lines.alpha_composite(sh); im=lines
        outs.append(im)
    W,H=outs[0].size; strip=Image.new('RGBA',(W*len(outs),H),T)
    for k,im in enumerate(outs): strip.paste(im,(k*W,0))
    strip.save(f'{OUT}{name}.png')
    m=OLD[src]
    man['props'].append({'old_strip':src if not name.startswith('fx_') else None,'name':name,'from_old_strip':src,'old_frames':frames,'old_crop':crop,
        'file':f'{name}.png','frame_w':W,'frame_h':H,'frames':len(outs),'fps':m['fps'],'loop':m['loop'],'anchor':[anc[0]*2,anc[1]*2+1 if not name.startswith('fx_') and not crop else anc[1]*2],'kind':kind,'note':note})
    print(name,(W,H),len(outs))
json.dump(man,open(OUT+'props_manifest.json','w'),indent=1)
