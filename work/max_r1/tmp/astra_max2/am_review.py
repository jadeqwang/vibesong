"""Produce the fixed-registration review sheet and anonymous, reversed-order comparisons."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from am_standing import registered,art
from ab_sheet import tile
import numpy as np
R=Image.Resampling.LANCZOS
ROOT=Path('.');oldstand=Path('../astra_hair/audit/ah10c/basebody')
artg=Image.open('../../../../assets/concepts/max_turn_r1/body_guitar.png').convert('RGB')
oldg=Path('../astra_guitar/audit/out/ag14/ag14_match')
bg='#f6f5f0';ink='#263434';second='#526664';rule='#b7c4bd'
def font(n,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def txt(d,xy,s,n=22,b=False,c=ink):d.text(xy,s,font=font(n,b),fill=c,anchor='lm')
def sim(im,w,h):return im.resize((w,h),R)
def standing(folder):
 out={}
 for v,d,im,m,_ in registered(folder):
  x=dict(front=237,q34=585,side=904,back=1275)[v];out[v]=(tile(art,d,x),tile(im,m,x))
 return out
def guitar(folder,kind):
 out={}
 for v,x,n,n2 in [('Front',240,'body_guitar_y+000','mt_front'),('Three-quarter',830,'body_guitar_y-016','mt_m16')]:
  if kind=='full':
   ref=artg.crop((x,15,x+530,1000));im=Image.open(folder/(n+'.png')).convert('RGB')
   scale=1024/1.85;ht=1.7014*scale;top=512-(1.66935-.86)*scale;y=int(top-23/939*ht);h=int(985/939*ht);w=int(530/939*ht)
   left=384-int(w*.38)
   if v!='Front':
    # Freeze the horizontal framing on the old camera plate.
    a=np.asarray(Image.open(oldg/(n+'.png'))).astype(int);mask=np.max(abs(a-a[5,5]),2)>18
    left=max(left,np.where(mask[150:760].any(0))[0].max()+round(.038*w)-w)
   im=im.crop((left,y,left+w,y+h));out[v]=ref,sim(im,530,985)
  else:
   a=265 if v=='Front' else 850
   out[v]=artg.crop((a,150,a+500,620)),sim(Image.open(folder/(n2+'.png')),500,470)
 return out
def eyepair(eye):
 out={}
 for view,box,modelbox,n in [('Front',(407,127,483,157),(195,145,510,245),'eye_0_0'),('Three-quarter',(1018,133,1086,160),(243,152,491,250),'eye_-16_0')]:
  out[view]=(artg.crop(box),Image.open(eye/(n+'.png')).crop(modelbox))
 return out
def sheet_base(st,g):
 s=standing(Path('audit')/st/'basebody');G=guitar(Path('audit')/g/'match','full');T=guitar(Path('audit')/g/'match','torso');w=2176;panel=Image.new('RGB',(w,2040),bg);d=ImageDraw.Draw(panel)
 txt(d,(32,54),'Max  /  Turnaround and guitar hold',44,True)
 txt(d,(32,102),f'Approved drawing and model in each pair   ·   {st} standing   /   {g} playing',22,c=second)
 names=['Front','Three-quarter','Profile','Back']
 for i,(v,ims) in enumerate(s.items()):
  x=32+i*533;txt(d,(x,163),names[i],25,True)
  for j,im in enumerate(ims):
   xx=x+j*258;txt(d,(xx,204),'Drawing' if j==0 else st,18,c=second);panel.paste(sim(im,253,561),(xx,229))
 d.line((32,822,w-32,822),fill=rule,width=2)
 for i,v in enumerate(G):
  x=32+i*1066;txt(d,(x,865),'Guitar  /  '+v,30,True)
  for j in range(2):
   xx=x+j*519;txt(d,(xx,908),'Drawing' if j==0 else g,20,c=second)
   im=G[v][j];panel.paste(sim(im,310,576),(xx+93,938))
   panel.paste(sim(T[v][j],492,462),(xx,1534))
 return panel

def sheet(st,g):
 panel=sheet_base(st,g);w=panel.width;E=eyepair(Path('audit')/g/'eyes')
 # Extend the page for the two native eye comparisons with identical aspect ratios.
 full=Image.new('RGB',(w,2340),bg);full.paste(panel);d=ImageDraw.Draw(full)
 d.line((32,2030,w-32,2030),fill=rule,width=2)
 for i,v in enumerate(E):
  x=32+i*1066;txt(d,(x,2078),v+'  /  Eyes',27,True)
  for j,im in enumerate(E[v]):
   xx=x+j*519;txt(d,(xx,2120),'Drawing' if j==0 else g,18,c=second)
   full.paste(ImageOps.contain(im,(490,182),R),(xx,2146))
 full.save('am_jade_sheet.jpg',quality=94,subsampling=0,optimize=True)
def pack(st,g):
 s0,sg=standing(oldstand),standing(Path('audit')/st/'basebody')
 f0,f1=[guitar(p,'full') for p in (oldg,Path('audit')/g/'match')]
 t0,t1=[guitar(p,'torso') for p in (oldg,Path('audit')/g/'match')]
 e0,e1=[eyepair(p) for p in (Path('audit/ag14eyes'),Path('audit')/g/'eyes')]
 def stack(pics,w):
  tiles=[sim(i,w,round(i.height*w/i.width)) for i in pics];out=Image.new('RGB',(w,sum(a.height+7 for a in tiles)),bg);y=0
  for a in tiles:out.paste(a,(0,y));y+=a.height+7
  return out
 def bodycard(i):
  return stack([i, i.crop((73,178,367,355))],340)
 def guitarcard(f,t,e):
  top=sim(f,225,418);p=Image.new('RGB',(440,418),bg);p.paste(top,(108,0));return stack([p,t,ImageOps.fit(e,(440,164),method=R)],440)
 groups={}
 for v in sg:groups['standing_'+v]=[bodycard(i) for i in [sg[v][0],s0[v][1],sg[v][1]]]
 for v in f1:
  groups['playing_'+v]=[guitarcard(f,t,e) for f,t,e in zip([f1[v][0],f0[v][1],f1[v][1]],[t1[v][0],t0[v][1],t1[v][1]],[e1[v][0],e0[v][1],e1[v][1]])]
 key={}
 for deck,rev,ctrl in [('flint',False,False),('willow',True,False),('aspen',True,True)]:
  dest=Path('blind')/deck;dest.mkdir(parents=True,exist_ok=True);key[deck]={}
  tests=list(groups.items())
  tests.insert(2,('standing_second',groups['standing_front']))
  tests.insert(6,('playing_second',groups['playing_Front']))
  for k,(v,(ref,before,after)) in enumerate(tests):
   flip=rev^(k%2==1);a,b=(after,before) if flip else (before,after)
   identical=ctrl or v.endswith('_second')
   if identical:a=b=after
   w,h=ref.size;img=Image.new('RGB',(3*w+32,h+65),bg);pen=ImageDraw.Draw(img)
   for l,(s,p) in enumerate([('A',a),('Drawing',ref),('B',b)]):
    x=8+l*(w+8);txt(pen,(x,28),s,22,True);img.paste(p,(x,52))
   fn=f'plate_{k+1:02d}.png';img.save(dest/fn);key[deck][fn]=['new','new'] if identical else (['new','before'] if flip else ['before','new'])
 Path('audit/am_key.json').write_text(json.dumps(key,indent=1))
if __name__=='__main__':{'sheet':sheet,'pack':pack}[sys.argv[1]](*sys.argv[2:])
