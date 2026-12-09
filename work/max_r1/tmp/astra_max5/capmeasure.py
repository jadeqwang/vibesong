"""Cap widths from part-mask renders (texture-defined armhole), plus spans 282/300 from the colour render."""
import sys,json,numpy as np
from am_standing import registered
from ab2_measure import roof
def caps(maskfolder,row=290):
    out={}
    for v,d,im,m,reg in registered(maskfolder):
        a=im.astype(int);b,g,r=a[...,0],a[...,1],a[...,2]
        green=(g>r+50)&(g>b+50);red=(r>g+50)&(r>b+50)
        s=m[row];xs=np.flatnonzero(s);lo,hi=xs[0],xs[-1]
        gr=green[row];rd=red[row]
        res=[]
        # left: from silhouette left edge to first red pixel; right: from last red pixel to right edge
        reds=np.flatnonzero(rd[lo:hi+1])
        if len(reds):res=[int(reds[0]),int(hi-lo-reds[-1])]
        if v in ("profile","side"):res=[int(gr.sum())]
        out[v]=res
    return out
def spans(folder):
    return {v:[roof(m,v,d)[k] for k in ('span282','span300')] for v,d,im,m,reg in registered(folder)}
if __name__=='__main__':
    print(json.dumps(dict(caps=caps(sys.argv[1]),spans=spans(sys.argv[2]) if len(sys.argv)>2 else None)))
