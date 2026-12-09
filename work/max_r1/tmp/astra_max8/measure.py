"""Measure the projected aperture, dark iris chord and lid line on matched native frames."""
import os
from pathlib import Path
import json,cv2,numpy as np
from PIL import Image,ImageDraw
from sources import ref,base
from regions import VIEWS
# Each reference trace lists the meeting points of the lids, the highest and
# lowest painted margins, side-limbus seeds, and the upper-lid sample on sclera.
traces={
 'front': [
 [(390,400),(464,414),(427,380),(431,420),(412,402),(450,402),(403,388)],
 [(555,414),(632,400),(590,380),(590,420),(572,402),(610,402),(620,389)]],
 'high_front':[
 [(389,565),(468,591),(394,561),(435,599),(412,580),(455,580),(399,563)],
 [(566,591),(650,565),(641,561),(605,599),(581,580),(624,580),(635,563)]],
 'q34_l':[
 [(338,395),(396,415),(358,377),(369,421),(351,400),(386,400),(343,385)],
 [(483,413),(565,395),(518,375),(520,420),(498,400),(538,400),(548,383)]],
 'q34_r':[
 [(504,395),(583,411),(552,375),(548,418),(536,399),(573,399),(521,387)],
 [(667,410),(727,391),(707,375),(700,416),(686,398),(717,398),(679,386)]],
 'profile_l':[
 [(357,382),(410,395),(361,373),(371,425),(360,403),(377,403),(392,385)]],
 'profile_r':[
 [(631,402),(675,385),(673,382),(669,425),(653,406),(673,406),(646,394)]]}
def gray(root,view):
    return cv2.imread(str(root/f'head_{view}.png'),cv2.IMREAD_GRAYSCALE)
def track(p,a,b):
    p=np.asarray(p,dtype='f4').reshape(-1,1,2)
    if np.array_equal(a,b):return p[:,0]
    pts=[]
    for x,y in p[:,0]:
        center=np.rint([x,y]).astype(int);cx,cy=center
        patch=a[cy-7:cy+8,cx-7:cx+8]
        area=b[cy-17:cy+18,cx-17:cx+18]
        score=cv2.matchTemplate(area,patch,cv2.TM_CCOEFF_NORMED)
        yy,xx=np.mgrid[-10:11,-10:11]
        score-=.00065*(xx**2+yy**2)
        iy,ix=np.unravel_index(score.argmax(),score.shape)
        def offset(t):
            curvature=t[0]+t[2]-2*t[1]
            return np.clip(.5*(t[0]-t[2])/curvature,-.5,.5) if curvature<-.00001 else 0
        dx=offset(score[iy,ix-1:ix+2]) if 0<ix<20 else 0
        dy=offset(score[iy-1:iy+2,ix]) if 0<iy<20 else 0
        pts.append([x+ix-10+dx,y+iy-10+dy])
    return np.array(pts)
def rem(im,x,y):
    return cv2.remap(im.astype('f4'),np.asarray(x,'f4').reshape(1,-1),np.asarray(y,'f4').reshape(1,-1),cv2.INTER_LINEAR).ravel()
def chord(im,edges):
    y=edges[:,1].mean();x=np.arange(edges[0,0]-5,edges[1,0]+5,.05)
    dark=rem(im,x,np.full(len(x),y))<95
    runs=np.split(np.flatnonzero(dark),np.where(np.diff(np.flatnonzero(dark))>1)[0]+1)
    center=edges[:,0].mean();r=min((r for r in runs if len(r)),key=lambda v:abs(x[v].mean()-center))
    return x[r[0]],x[r[-1]],y
def line(im,p):
    x,y=p;ys=np.arange(y-8,y+9,.05);val=rem(im,np.full(len(ys),x),ys)
    threshold=(max(val[0],val[-1])+val.min())/2
    dark=np.flatnonzero(val<threshold)
    groups=np.split(dark,np.where(np.diff(dark)>1)[0]+1)
    rr=max(groups,key=len)
    return ys[rr[-1]]-ys[rr[0]]
def main():
    results={};gallery=[]
    for v in VIEWS:
        src=gray(ref,v)
        lm=np.load(f'../../metric/ref/head_{v}_mp.npy')
        # Match the nose bridge below the eye row once on the base. The facial
        # axis is held fixed for the edited model because the nose is identical.
        shifts=track([lm[6,:2]],src,gray(base,v))[0]-lm[6,:2]
        axis=lm[168,:2]
        for version,folder in [('drawing',ref),('before',base),('after',Path('audit')/os.getenv('AM8_REVIEW_TAG','am80')/'scored')]:
            im=gray(folder,v);rgb=Image.open(folder/f'head_{v}.png').convert('RGB');d=ImageDraw.Draw(rgb)
            mid=axis if version=='drawing' else axis+shifts
            rows=[]
            for trace in traces[v]:
                p=track(trace,src,im);left,right,top,bot=p[:4]
                xc=(left[0]+right[0])/2;yc=(top[1]+bot[1])/2
                lo,hi,iy=chord(im,p[4:6]);width=right[0]-left[0];ht=bot[1]-top[1]
                # Trace the visible iris height through its chord midpoint. Interior
                # catchlights may break the run. Both extremes remain on the pigment.
                column=(lo+hi)/2
                strip=np.arange(top[1]-4,bot[1]+5,.05)
                dark=strip[rem(im,np.full(len(strip),column),strip)<95]
                iris_height=dark[-1]-dark[0]
                iris_y=(dark[-1]+dark[0])/2
                values=[width,ht,ht/width*100,right[1]-left[1],hi-lo,iris_height,((lo+hi)/2-left[0])/width*100,iris_y-yc,line(im,p[6]),yc,abs(xc-mid[0])]
                keys='width height aperture_pct corner_slope iris_width iris_height iris_x_pct iris_y_from_center lid_thickness center_row midline_distance'.split()
                rows.append({k:round(float(t),2) for k,t in zip(keys,values)})
                for x,y in p[:4]:d.ellipse((x-1.5,y-1.5,x+1.5,y+1.5),fill='#35e6a0')
                d.line((lo,iy,hi,iy),fill='#f08366');x,y=p[6];d.line((x,y-4,x,y+4),fill='#58aaff')
            results.setdefault(v,{})[version]=rows
            pts=np.asarray(traces[v]).reshape(-1,2);x,y=pts.min(0)-[26,19];X,Y=pts.max(0)+[26,19];gallery.append(rgb.crop((x,y,X,Y)))
    Path('audit/measures.json').write_text(json.dumps(results,indent=1))
    out=Image.new('RGB',(3*336,6*99),'#333333')
    for i,im in enumerate(gallery):out.paste(im,(i%3*336,i//3*99))
    out.save('audit/landmarks.png')
if __name__=='__main__':main()
