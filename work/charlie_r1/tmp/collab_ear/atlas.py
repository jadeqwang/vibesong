"""tmp/collab_ear/atlas.py GLB OUTPREFIX : dump h02 (JadeSkinPaint) + overlay atlas crops around each ear root (skin tris within 45 mm of the pinna boundary loop), with the boundary loop drawn."""
import sys,json,cv2,numpy as np
sys.path.insert(0,'/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_ear')
from topo import *
def img(j,b,name=None,mat=None):
    if mat:
        m=next(x for x in j['materials'] if x['name']==mat); s=j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
    else: s=max(i for i,x in enumerate(j['images']) if x.get('name')==name)
    bv=j['bufferViews'][j['images'][s]['bufferView']]; o=bv.get('byteOffset',0); return cv2.imdecode(np.frombuffer(bytes(b[o:o+bv['byteLength']]),np.uint8),cv2.IMREAD_UNCHANGED)
def earroot(j,b):
    PR=prims(j); s=PR['JadeSkinPaint']; p=PR['JadeSkinPaint_Pinna']
    S=dict(P=acc(j,b,s['attributes']['POSITION']),UV=acc(j,b,s['attributes']['TEXCOORD_0']),I=acc(j,b,s['indices']).reshape(-1,3).astype(int))
    Pp=acc(j,b,p['attributes']['POSITION']); Ip=acc(j,b,p['indices']).reshape(-1,3).astype(int)
    u,inv=np.unique(Pp.round(6),axis=0,return_inverse=True); bv=np.unique(boundary(inv[Ip])); loop=u[bv]
    return S,loop
if __name__=='__main__':
    j,b,_=load(sys.argv[1]); pre=sys.argv[2]; S,loop=earroot(j,b); T=img(j,b,mat='JadeSkinPaint'); H,W=T.shape[:2]; print('h02',T.shape)
    O=img(j,b,mat='JadeSkinPaint_Ovl'); print('ovl',O.shape, 'alpha>0 frac',(O[...,3]>0).mean() if O.shape[2]==4 else None)
    for side,sg in (('R',-1),('L',1)):
        L=loop[loop[:,0]*sg>0]; d,_=cKDTree(L).query(S['P']); near=(d[S['I']]<.045).all(1)
        uv=S['UV'][S['I'][near]]; px=np.stack([uv[...,0]*W,uv[...,1]*H],-1)
        x0,y0=np.floor(px.reshape(-1,2).min(0)).astype(int)-8; x1,y1=np.ceil(px.reshape(-1,2).max(0)).astype(int)+8; print(side,'tris',near.sum(),'atlas box',x0,y0,x1,y1)
        for nm,im in (('h02',T),('ovl',O)):
            sc=im.shape[0]/H; c=im[int(y0*sc):int(y1*sc),int(x0*sc):int(x1*sc)].copy()
            if c.shape[2]==4:
                a=c[...,3:]/255.; c=(c[...,:3]*a+np.array([255,0,255])*(1-a)).astype(np.uint8)
            c=np.ascontiguousarray(c[...,:3])
            # loop verts in atlas
            dl,kl=cKDTree(S['P']).query(L); 
            for q in S['UV'][kl]: cv2.circle(c,(int((q[0]*W-x0)*sc),int((q[1]*H-y0)*sc)),3,(0,255,0),-1)
            f=1400/max(c.shape[:2]); cv2.imwrite(f'{pre}_{nm}_{side}.jpg',cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC),[cv2.IMWRITE_JPEG_QUALITY,92])
