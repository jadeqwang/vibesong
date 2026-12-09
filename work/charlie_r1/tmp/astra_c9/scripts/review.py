"""Make lossless balanced reading trials and the final drawing / fixed-pose sheet."""
from measure import *
from PIL import Image, ImageDraw, ImageFont
import random, hashlib
ROOT=HERE
import os
out=HERE/os.environ.get('C9_RENDER','r_final')
JUDGE=os.environ.get('C9_PACK','judging')
TURN=os.environ.get('C9_TURN','r_turn')
blue=(25,100,209);pink=(216,44,107)
def rgb(im):return Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB))
def font(size,b=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',size)
def sized(im,h):
    return im.resize((round(h*im.width/im.height),h),Image.Resampling.LANCZOS)
def reference_img(i):
    a,b=crops[i];return rgb(draw[:,a:b])
def panel(rd,i):return rgb(pixels(rd,i))
def pack():
    key={};trials=[(i,k) for i in range(4) for k in ['figure','legs']]+[(0,'figure'),(3,'legs')]
    orders=[list(range(10)),list(range(10))]
    for j,k in enumerate(orders):random.Random(int(os.environ.get('C9_SEED',92309))+j).shuffle(k)
    for j,k in enumerate(orders):
        d=HERE/JUDGE/['packet_1','packet_2'][j];d.mkdir(exist_ok=True,parents=True);rows=[]
        for pos,idx in enumerate(k,1):
            i,sc=trials[idx];old=panel(C7/'body/r_oc75',i);new=panel(out,i);r=reference_img(i)
            if idx>=8:
                old=new if idx==8 else old;new=old
            swap=(idx in [1,2,4,7,8]) ^ bool(j)
            imgs=[new,r,old] if swap else [old,r,new]
            if sc=='legs':
                # A native-pixel knee-to-sole crop, 1.45× with identical sampling.
                imgs=[im.crop((0,585,im.width,970)) for im in imgs]
            imgs=[sized(im,560 if sc=='legs' else 480) for im in imgs]
            w,h=imgs[0].size;cn=Image.new('RGB',(3*w+8,h+30),'white');dc=ImageDraw.Draw(cn)
            for c,(im,title) in enumerate(zip(imgs,['A','Drawing','B'])):
                xx=c*(w+4);cn.paste(im,(xx,30));dc.text((xx+w/2,4),title,font=font(16,True),fill='#233044',anchor='mt')
            path=d/f'{pos:02d}.png';cn.save(path)
            left=cn.crop((0,30,w,h+30)).tobytes();right=cn.crop((2*(w+4),30,2*(w+4)+w,h+30)).tobytes()
            assert (left==right)==(idx>=8)
            rows.append(dict(trial=pos,view=NAMES[i],scale=sc,control=idx>=8,ac9='A' if swap else 'B',panel_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        key[d.name]=rows
    (HERE/JUDGE/'key.json').write_text(json.dumps(key,indent=1)+'\n')
def outline(i):
    a,b=crops[i];r=ref[i];im=draw[:,a:b];gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);o=np.stack([gray]*3,2)
    o=(.31*o+181).astype('uint8')
    model=pixels(out,i);bg=np.median(model[:20].reshape(-1,3),0);m=np.max(abs(model.astype(float)-bg),2)>12
    for mm,col in [(r>0,blue),(m,pink)]:
        co,_=cv2.findContours(mm.astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);cv2.drawContours(o,co,-1,col[::-1],3,lineType=cv2.LINE_AA)
    return rgb(o)
def sheet():
    W=2100;cn=Image.new('RGB',(W,1540),'#faf9f6');d=ImageDraw.Draw(cn)
    def txt(x,y,t,n=22,weight=False,color='#17232c'):d.text((x,y),t,font=font(n,weight),fill=color)
    txt(36,18,'Charlie  /  Standing body',42,True);txt(38,78,'Drawing  ·  ac9  ·  silhouette overlay',23)
    txt(1150,77,'Drawing outline',21,True,'#1964d1');txt(1370,77,'Model outline',21,True,'#d82c6b')
    for i,n in enumerate(NAMES):
        xx=35+i*514;txt(xx,130,n,22,True)
        ims=[reference_img(i),panel(out,i),outline(i)]
        for j,im in enumerate(ims):
            # Each column shares a fixed-pixel registration; only crop uniform side margins.
            a,b=crops[i];m=ref[i];ys,xs=np.where(m)
            l=max(0,int(xs.min()-14));rr=min(im.width,int(xs.max()+15));im=im.crop((l,38,rr,970));im=sized(im,460)
            cn.paste(im,(xx+j*168+(164-im.width)//2,173))
    d.line((35,658,W-35,658),fill='#c4cbd0',width=2)
    txt(35,685,'One standing pose  /  45° camera steps',31,True)
    txt(36,738,'Drawing at left. All eight renders use the same arms, hips, knees, and feet, with one camera height and scale.',21)
    stand=[reference_img(0)]+[rgb(cv2.imread(str(HERE/TURN/f'ac9x_turn_{i}.png'))) for i in range(8)]
    for j,im in enumerate(stand):
        im=sized(im.crop((0,35,im.width,975)),465);x=35+j*227+(217-im.width)//2;cn.paste(im,(x,795));txt(35+j*227+37,1268,'Drawing' if j==0 else str((j-1)*45)+'°',19,True)
    txt(36,1333,'Ground contact',23,True)
    for i in range(4):
        a,b=crops[i];ims=[reference_img(i),panel(out,i)]
        for j,im in enumerate(ims):
            im=sized(im.crop((0,841,im.width,965)),96);cx=35+i*513+j*246
            # Centre both feet in a fixed-width native-scale pair.
            if im.width>245:
                off=(im.width-245)//2;im=im.crop((off,0,off+245,im.height))
            cn.paste(im,(cx+(245-im.width)//2,1380))
    cn.save(HERE/'ac_jade_sheet.jpg',quality=94,subsampling=0)
if __name__=='__main__':{'pack':pack,'sheet':sheet}[sys.argv[1]]()
