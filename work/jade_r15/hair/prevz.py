# venv: zoomed flat previews around the ears / temples for a fix.py result
from lib import *
tag=sys.argv[1]; d=np.load(f'out/{tag}.npz'); tiles=[]
def draw(v,x0,y0,w,S=3):
    c=cam(SH[v]); allv=np.concatenate([d['bv'],d['hv']]); allt=np.concatenate([d['bt'],d['ht']+len(d['bv'])]); col=np.array([0]*len(d['bt'])+[1]*len(d['ht']))
    p=proj(c,allv); p[:,0]=(p[:,0]-x0)*S; p[:,1]=(p[:,1]-y0)*S; n=w*S
    tp=p[allt]; vis=(tp[:,:,0].max(1)>0)&(tp[:,:,0].min(1)<n)&(tp[:,:,1].max(1)>0)&(tp[:,:,1].min(1)<n); idx=np.where(vis)[0]
    nrm=np.cross(allv[allt[:,1]]-allv[allt[:,0]],allv[allt[:,2]]-allv[allt[:,0]]); nrm/=np.maximum(np.linalg.norm(nrm,axis=1,keepdims=True),1e-12); sh=np.abs(nrm@unproj_dir(c))
    im=np.full((n,n,3),200,np.uint8)
    for i in idx[np.argsort(tp[idx][:,:,2].mean(1))]:
        k=sh[i]; cv2.fillConvexPoly(im,np.round(tp[i,:,:2]).astype(np.int32),(int(120+90*k),int(150+70*k),int(200+50*k)) if col[i]==0 else (int(25+90*k),)*3)
    F=ref_masks(v)['face'][y0:y0+w,x0:x0+w].astype(np.uint8); F=cv2.resize(F,(n,n),interpolation=cv2.INTER_NEAREST)
    cs,_=cv2.findContours(F,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(im,cs,-1,(0,220,0),1); return im
cv2.imwrite(f'out/{tag}_prevz.jpg',np.hstack([draw('head_profile_l',420,330,260),draw('head_profile_r',330,330,260),draw('head_front',180,300,260),draw('head_q34_r',200,300,260)]))
