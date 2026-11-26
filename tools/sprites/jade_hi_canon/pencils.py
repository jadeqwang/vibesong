"""Canon pencils for the 6 generated directions: erase the generated pencils, redraw both from ONE 3D model so all 8 views agree.
3D model (head frame: X = her left, Y = up, Z = her front), relative to the bun centre B:
  pink cap end  = (-A, +H, +F)   (her right, tilted slightly forward)
  blue cap end  = (+A, +H, -F)   (her left, tilted slightly back)
  both pencils pass through B (the crossing point, hidden inside the bun); tips hidden.
View angle th (S=0, SE=45, E=90, NE=135, N=180, NW=225, W=270, SW=315):
  screen_x = X cos th + Z sin th ; depth toward viewer = Z cos th - X sin th ; screen_y = -Y
The pencil nearer the viewer is drawn over the bun from its cap to where it enters the bun; the far one only where it
shows outside the hair silhouette."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
A,H,F,R=20.5,16.0,5.0,10.5
ANG={'south':0,'south-east':45,'east':90,'north-east':135,'north':180,'north-west':225,'west':270,'south-west':315}
# per direction: bun centre (screen), bun ellipse radii, head-hair ellipse (cx,cy,rx,ry), box to clean (x0,y0,x1,y1)
CFG={
 'south-east':dict(B=(120.5,19.5),bun=(10.5,10.0),head=(130.5,43,19.5,23),box=(92,0,150,40)),
 'east':      dict(B=(117.0,24.0),bun=(10.0,10.5),head=(134,46,20,22.5),box=(100,0,135,42)),
 'north-east':dict(B=(115.0,20.0),bun=(10.5,10.0),head=(129.5,43,20.5,23),box=(90,0,150,40)),
 'north-west':dict(B=(136.0,21.0),bun=(10.5,10.0),head=(124.5,43,20,23),box=(100,0,160,40)),
 'west':      dict(B=(139.5,25.0),bun=(10.0,10.5),head=(121.5,46,20.5,22.5),box=(115,0,160,42)),
 'south-west':dict(B=(133.5,20.0),bun=(10.5,10.0),head=(122.5,43,19.5,23),box=(100,0,160,40)),
}
def inside(x,y,e): cx,cy,rx,ry=e; return ((x+0.5-cx)/rx)**2+((y+0.5-cy)/ry)**2<=1.0
def sil(cfg):
    bx,by=cfg['B']; rx,ry=cfg['bun']
    es=[(bx,by,rx,ry),cfg['head']]+cfg.get('extra',[])
    return lambda x,y: any(inside(x,y,e) for e in es)
PENCIL_CLS='YPUOorswWgd?'
def erase(im,cfg):
    px=im.load(); s=sil(cfg); x0,y0,x1,y1=cfg['box']
    pen=set((x,y) for y in range(y0,y1+1) for x in range(x0,x1+1) if cls(px[x,y]) in PENCIL_CLS and (x,y) not in cfg.get('keep',set()))
    # grow over dark pixels sandwiched inside the pencil (graphite tips, outline) outside the silhouette
    edge=set()
    for (x,y) in pen:
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                q=(x+dx,y+dy)
                if q not in pen and px[q][3] and not s(*q) and x0<=q[0]<=x1 and y0<=q[1]<=y1: edge.add(q)
    # second ring: outline pixels touching only erased stuff/transparency
    for (x,y) in pen|edge:
        px[x,y]=C['K'] if s(x,y) else T
    # enforce the hair silhouette around the bun: anything opaque left outside the ellipses near the bun goes
    bx,by=cfg['B']; rr=cfg.get('trim_r',26)
    for y in range(y0,min(y1,int(by+cfg['bun'][1]+cfg.get('trim_below',10)))+1):
        for x in range(x0,x1+1):
            if px[x,y][3] and not s(x,y) and math.hypot(x+0.5-bx,y+0.5-by)<=rr and (x,y) not in cfg.get('keep',set()): px[x,y]=T
    drop_islands(im)
def drop_islands(im):
    """delete opaque connected components other than the largest (stray specks left by erased pencil tips)"""
    px=im.load(); Wd,Hd=im.size; seen={}; comps=[]
    for y in range(Hd):
        for x in range(Wd):
            if px[x,y][3] and (x,y) not in seen:
                st=[(x,y)]; seen[(x,y)]=len(comps); comp=[(x,y)]
                while st:
                    cx,cy=st.pop()
                    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                        q=(cx+dx,cy+dy)
                        if 0<=q[0]<Wd and 0<=q[1]<Hd and px[q][3] and q not in seen:
                            seen[q]=len(comps); st.append(q); comp.append(q)
                comps.append(comp)
    comps.sort(key=len)
    for comp in comps[:-1]:
        for q in comp: px[q]=T
def vpencil(im, top, bottom, capcol, mode):
    """steep (foreshortened) pencil for the side views, hand-pixelled: 4 px wide body, rounded eraser, 2-row ferrule.
    top=(cx,y) cap end, bottom=(cx,y) where it stops (bun centre for the far one, bun entry for the near one)"""
    px=im.load(); lo={'P':'p','U':'u'}[capcol]
    (tx,ty),(bx,by)=top,bottom; y0=int(round(ty)); y1=int(round(by))
    rows=[]
    for y in range(y0,y1+1):
        f=(y-ty)/max(1e-6,(by-ty)); cx=tx+f*(bx-tx); xl=int(round(cx-2)); r=y-y0
        if r<=3: cols=[capcol,capcol,capcol if r<2 else lo,lo]
        elif r==4: cols=['W','g','g','D']
        elif r==5: cols=['w','g','d','D']
        else: cols=['Z','Y','Y','y']
        rows.append((y,xl,cols))
    def put(x,y,c):
        if mode=='behind' and px[x,y][3]!=0: return False
        px[x,y]=C[c]; return True
    drawn=set()
    for y,xl,cols in rows:
        for i,c in enumerate(cols):
            if c and put(xl+i,y,c): drawn.add((xl+i,y))
    for (x,y) in list(drawn):
        for ax,ay in ((1,0),(-1,0),(0,-1)):
            q=(x+ax,y+ay)
            if q not in drawn:
                if px[q][3]==0 or mode=='front': px[q]=C['K']
def draw(im,name,cfg):
    th=math.radians(ANG[name]); bx,by=cfg['B']
    order=[]
    for col,(X,Z) in (('P',(-A,F)),('U',(A,-F))):
        sx=X*math.cos(th)+Z*math.sin(th); depth=Z*math.cos(th)-X*math.sin(th)
        order.append((depth,col,sx))
    for depth,col,sx in sorted(order):          # far one first
        cap=(bx+sx,by-H); L3=math.sqrt(A*A+H*H+F*F); Lp=math.hypot(sx,H); k=Lp/L3
        near=depth>4; f=1-R/L3
        base=(cap[0]+f*(bx-cap[0]),cap[1]+f*(by-cap[1])) if near else (bx,by)
        if abs(sx)<8:
            vpencil(im,cap,base,col,'front' if near else 'behind')
        else:
            pencil(im,cap,base,col,mode='front' if near else 'behind',capL=4.0,ferL=max(2.2,3.0*k))
def fix(im,name):
    cfg=CFG[name]
    erase(im,cfg)
    for f in cfg.get('post',[]): f(im)
    draw(im,name,cfg)
if __name__=='__main__':
    # debug: python pencils.py <dir_of_generated> <out_png>  -> 6x overlay of the ellipses + result
    from PIL import ImageDraw
    src,out=sys.argv[1:3]; cells=[]
    for name,cfg in CFG.items():
        im=load(f'{src}/{name}.png'); x0,y0,x1,y1=cfg['box']; x0,y0,x1,y1=x0-4,0,x1+4,max(y1,60)
        a=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*9,(y1-y0)*9),Image.NEAREST)
        bg=Image.new('RGBA',a.size,(70,72,84,255)); bg.alpha_composite(a); d=ImageDraw.Draw(bg)
        bx,by=cfg['B']; rx,ry=cfg['bun']
        for (cx,cy,ex,ey) in [(bx,by,rx,ry),cfg['head']]+cfg.get('extra',[]):
            d.ellipse([(cx-ex-x0)*9,(cy-ey-y0)*9,(cx+ex-x0)*9,(cy+ey-y0)*9],outline=(0,255,0,255))
        im2=im.copy(); fix(im2,name)
        b=im2.crop((x0,y0,x1,y1)).resize(((x1-x0)*9,(y1-y0)*9),Image.NEAREST)
        bg2=Image.new('RGBA',b.size,(70,72,84,255)); bg2.alpha_composite(b)
        c=Image.new('RGBA',(bg.size[0]*2+6,bg.size[1]),(0,0,0,255)); c.paste(bg,(0,0)); c.paste(bg2,(bg.size[0]+6,0)); cells.append(c)
    for i,name in enumerate(CFG): cells[i].save(out.replace('.png',f'_{name}.png'))
