"""Head silhouette measures (extends opus_c3 oc_headmeas): drawing vs r_TAG/xcc_body_p{i}.png.
outline = non-background above collar; caphair = cap|hair classifier; IoU vs drawing.
profile: rear-most x of cap|hair, cap lower-edge slope (deg, + = rear lower), cap rear-low row, front brim x.
back: cap width, hair bottom (centre band), bare-neck rows (hair bottom -> collar, centre), hair L*.
usage: oc5_headmeas.py TAG... > json"""
import cv2,json,sys,os,numpy as np
sys.path.insert(0,'.');sys.path.insert(0,'scripts')
from ac_measure import cam,masks
D=cv2.imread('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/body_turn.png')
def classify(img,C):
    tee=np.where((C==2).any(1))[0];collar=int(tee[0]) if len(tee) else 228
    lab=cv2.cvtColor(img,cv2.COLOR_BGR2LAB).astype(int);L=lab[...,0];A=lab[...,1]-128;B=lab[...,2]-128
    bg=(np.abs(img.astype(int)-img[5,5].astype(int)).max(2)<12)
    cap=(L>130)&(B>8)&(B<45)&(A<11.5);cap[collar:]=0
    n,lb,st,_=cv2.connectedComponentsWithStats(cap.astype('uint8'));cap=lb==(1+np.argmax(st[1:,4]))
    cap=cv2.morphologyEx(cap.astype('uint8'),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))>0
    hair=(L<75)&~bg;hair[collar-2:]=0;hair&=~cap
    out=~bg;out[collar:]=0
    n,lb,st,_=cv2.connectedComponentsWithStats(out.astype('uint8'));out=lb==(1+np.argmax(st[1:,4]))
    return cap,hair,out,L,collar
def meas(img,C,i):
    cap,hair,out,L,collar=classify(img,C);r={'collar':collar}
    ch=cap|hair;r['caphair_area']=int(ch.sum());r['cap_area']=int(cap.sum());r['hair_area']=int(hair.sum())
    ys,xs=np.nonzero(cap);x0,x1=xs.min(),xs.max();r['cap_top']=int(ys.min());r['cap_x']=[int(x0),int(x1)];r['cap_width']=int(x1-x0+1)
    hy,hx=np.nonzero(hair);r['hair_L']=round(float(L[hair].mean()*100/255),1);r['hair_low']=int(hy.max());r['hair_x']=[int(hx.min()),int(hx.max())]
    r['rear_x']=int(np.nonzero(ch)[1].max()) if i==2 else None
    # cap lower edge: per column lowest cap row, over the inner 80% of the cap span (excl. brim front 25% in profile)
    cols=np.arange(x0,x1+1);low=np.array([np.nonzero(cap[:,x])[0].max() if cap[:,x].any() else -1 for x in cols])
    if i==2:
        sel=(cols>x0+.35*(x1-x0))&(cols<x0+.95*(x1-x0))&(low>0);p=np.polyfit(cols[sel],low[sel],1);r['cap_edge_slope_deg']=round(float(np.degrees(np.arctan(p[0]))),1)
        r['cap_rear_low']=int(low[cols>x0+.6*(x1-x0)].max())
        # hair rows below cap at the rear (behind ear): hair px with x > ear (cap mid) and below cap rear-low
        r['hair_low_rear']=int(hy[hx>x0+.6*(x1-x0)].max())
    if i==3:
        c=(x0+x1)//2;band=slice(c-12,c+13)
        r['cap_rear_low']=int(low[(cols>c-.2*(x1-x0))&(cols<c+.2*(x1-x0))].max())
        hb=np.nonzero(hair[:,band].any(1))[0];r['hair_low_centre']=int(hb.max())
        # bare neck: rows between hair bottom (centre band, per column mean) and collar
        hl=[np.nonzero(hair[:,x])[0].max() for x in range(c-12,c+13) if hair[:,x].any()]
        r['bare_neck_rows']=round(float(collar-np.mean(hl)),1)
        # hair-bottom flatness: std of lowest hair row over the central 60% of hair width
        hx0,hx1=hx.min(),hx.max();xs_=range(int(hx0+.2*(hx1-hx0)),int(hx1-.2*(hx1-hx0)))
        lows=[np.nonzero(hair[:,x])[0].max() for x in xs_ if hair[:,x].any()];r['hair_bottom_std']=round(float(np.std(lows)),1)
        r['hair_width']=int(hx1-hx0+1)
    if i==1: r['cap_rear_low']=int(low[cols>x0+.65*(x1-x0)].max())
    return r,ch,out
def run(tags):
    res={}
    for i,nm in enumerate(['front','q34','profile','back']):
        a,b=cam[i]['crop'];dr,dch,dout=meas(D[:,a:b],masks(i),i);row={'drawing':dr}
        for t in tags:
            p=f'r_{t}/xcc_body_p{i}.png'
            if not os.path.exists(p):continue
            idd=f'r_{t}id' if os.path.exists(f'r_{t}id') else 'r_ac4zid'
            r,ch,out=meas(cv2.imread(p),masks(i,idd),i)
            r['outline_iou']=round(float((out&dout).sum()/(out|dout).sum()),4)
            r['caphair_iou']=round(float((ch&dch).sum()/(ch|dch).sum()),4)
            row[t]=r
        res[nm]=row
    return res
if __name__=='__main__':print(json.dumps(run(sys.argv[1:])))
