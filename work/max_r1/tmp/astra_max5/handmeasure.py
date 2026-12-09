"""Hand length (wrist = narrowest skin row below cuff, to fingertip) and mid-forearm width, registered px."""
import sys,json,numpy as np
from am_standing import registered,art
from vmeasure import skin
WIN={'front':[(40,150),(305,420)],'q34':[(420,520),(640,760)]}
def meas(im,v):
    s=skin(im);out=[]
    for x0,x1 in WIN[v]:
        rows=range(400,640);w=np.array([s[y,x0:x1].sum() for y in rows])
        has=np.flatnonzero(w>3);top=400+has[0];tip=400+has[-1]
        # cuff end = first skin row; forearm = top..wrist; wrist = min width in the 35-65% band of top..tip
        lo=top+int(.35*(tip-top));hi=top+int(.62*(tip-top))
        wr=lo+int(np.argmin(w[lo-400:hi-400]))
        mid=(top+wr)//2
        out.append(dict(cuff_row=int(top),wrist_row=int(wr),tip_row=int(tip),hand_len=int(tip-wr),forearm_vis_len=int(wr-top),forearm_w_mid=int(w[mid-400]),wrist_w=int(w[wr-400])))
    return out
if __name__=='__main__':
    R={v:im for v,d,im,m,reg in registered(sys.argv[1])}
    res={}
    for v in WIN:res[v]=dict(drawing=meas(art,v),model=meas(R[v],v))
    print(json.dumps(res,indent=0))
