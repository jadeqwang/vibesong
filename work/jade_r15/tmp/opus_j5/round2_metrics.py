"""Registered drawing-pixel measurements. Reference landmarks and rows are recorded alongside each result."""
import cv2, numpy as np, sys,json
from pathlib import Path
from comparison import drawing,render,mask,views,centers
from jbglb import GLB,mesh,gl
import cam
tag=sys.argv[1]
def span(m):
    a=np.flatnonzero(m)
    return int(a[-1]-a[0]+1) if len(a) else 0
def measures(im,m,v):
    rows=np.indices(m.shape)[0]
    b,g,r=im.astype(int).transpose(2,0,1)
    # Require a connected group of shoe-colored pixels inside the figure. Use the
    # 2nd percentile of supported light pixels to discount a single stray highlight.
    inside=cv2.erode(m.astype('uint8'),np.ones((5,5),np.uint8))>0
    upper=inside&(rows>=850)&(r>105)&(r-b>6)&(r-b<50)&(abs(g-b)<35)
    n,lab,stats,_=cv2.connectedComponentsWithStats(upper.astype('uint8'))
    kept=np.isin(lab,1+np.flatnonzero(stats[1:,-1]>60))
    ys=rows[kept]
    floor=rows[(rows>895)&m&(r<90)].max()
    skin=inside&(r-b>30)&(r-g>12)&(g-b>7)&(r>140)
    return dict(upper_span_px=span(m[356]),wrist_span_px=span(m[498]),hand_span_px=int(np.median([span(a) for a in skin[537:544]])),exposed_shoe_px=int(floor-np.percentile(ys,2)),light_shoe_area_px=int(kept.sum()))
# Intersect the exact garment ring triangles in the registered orthographic plane.
def projected_width(G,v,y):
    pix=cam.project(gl(G['V']),v)[0][G['F']]
    points=[]
    for i in range(3):
        a,b=pix[:,i],pix[:,(i+1)%3]
        crosses=(a[:,1]>y)!=(b[:,1]>y)
        a,b=a[crosses],b[crosses]
        points.extend(a[:,0]+(b[:,0]-a[:,0])*(y-a[:,1])/(b[:,1]-a[:,1]))
    return round(np.ptp(points))
def part(G,sel):
    return dict(V=G['V'],F=G['F'][sel[G['F']].all(1)])
data={}
for v in views:
    data[v]={}
    for k in ('drawing','aj06',tag):
        im,m=drawing(v) if k=='drawing' else (render('audit/out/'+k+'/body',v),mask('audit/chroma_'+k,v))
        d=measures(im,m,v)
        if k=='drawing':
            # Visible reference pattern boundaries from the registered ink at these rows.
            # The hair overlaps the posterior torso boundary in profile.
            d['torso_shell_width_at_370']={'front':152,'q34':135,'profile':None,'back':134}[v]
            d['one_sleeve_width_at_356']={'front':55,'q34':62,'profile':67,'back':60}[v]
        else:
            archive=Path('inspect')/(k+'_source')/'fit_jacket.npz'
            J=np.load(archive if archive.exists() else 'garm/fit_jacket.npz')
            d['torso_shell_width_at_370']=projected_width(part(J,~J['sleeve']),v,370)
            d['one_sleeve_width_at_356']=projected_width(part(J,J['sleeve']&(J['V'][:,0]>0)),v,356)
        data[v][k]=d
json.dump(data,open('audit/'+tag+'_fit.json','w'),indent=1)
print(json.dumps(data,indent=1))
