"""Secondary observations in registered drawing pixels. Keep the main connected figure per view."""
import cv2,numpy as np,sys,json
sys.path.insert(0,'tools')
import cam,seg
D=cam.drawing()
S=seg.seg()
def whole(im):
    fg=cam.fgmask(im,7)
    fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    c,_=cv2.findContours(fg,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    m=np.zeros_like(fg);cv2.drawContours(m,[max(c,key=cv2.contourArea)],-1,1,-1)
    return m.astype(bool)
def registered(path,v):
    im=cv2.imread(path+'/'+v+'.png'); left,right=cam.PANEL[v];a=cam.A[v];s=a['scale_render_to_drawing'];tx,ty=a['t']
    return cv2.warpAffine(im,np.float32([[s,0,tx-left],[0,s,ty]]),(right-left,1024),borderValue=tuple(map(int,im[0,0])))
def metrics(im,m):
    rows,cols=np.indices(m.shape)
    def span(y): 
        runs=[np.flatnonzero(row) for row in m[y-2:y+3]]
        return [round(float(np.median([r[i] for r in runs if len(r)]))) for i in (0,-1)]
    shoes=(rows>895)&m
    ends=np.nonzero(shoes)[0]
    # Light, relatively neutral cloth inside the jacket body/sleeves. Excludes print, hair, piping and skin.
    r,g,b=im.astype(float).transpose(2,0,1)[::-1]
    jacket=m&(rows>247)&(rows<475)&(r>138)&(r-b<36)&(abs(g-b)<19)&(abs(r-g)<16)
    er=cv2.erode(jacket.astype('uint8'),np.ones((5,5),np.uint8))>0
    navy=m&(rows>=470)&(rows<=895)&(b-r>5)&(r<86)&(b<120)
    erp=cv2.erode(navy.astype('uint8'),np.ones((5,5),np.uint8))>0
    gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype('f'); hp=gray-cv2.GaussianBlur(gray,(0,0),4)
    orange=m&(rows>440)&(rows<840)&(r-b>68)&(r>135)&(g>b+15)
    count=cv2.connectedComponentsWithStats(orange.astype('uint8'))[2][1:,4]
    return dict(wrist_edges_px=span(498),upper_arm_edges_px=span(356),shoe_bottom_px=int(ends.max()),jacket_rgb=np.median(im[er][:,::-1],axis=0).astype(int).tolist(),navy_rgb=np.median(im[erp][:,::-1],axis=0).astype(int).tolist(),pants_local_rms=round(float(np.sqrt((hp[erp]**2).mean())),2),orange_islands_over_15px=int((count>=15).sum()))
def main(tag):
    out={}
    for v,(a,b) in cam.PANEL.items():
        ref=D[:,a:b]; out[v]={}
        for key,im in [('drawing',ref),('xjb09',registered('../collab_body/audit/out/xjb09/body',v)),(tag,registered('audit/out/'+tag+'/body',v))]:
            out[v][key]=metrics(im,whole(im))
    json.dump(out,open('audit/'+tag+'_measure.json','w'),indent=1)
    print(json.dumps(out,indent=1))
if __name__=='__main__':main(sys.argv[1])
