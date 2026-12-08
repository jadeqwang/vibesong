"""Shoe metrics in the registered feet region (rows 880-1024). usage: measure_shoes.py TAG [TAG...]  (uses shoes/render_TAG + shoes/chroma_TAG; 'drawing' = drawing)"""
import sys,os,cv2,json,numpy as np
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body'
WB='/home/jade/Documents/vibesong/work/jade_r15/tmp/opus_j5'
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
import comparison as C
Y0,Y1=880,1024
def get(tag,v):
    if tag=='drawing':
        im,m=C.drawing(v); im=im[Y0:Y1].astype(int); return im,dmask(im)&m[Y0:Y1]
    im=C.render(WB+'/shoes/render_'+tag,v)[Y0:Y1].astype(int)
    m=C.mask(WB+'/shoes/chroma_'+tag,v)[Y0:Y1]
    return im,m
def dmask(im):
    """drawing fg without floor shadow: background/shadow is neutral grey; shoe whites are warm (R>B)"""
    b,g,r=im[...,0],im[...,1],im[...,2]; lum=(b+g+r)/3
    bg=(np.abs(r-b)<=4)&(lum>150)
    fg=(~bg).astype('u1'); fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((3,3),'u1'))
    n,l,st,_=cv2.connectedComponentsWithStats(fg)
    keep=np.zeros_like(fg)
    for i in range(1,n):
        if st[i,4]>150: keep[l==i]=1
    # fill holes
    ff=np.pad(keep,1); h,w=ff.shape; mm=np.zeros((h+2,w+2),'u1'); f2=ff.copy(); cv2.floodFill(f2,mm,(0,h-1),1)
    keep=(ff|(1-f2))[1:-1,1:-1]
    return keep.astype(bool)
def seg(im,m):
    b,g,r=im[...,0],im[...,1],im[...,2]; lum=(b+g+r)/3
    pants=m&(b-r>10)&(lum<170)
    pants=cv2.morphologyEx(pants.astype('u1'),cv2.MORPH_CLOSE,np.ones((3,3))).astype(bool)&m
    shoe=m&~pants
    shoe=cv2.morphologyEx(shoe.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3))).astype(bool)
    dark=shoe&(lum<90)&(b-r<=10)
    n,l,st,_=cv2.connectedComponentsWithStats(dark.astype('u1'))
    for i in range(1,n):
        c=l==i; ring=cv2.dilate(c.astype('u1'),np.ones((5,5),'u1')).astype(bool)&~c
        if pants[ring].mean()>.3: dark[c]=False; shoe[c]=False; pants[c]=True
    return shoe,dark,pants,lum
def metrics(tag,v,ref=None):
    im,m=get(tag,v); shoe,dark,pants,lum=seg(im,m)
    cols=np.where(shoe.sum(0)>3)[0]
    # dark band: per column, dark px within the lowest 45 px of the shoe in that column
    th=[];pale_below=[]
    for x in cols:
        ys=np.where(shoe[:,x])[0]; bot=ys.max()
        th.append(dark[max(0,bot-45):bot+1,x].sum())
    # bottom dark rim: the 8 lowest shoe px of each column, fraction dark
    rim=[dark[np.where(shoe[:,x])[0].max()-5:np.where(shoe[:,x])[0].max()+1,x].mean() for x in cols]
    pale=shoe&~dark
    # upper = pale shoe px in the top half of the visible shoe (per column)
    up=np.zeros_like(shoe)
    for x in cols:
        ys=np.where(shoe[:,x])[0]; t,bt=ys.min(),ys.max(); up[t:t+(bt-t)//2+1,x]=shoe[t:t+(bt-t)//2+1,x]
    up&=pale
    lowpale=pale&~up
    ys,xs=np.where(shoe)
    d=dict(shoe_px=int(shoe.sum()),dark_px=int(dark.sum()),dark_frac=round(dark.sum()/max(1,shoe.sum()),3),
        dark_band_med_px=float(np.median(th)) if th else 0,dark_band_p90_px=float(np.percentile(th,90)) if th else 0,bottom_rim_dark=round(float(np.mean(rim)),3) if rim else 0,
        upper_bgr_med=[int(x) for x in np.median(im[up],0)] if up.any() else None,
        lowpale_bgr_med=[int(x) for x in np.median(im[lowpale],0)] if lowpale.any() else None,
        lowpale_px=int(lowpale.sum()),
        shoe_bbox=[int(xs.min()),int(ys.min()+Y0),int(xs.max()),int(ys.max()+Y0)] if len(xs) else None,
        shoe_cx=round(float(xs.mean()),1) if len(xs) else None, shoe_bottom=int(ys.max()+Y0) if len(ys) else None)
    if ref is not None:
        rs=ref
        d['shoe_iou']=round(float((shoe&rs).sum()/(shoe|rs).sum()),3)
        best=(0,0,0)
        for dy in range(-12,13,2):
            for dx in range(-40,41,2):
                s2=np.roll(np.roll(shoe,dy,0),dx,1); i=(s2&rs).sum()/(s2|rs).sum()
                if i>best[0]: best=(i,dx,dy)
        d['shoe_iou_bestshift']=round(float(best[0]),3); d['bestshift_dxdy']=[best[1],best[2]]
    return d,shoe,dark
def main(tags):
    out={}
    for v in C.views:
        dd,ds,_=metrics('drawing',v); out.setdefault(v,{})['drawing']=dd
        for t in tags:
            out[v][t]=metrics(t,v,ds)[0]
    return out
if __name__=='__main__':
    tags=sys.argv[1:]; o=main(tags)
    json.dump(o,open(WB+'/shoes/metrics_'+'_'.join(tags)+'.json','w'),indent=1)
    keys=['shoe_iou','shoe_iou_bestshift','bestshift_dxdy','dark_band_med_px','dark_band_p90_px','bottom_rim_dark','dark_frac','upper_bgr_med','lowpale_bgr_med','lowpale_px','shoe_px','shoe_cx','shoe_bottom']
    for v in o:
        print('==',v)
        for k in keys: print(f'  {k:20s}',' | '.join(str(o[v][t].get(k,'-')) for t in ['drawing']+tags))
