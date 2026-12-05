# venv: quick flat preview of a fix.py result at the 5 shot cameras, with the reference face outline; prints coverage estimate
from lib import *
tag=sys.argv[1]; d=np.load(f'out/{tag}.npz'); tiles=[]; res=[]
for v in V5:
    c=cam(SH[v]); im=np.full((1024,1024,3),200,np.uint8); allv=np.concatenate([d['bv'],d['hv']]); allt=np.concatenate([d['bt'],d['ht']+len(d['bv'])]); col=np.array([0]*len(d['bt'])+[1]*len(d['ht']))
    p=proj(c,allv); order=np.argsort(p[allt][:,:,2].mean(1)); nrm=np.cross(allv[allt[:,1]]-allv[allt[:,0]],allv[allt[:,2]]-allv[allt[:,0]]); nrm/=np.maximum(np.linalg.norm(nrm,axis=1,keepdims=True),1e-12); sh=np.abs(nrm@unproj_dir(c))
    idm=np.zeros((1024,1024),np.uint8)
    for i in order:
        pts=np.round(p[allt[i],:2]).astype(np.int32); k=sh[i]
        cv2.fillConvexPoly(im,pts,(int(120+90*k),int(150+70*k),int(200+50*k)) if col[i]==0 else (int(25+60*k),)*3); cv2.fillConvexPoly(idm,pts,int(col[i])+1)
    F=ref_masks(v)['face']; res.append((F&(idm==1)).sum()/F.sum())
    cs,_=cv2.findContours(F.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(im,cs,-1,(0,220,0),1)
    tiles.append(im[40:760,150:870])
cv2.imwrite(f'out/{tag}_prev.jpg',np.hstack(tiles)); print('prev cover',' '.join(f'{v[5:]} {r*100:.1f}' for v,r in zip(V5,res)))
