"""Registered disc extent. The drawing uses its traced visible rim; renders use Opus's no-ink difference."""
import json
from panels import *
# Inclusive endpoints on the visible OUTER black rim in the approved drawing.
# Profile/back are measured fresh; Opus measured the nominal inner disc.
OUTLINE={'front':(320,299,349,346),'q34':(306,297,341,345),
         'profile':(210,297,252,347),'back':(99,308,122,354)}
ROIS={'front':(295,280,378,373),'q34':(285,280,367,373),
      'profile':(164,280,274,373),'back':(73,280,143,373)}
def bbox(xyxy):
    if xyxy is None:return dict(center=None,size=[0,0],aspect=0.)
    x,y,r,b=map(int,xyxy)
    w,h=r-x+1,b-y+1
    return dict(center=[(x+r)/2,(y+b)/2],size=[w,h],aspect=round(w/h,3))
def measures(tag,blank):
    data={}
    for v,(x,y,r,b) in ROIS.items():
        im=C.render(str(HERE/'audit'/tag),v)[y:b,x:r].astype(int)
        ref=C.render(str(HERE/'audit'/blank),v)[y:b,x:r].astype(int)
        m=(np.abs(im-ref).max(2)>40).astype('uint8')
        raw_count=int(m.sum())
        count,_,st,_=cv2.connectedComponentsWithStats(m)
        largest=int(st[1:,4].max()) if count>1 else 0
        m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),'uint8'))
        if largest<4:
            m[:]=0
        xx,yy,w,h=cv2.boundingRect(m);data[v]=bbox((x+xx,y+yy,x+xx+w-1,y+yy+h-1) if w else None)
        data[v].update(changed_over_40=raw_count,largest_connected_region=largest)
    return data
if __name__=='__main__':
    data={'drawing':{v:bbox(a) for v,a in OUTLINE.items()}}
    for s in sys.argv[1:]:
        tag,blank=s.split(':');data[tag]=measures(tag,blank)
    print(json.dumps(data,indent=1))
