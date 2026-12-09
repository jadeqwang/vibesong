"""Build the four-camera drawing, head detail and outline comparison."""
import sys,cv2
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT.parent/'opus_c5/head/scripts')]
from oc5_headmeas import classify
from ac_measure import cam,masks

def font(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def sheet(tag):
    w,h=2268,1536
    canvas=Image.new('RGB',(w,h),'#faf9f6');pen=ImageDraw.Draw(canvas)
    pen.text((34,20),'Charlie  /  Head round C8',font=font(43,True),fill='#202929')
    pen.text((36,82),'Drawing at left and final c8 trial at right. Same camera and scale in each pair.',font=font(23),fill='#455452')
    pen.text((36,119),'Review build held at the brow and below-collar pixel gates',font=font(21,True),fill='#8c422d')
    target=cv2.imread('../../../../assets/concepts/charlie_turn_r1/body_turn.png')
    boxes=[(118,51,285,222),(90,52,260,224),(27,50,205,227),(109,50,284,226)]
    for i,name in enumerate(['Front','Three-quarter','Profile','Back']):
        a,b=cam[i]['crop'];ref=target[:,a:b]
        model=cv2.imread(f'r_{tag}/xcc_body_p{i}.png')
        x=30+i*558
        pen.text((x+4,170),name,font=font(29,True),fill='#202929')
        pen.text((x+4,216),'DRAWING',font=font(16,True),fill='#526761')
        pen.text((x+280,216),'C8',font=font(16,True),fill='#526761')
        def paste(im,xx,y,ww,hh):
            im=Image.fromarray(im[:,:,::-1]);im.thumbnail((ww,hh),Image.Resampling.LANCZOS)
            canvas.paste(im,(xx+(ww-im.width)//2,y+(hh-im.height)//2))
        left,top,right,bottom=boxes[i]
        def detail(img):
            return img[top:bottom,left:right]
        for j,img in enumerate([ref,model]):
            paste(img,x+j*275,245,269,620)
            d=detail(img);d=cv2.resize(d,(264,round(264*d.shape[0]/d.shape[1])),interpolation=cv2.INTER_CUBIC)
            paste(d,x+j*275,912,270,274)
        ids_ref=masks(i);ids_new=masks(i,f'r_{tag}id')
        _,_,rr,_,_=classify(ref,ids_ref);_,_,mm,_,_=classify(model,ids_new)
        render=detail(model)
        vis=cv2.resize(render,(round(render.shape[1]*1.6),round(render.shape[0]*1.6)),interpolation=cv2.INTER_CUBIC)
        vis=np.uint8(.34*vis+.66*246)
        for mask,color in [(rr,(76,130,20)),(mm,(45,54,190))]:
            m=cv2.resize(detail(mask.astype('uint8')),(vis.shape[1],vis.shape[0]),interpolation=cv2.INTER_NEAREST)
            cs=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]
            cv2.drawContours(vis,cs,-1,color,2,cv2.LINE_AA)
        paste(vis,x+5,1248,530,265)
        if i:pen.line((x-8,172,x-8,1515),fill='#d5dcd8',width=1)
    for y,title in [(871,'Head details'),(1206,'Head outlines     Green  /  drawing       Red  /  C8')]:
        pen.rectangle((0,y-3,w,y+31),fill='#e5ebe5')
        pen.text((36,y),title,font=font(22,True),fill='#253431')
    canvas.save('ac_jade_sheet.jpg',quality=94,subsampling=0)
if __name__=='__main__':sheet(sys.argv[1])
