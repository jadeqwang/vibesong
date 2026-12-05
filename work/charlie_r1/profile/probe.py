"""Measure leading skin outlines under the lip using the frozen release cameras and actual Body triangles."""
from pathlib import Path
import sys,json
import numpy as np
import cv2
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'hair'))
from score import project,render
ref=root.parents[1]/'assets/concepts/charlie_turn_r1'
d=np.load(root/'profile/o510_actual.npz')
v=d['Body/V']
tri=d['Body/tri']
mid=v[tri].mean(1);tri=tri[(abs(mid[:,0])<.105)&(mid[:,1]>1.24)]
shots=json.loads((root/'build/o510_shots.json').read_text())
def side(s): return -1 if s['name'].endswith('_r') else 1
def leads(mask,sg):
    rows=np.arange(1024)
    # All row indexes are kept in the original image frame.
    return np.column_stack((np.argmax(mask,1) if sg==1 else 1023-np.argmax(mask[:,::-1],1), rows))
def samples(s,V):
    p=project(s,V)
    depth,idx,b=render(p,tri)
    im=cv2.imread(str(ref/(s['name']+'.png')))
    # Known grey surround. Restrict to warm skin or dark outlines before extracting the leading edge.
    bgr=im.astype('int16');mask=((bgr[:,:,2]-bgr[:,:,0])>18)|(bgr.max(2)<138)
    r=leads(mask,side(s));m=leads(idx>=0,side(s))
    return r,m,idx,b,im
def contour(mask,s):
    lines,_=cv2.findContours(mask.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    pts=max(lines,key=len)[:,0,:];xx,yy=pts.T
    return pts[(yy>=552)&(yy<=750)&((xx<524) if side(s)==1 else (xx>510))]
def curves(s,V):
    r,m,idx,b,im=samples(s,V);im16=im.astype(np.int16);refmask=(im16[:,:,2]-im16[:,:,0]>18)|(im16.max(2)<138)
    return contour(refmask,s),contour(idx>=0,s),idx,b,im
def diagnostic(tag,V):
    from scipy.ndimage import median_filter
    panels=[];out={}
    for s in shots[3:5]:
        r,m,idx,b,im=samples(s,V);sg=side(s);name=s['name']
        rc,mc,*_=curves(s,V);outline=mc;target=rc
        
        dist,k=cKDTree(target).query(outline);back=cKDTree(outline).query(rc)[0]
        out[name]={'symmetric_mean_px':round(float((dist.mean()+back.mean())*.5),3),'median_px':round(float(np.median(dist)),3),'p90_px':round(float(np.percentile(dist,90)),3)}
        im[rc[:,1],rc[:,0]]=[0,155,255]
        im[mc[:,1],mc[:,0]]=[255,210,0]
        for lateral,col in [(0,(215,90,180)),(.032*sg,(80,200,130))]:
            edges=np.unique(np.sort(tri[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
            a,c=V[edges[:,0]],V[edges[:,1]];sel=((a[:,0]-lateral)*(c[:,0]-lateral)<0)
            a,c=a[sel],c[sel];pts=a+(c-a)*((lateral-a[:,0])/(c[:,0]-a[:,0]))[:,None]
            pix=project(s,pts[(pts[:,1]>1.30)&(pts[:,1]<1.43)])
            for x,y in pix[:,:2].astype(int):cv2.circle(im,(x,y),1,col,-1)
        panels.append(im[460:800,150:830])
        if tag=='baseline':
            for y in range(560,751,20):
                x=m[y,0];j=idx[y,x];bc=b[y,x];point=(np.r_[1-bc.sum(),bc][:,None]*V[tri[j]]).sum(0)
                print(name,y,x,r[y,0],point.round(3))
    cv2.imwrite(str(root/f'profile/{tag}_overlay.jpg'),np.hstack(panels))
    (root/f'profile/{tag}_outline.json').write_text(json.dumps(out,indent=1));print(tag,out)
if __name__=='__main__':diagnostic('baseline',v)
