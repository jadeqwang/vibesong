"""Repeat round-two stations and measure the front opening, line and stance on native images."""
import json,sys
from pathlib import Path
import numpy as np
from PIL import Image
from am_measures import body,artseams
from am_review import guitar,artg
from am_posed_caps import measure,cap_width
from am49_optics import sample
from am_standing import registered
from am_caps import capmask
from ab_build import GLB
old=Path('../astra_max2/audit')
def rgb(im):return np.asarray(im.convert('RGB'),dtype=float)
def fingerboard_eyes(im,art):
    coords=[[(1030,148),(1049,149)],[(1067,149),(1080,146)]] if art else [[(266,194),(342,204)],[(425,211),(482,184)]]
    out=[]
    for p,q in coords:
        t=np.linspace(.08,.92,1201);xy=p+t[:,None]*np.subtract(q,p)
        dark=sample(rgb(im),xy[:,0],xy[:,1]).max(1)<90
        out.append(round(float(t[dark].mean()*100),1))
    return out
def open_height(im,art):
    # Width-normalised vertical sclera crossing, about 25% from the left canthus.
    # The same brightness and red-blue bounds apply to the drawing and both models.
    a=rgb(im);res=[]
    for x,y0,y1,span in ([(423,138,146,22),(462,134,141,19)] if art else [(235*4,178*4,225*4,98*4),(424*4,185*4,225*4,78*4)]):
        y=np.linspace(y0,y1,(y1-y0)*100+1);c=sample(a,x+np.zeros_like(y),y)
        hit=(c[:,0]>160)&(c[:,0]-c[:,2]<60)
        res.append(round(float(hit.sum()*.01/span*100),1))
    return res
def line(im):
    # Luminance trough depth relative to skin 2.5 px on either side, native 4x camera.
    a=rgb(im)@np.array([.2126,.7152,.0722]);depths=[]
    for y in range(181*4,198*4):
        x=np.interp(y/4,[180,190,201],[492.5,491.1,489.25])*4
        i=int(round(x));center=a[y,i-3:i+4].min()
        side=(np.median(a[y,i-13:i-8])+np.median(a[y,i+8:i+13]))/2
        depths.append(side-center)
    return dict(median_trough_luma=round(float(np.median(depths)),2),rows_over_10=int((np.asarray(depths)>10).sum()),tested_rows=len(depths))
def stance(im):
    a=rgb(im)[870];denim=(a[:,2]>a[:,0]+7)&(a[:,0]<170)
    runs=np.flatnonzero(np.diff(np.r_[False,denim,False])).reshape(-1,2)
    seg=runs[np.diff(runs).ravel()>30];assert len(seg)==2
    return round(float(np.diff(seg.mean(1))[0]),1)
def get(tag):
    model=Path('build')/(tag+'.glb');folder=Path('audit')/tag
    if tag in ['am31','am49']:folder=old/tag;model=old.parent/'build'/(tag+'.glb')
    out={}
    if (folder/'basebody').exists():
        from am_standing import roof
        g=GLB(model)
        for v,d,_,m,reg in registered(folder/'basebody'):
            s=capmask(g,v,reg)[290];ends=np.where(np.diff(np.r_[0,s,0]))[0].reshape(-1,2)
            out[v]=dict(cap=[int(b-a) for a,b in ends],span=[roof(m,v,d)[k] for k in ('span282','span300')])
    if (folder/'match/mt_front.png').exists():
        shots=json.loads((old/'am49_match.json').read_text())
        posepath=Path(f'build/{tag}_pose.json')
        pose=json.loads((posepath if posepath.exists() else old.parent/'build/am49_pose.json').read_text())['pose']
        for i,(v,(ref,m)) in enumerate(guitar(folder/'match','torso').items()):
            r=measure(m,v,False);p=cap_width(model,pose,shots[i],r['rows'][1]);out[v]=dict(cap=p[1]-p[0]+1,span=r['span'])
        out['stance']={v:stance(m) for v,(_,m) in guitar(folder/'match','full').items()}
    if (folder/'detail/eye_0_4x.png').exists():
        im=Image.open(folder/'detail/eye_0_4x.png');out['front_sclera_height_pct']=open_height(im,False);out['temporal_line_contrast']=line(im)
    if (folder/'eyes/eye_-16_0.png').exists():
        out['quarter_iris_pct']=fingerboard_eyes(Image.open(folder/'eyes/eye_-16_0.png'),False)
    return out
if __name__=='__main__':
    art=dict(front_sclera_height_pct=open_height(artg,True),quarter_iris_pct=fingerboard_eyes(artg,True),stance={v:stance(r) for v,(r,_) in guitar(old/'am49/match','full').items()})
    a=rgb(artg)@np.array([.2126,.7152,.0722]);trough=(a[134:140,478]+a[134:140,480])/2-a[134:140,479]
    art['temporal_line_contrast']=dict(median_trough_luma=round(float(np.median(trough)),2),rows_over_10=int((trough>10).sum()),tested_rows=len(trough))
    # The original drawing traces and registrations define the protected stations.
    ref=json.loads((old/'am_measurements.json').read_text())['standing']
    for v,entry in ref.items():
        d=entry['drawing'];art[v]=dict(cap=d['cap_widths290_px'],span=[d['span282'],d['span300']])
    for v,entry in json.loads((old/'am_posed_shoulders.json').read_text()).items():
        d=entry['drawing'];art[v]=dict(cap=d['pick_cap_width_px'],span=d['span'])
    result=dict(drawing=art,**{t:get(t) for t in sys.argv[1:]})
    Path('audit/measurements.json').write_text(json.dumps(result,indent=1))
    print(json.dumps(result))
