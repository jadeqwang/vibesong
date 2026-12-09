"""Godot ID-mask boot metrics. Edge error uses only columns occupied in both images."""
import json
from shoe_fit import *

def classify(im):
    b,g,r=im.astype('i').transpose(2,0,1)
    return (g<15)&(np.minimum(r,b)-g>9)
def sole_edge(m):
    return np.where(m,np.arange(m.shape[0])[:,None],-1).max(0)
def width_band(m,y):
    _,_,s,_=cv2.connectedComponentsWithStats(m.astype('uint8'),8)
    parts=sorted([k[:4] for k in s[1:] if k[4]>100],key=lambda k:k[0])
    if len(parts)!=2:return None
    values=[]
    for n,(x,_,w,_) in enumerate(parts):
        # Sample in the medial heel, 4--10 px in from the boot edge.
        last=sole_edge(m[:,x:x+w])
        loc=last[w-11:w-4] if n==0 else last[4:11]
        values.append(float(np.median(loc[loc>=0])))
    return values
def steps(m):
    # Largest local height discontinuity along the middle 70% of each rear boot.
    _,_,s,_=cv2.connectedComponentsWithStats(m.astype('uint8'),8)
    parts=sorted([k[:4] for k in s[1:] if k[4]>100],key=lambda k:k[0])
    vals=[]
    for x,_,w,_ in parts:
        y=sole_edge(m[:,x+round(.15*w):x+round(.85*w)])
        vals.append(int(np.max(abs(y[2:]-y[:-2]))))
    return vals
def main():
    D=cv2.imread(str(OPUS.parents[3]/'assets/concepts/charlie_turn_r1/body_turn.png'));rows=[];res={}
    for i,(a,b) in enumerate(crops):
        ref=ref_class[:,a:b]==4;imgs=[D[:,a:b]];report={}
        paths={'drawing':None,'oc02':OPUS/'r_oc02id','ac40':HERE/'r_sole','ac48':HERE/'r_ac48','ac49':HERE/'r_ac49'}
        if len(sys.argv)>1:
            paths.update({'cuff':HERE/'r_cuff','ac4s':HERE/'r_ac4s'})
        for tag,path in paths.items():
            if path is None:m=ref
            else:
                base=(tag=='oc02');p=path/(('' if base else 'id_')+f'xcc_body_p{i}.png')
                if not p.exists():continue
                m=classify(cv2.imread(str(p)))
                imgs.append(cv2.imread(str((OPUS/'r_oc02' if base else path)/f'xcc_body_p{i}.png')))
            m[:840]=False;ref[:840]=False
            met=Fit.metrics(m[850:965],ref[850:965]);report[tag]=dict(iou=round(met[0],3),bottom_iou=round(met[1],3),sole_mae=round(met[2],2),area=int(m.sum()),bottom=int(np.where(m)[0].max()))
            if i==0:report[tag]['inside_heel_bottom']=width_band(m,0)
            if i==3:report[tag]['two_column_step']=steps(m)
        res[i]=report
        ys,xs=np.where(ref); images=[im[ys.min()-6:ys.max()+10,xs.min()-10:xs.max()+10] for im in imgs];rows.append(np.hstack(images))
    width=max(r.shape[1] for r in rows)
    cv2.imwrite(str(HERE/('shoe_pose_compare.jpg' if len(sys.argv)>1 else 'shoe_compare.jpg')),np.vstack([cv2.copyMakeBorder(r,0,0,0,width-r.shape[1],cv2.BORDER_CONSTANT,value=(220,220,220)) for r in rows]))
    print(json.dumps(res,indent=1))
if __name__=='__main__':main()
