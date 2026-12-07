# Proportion measurements: head from the Body mesh (rest), shoulders/neck/trap slope from the Godot A-pose front render silhouette.
import sys, json, numpy as np, cv2
sys.path.insert(0, __file__.rsplit('/',1)[0]); from glbload import GLB
def mesh_head(glb):
    g=GLB(glb); m=[m for m in g.J['meshes'] if m['name']=='Body'][0]
    P=np.vstack([g.get(pr['attributes']['POSITION']) for pr in m['primitives']]).astype(float)
    top=P[:,1].max()
    # chin: lowest point of the front midline face region (|x|<.01, z forward > .04), above 1.3
    mid=(np.abs(P[:,0])<0.012)&(P[:,2]>0.03)&(P[:,1]>1.33)&(P[:,1]<1.47)
    zs=P[mid]; # chin = the most forward-low point: walk down the midline until depth drops sharply (neck)
    zs=zs[np.argsort(-zs[:,1])]; chin=None
    ys=np.arange(1.46,1.33,-0.002)
    prof=[P[mid&(np.abs(P[:,1]-y)<0.002),2].max() if (mid&(np.abs(P[:,1]-y)<0.002)).any() else np.nan for y in ys]
    prof=np.array(prof); dz=np.diff(prof)
    k=np.nanargmin(dz)   # largest step back = under the chin
    chin=ys[k]
    # head width: widest |x| of Body in the cranium band (above the ears' top) = 2*max|x| at y in [eye+0.03, eye+0.06]
    eye=None
    wid=[]
    for y in np.arange(chin+0.6*(top-chin),top-0.03,0.004):   # cranium above the ears
        s=np.abs(P[:,1]-y)<0.002
        if s.any(): wid.append((2*np.abs(P[s,0]).max(),y))
    hw=max(wid)
    return dict(top=top,chin=float(chin),head_h=float(top-chin),head_w=float(hw[0]),head_w_at=float(hw[1]))
def sil(png, ortho=1.85, target_y=0.86):
    im=cv2.imread(png).astype(int); H,W=im.shape[:2]; bg=im[2,2]
    m=(np.abs(im-bg).sum(2)>18).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    ppm=H/ortho; y_of=lambda r: target_y+(H/2-r)/ppm; x_of=lambda c:(c-W/2)/ppm
    return m,ppm,y_of,x_of
def body_metrics(png, chin_y, ortho=1.85, target_y=0.86):
    m,ppm,y_of,x_of=sil(png,ortho,target_y); H,W=m.shape; rows=[]
    for r in range(H):
        y=y_of(r)
        if y>chin_y-0.005 or y<1.0: continue
        cs=np.where(m[r])[0]
        if len(cs)==0: continue
        # contiguous run containing the centre column
        c0=W//2; 
        if not m[r,c0]: continue
        L=c0; R=c0
        while L>0 and m[r,L-1]: L-=1
        while R<W-1 and m[r,R+1]: R+=1
        rows.append((y,x_of(L),x_of(R+1)))
    rows=np.array(rows)
    y,L,R=rows.T; w=R-L
    # neck: min width between chin and where width jumps (shoulder line)
    nk=(y<chin_y-0.01)&(y>chin_y-0.15)
    i=np.argmin(np.where(nk,w,9)); neck_w=w[i]; neck_y=y[i]
    # shoulder (deltoid) width: max width in the 18 cm below the neck min
    # shoulder point: walking down the right contour from the neck, first row where the contour turns steep
    # (dx/dy < 0.7: trapezius slopes are 1-3, a hanging A-pose arm edge ~0.4) = outer deltoid; width = 2 x that half-width (symmetric)
    order=np.where(y<neck_y)[0]; yy=y[order]; RR=np.convolve(R[order],np.ones(5)/5,'same')
    slope=np.gradient(RR)/np.maximum(np.abs(np.gradient(yy)),1e-6)
    st=np.where((yy<neck_y-0.03)&(RR>neck_w)&(np.abs(slope)<0.7))[0][0]; j=order[st]
    LL=np.convolve(L[order],np.ones(5)/5,'same'); sh_w=float(RR[st]-LL[st]); sh_y=y[j]
    # neck base: first row below the neck min where width grows > 1.4x neck width
    nb=np.where((y<neck_y)&(w>1.4*neck_w))[0][0]; nb_y=y[nb]
    # acromion top: right silhouette contour; trap line from neck-base point to the point at 85% of the deltoid half-width
    half=sh_w/2; tgt=0.85*half
    k=np.where((y<neck_y)&(R>=tgt))[0][0]; ac_y=y[k]
    nb_x=R[nb]
    ang=np.degrees(np.arctan2(nb_y-ac_y, tgt-nb_x))
    return dict(neck_w=float(neck_w),neck_min_y=float(neck_y),neck_base_y=float(nb_y),shoulder_w=float(sh_w),shoulder_w_y=float(sh_y),acromion_y=float(ac_y),trap_deg=float(ang))
if __name__=='__main__':
    out={}
    for tag,glb,png in [a.split('|') for a in sys.argv[1:]]:
        h=mesh_head(glb); b=body_metrics(png,h['chin']); d={**h,**b}
        d['sh_over_headw']=d['shoulder_w']/d['head_w']; d['sh_over_headh']=d['shoulder_w']/d['head_h']
        d['neckw_over_headw']=d['neck_w']/d['head_w']; d['neck_len_over_headh']=(d['chin']-d['neck_base_y'])/d['head_h']
        d['height_in_heads']=d['top']/d['head_h']
        out[tag]={k:round(v,3) for k,v in d.items()}; print(tag,out[tag])
    json.dump(out,open('measure.json','w'),indent=1)
