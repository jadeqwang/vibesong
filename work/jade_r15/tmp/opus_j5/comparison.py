"""Four registered 448px panels, complete figures, with separate color-key silhouettes."""
import sys,cv2,numpy as np,json
sys.path.insert(0,'tools')
import cam,seg
from measure import metrics
views=['front','q34','profile','back']
centers=[239,573,933,1277]
edges=[0,414,777,1080,1536]
def drawing(v):
    i=views.index(v); start=centers[i]-224
    full=cam.drawing();xf=np.arange(start,start+448)
    im=full[:,xf].copy();m=seg.seg()['fill'][:,xf].copy()
    outside=(xf<edges[i])|(xf>=edges[i+1])
    im[:,outside]=np.median(full[:8].reshape(-1,3),0);m[:,outside]=False
    return im,m
def render(rd,v):
    start=centers[views.index(v)]-224
    a=cam.A[v]; src=cv2.imread(rd+'/'+v+'.png');tx,ty=a['t'];s=a['scale_render_to_drawing']
    return cv2.warpAffine(src,np.float32([[s,0,tx-start],[0,s,ty]]),(448,1024),flags=cv2.INTER_AREA,borderValue=tuple(map(int,src[0,0])))
def mask(rd,v):
    im=render(rd,v).astype('i')
    return (im[:,:,1]-np.maximum(im[:,:,0],im[:,:,2]))<85
def outline(im,m,c):
    out=im.copy();cn,_=cv2.findContours(m.astype('uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE);cv2.drawContours(out,cn,-1,c,2);return out
def label(im,title,color=(40,40,40)):
    im=im.copy();cv2.putText(im,title,(10,24),0,.64,color,2,cv2.LINE_AA);return im
def main(tag,base="xjb09"):
    out={};tops=[];bottoms=[]
    for v in views:
        d,dm=drawing(v); out[v]={}
        r=render('audit/out/'+tag+'/body',v);rm=mask('audit/chroma_'+tag,v)
        b=render(('../collab_body/' if base=='xjb09' else '')+'audit/out/'+base+'/body',v);bm=mask('audit/chroma_'+base,v)
        for name,im,m in [('drawing',d,dm),(base,b,bm),(tag,r,rm)]:
            dat=metrics(im,m)
            dat['registered_iou']=round(float((m[229:]&dm[229:]).sum()/(m[229:]|dm[229:]).sum()),4)
            dat['upper_arm_width_px']=dat['upper_arm_edges_px'][1]-dat['upper_arm_edges_px'][0]+1
            dat['wrist_width_px']=dat['wrist_edges_px'][1]-dat['wrist_edges_px'][0]+1
            out[v][name]=dat
        red=(0,0,202);green=(0,130,0)
        sp4=np.full((1024,4,3),255,'uint8');sp10=np.full((1024,10,3),255,'uint8')
        tops.extend([label(d,v+' - drawing'),sp4,label(r,v+' - '+tag),sp10])
        bottoms.extend([label(outline(d,rm,(0,0,255)),f"{v}: {tag} outline   IoU {out[v][tag]['registered_iou']:.3f}",red),sp4,label(outline(r,dm,(0,160,0)),'drawing outline (green)',green),sp10])
    t=np.hstack(tops);bt=np.hstack(bottoms)
    cv2.imwrite('aj_jade_sheet.jpg',np.vstack([t,np.full((8,t.shape[1],3),255,'uint8'),bt]),[cv2.IMWRITE_JPEG_QUALITY,92])
    json.dump(out,open('audit/'+tag+'_comparison.json','w'),indent=1)
if __name__=='__main__':main(*sys.argv[1:])
