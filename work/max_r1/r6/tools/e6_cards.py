"""r6: Astra's draped per-view 3/4 cards (a_cards.py), 3/4 views only, solid over the drawn opening; M4's kind-2 (3/4) Lash cards removed."""
import json,numpy as np,cv2
from scipy.ndimage import distance_transform_edt
from a_cards import insert,falloff,polygon
from e6_geometry import EYES,BROWS,refs,basis,unproject
import e6_geometry as G
def q34cards(b,tag,views=('head_q34_l','head_q34_r'),inner=7,outer=17,lift=.0038,K=2,remove=True,bagonly=False,front=0):
    prim=b.mesh('Lash')['primitives'][0];uv=b.array(prim['attributes']['TEXCOORD_0']);f=b.array(prim['indices']).reshape(-1,3)
    kind=np.floor(uv[f,0].mean(1));uu=(uv[f,0]%1).mean(1)
    # M4 Lash atlas: eye cards live at u%1 < .33 (front/3-4), .334-.436 closed patches, .496-.538 side eye strips; nose/mouth/ear feature cards above
    kind=np.where((uu<.33)|((uu>.49)&(uu<.538)),kind,-1)
    if remove: prim['indices']=b.accessor(f[kind!=K],'SCALAR',5123);print('E6CARDS removed M4 kind',K,'card tris',int((kind==K).sum()))
    shots={s['name']:s for s in json.load(open('build/'+G.SRC+'_shots.json'))}
    for v in views:
        sh=shots[v];B=basis(sh);img,lm=refs(v);refmask=np.load('metric/ref/'+v+'_masks.npz')
        depth=np.load('tmp/a_depth/'+v+'.npz');z=depth['z'];bag=depth['bag']
        prof='profile' in v
        for i in ((1,) if v=='head_profile_l' else (0,) if v=='head_profile_r' else (0,1)):
            lid=polygon(lm[EYES[i],:2]);brow=polygon(lm[BROWS[i],:2]);ctr=lm[EYES[i],:2].mean(0)
            yy,xx=np.ogrid[:1024,:1024]
            near=((np.abs(xx-ctr[0])<74)&(np.abs(yy-ctr[1])<44)) if prof else (np.abs(xx-ctr[0])<92)&(np.abs(yy-ctr[1])<42)&((xx-ctr[0])**2/94**2+(yy-ctr[1])**2/50**2<1)
            if bagonly:
                cover=bag&near
                if front:
                    # r6: also the drawn skin between the eye's front corner and the nose bridge (the mesh lid/socket lump shows there side-on)
                    P=lm[EYES[i],:2];fx=P[:,0].min() if v=='head_profile_l' else P[:,0].max();cy=P[:,1].mean()
                    sx=(xx<=fx+2)&(xx>=fx-front) if v=='head_profile_l' else (xx>=fx-2)&(xx<=fx+front)
                    cover=cover|(sx&(yy>cy-22)&(yy<cy+34))
                cover&=~cv2.dilate(lid.astype('u1'),np.ones((5,5),'u1')).astype(bool)
                alpha=falloff(cover,3,8)
            else: alpha=falloff(lid|(bag&near),inner,outer)
            if not prof: alpha=np.maximum(alpha,falloff(brow,2,7))
            alpha*=(refmask['face']|lid|brow)&(z>-.8)
            sel=alpha>.005
            if not sel.any():continue
            ys,xs=np.nonzero(sel);x0=xs.min()-4;x1=xs.max()+5;y0=ys.min()-4;y1=ys.max()+5
            step=3;gx,gy=np.meshgrid(np.arange(x0,x1+step,step),np.arange(y0,y1+step,step))
            iy=gy.clip(0,1023);ix=gx.clip(0,1023)
            patch=z[iy,ix];ok=(patch>-.8)&~bag[iy,ix]
            idx=distance_transform_edt(~ok,return_distances=False,return_indices=True);fill=patch[tuple(idx)]
            drape=np.maximum(cv2.GaussianBlur(fill,(0,0),1.5),patch)
            drape=np.maximum(cv2.GaussianBlur(cv2.dilate(drape,np.ones((3,3),'u1')),(0,0),.8),drape)
            pos=unproject(np.stack([gx,gy],-1),drape+lift,sh)
            ij=np.arange(gx.size).reshape(gx.shape);a=ij[:-1,:-1];d=ij[1:,1:]
            faces=np.stack([np.stack([a,ij[1:,:-1],ij[:-1,1:]],-1),np.stack([ij[:-1,1:],ij[1:,:-1],d],-1)],axis=-2)
            on=cv2.dilate(alpha.astype('f4'),np.ones((9,9),'u1'))[iy[:-1,:-1],ix[:-1,:-1]]>.002
            faces=faces[on].reshape(-1,3);used,inv=np.unique(faces,return_inverse=True);faces=inv.reshape(-1,3)
            pos=pos.reshape(-1,3)[used];coords=np.stack([(gx-x0+.5)/(x1-x0),(gy-y0+.5)/(y1-y0)],-1).reshape(-1,2)[used].clip(.001,.999)
            rgba=np.dstack([img[y0:y1,x0:x1],np.rint(255*alpha[y0:y1,x0:x1]).astype('u1')])
            rgba=cv2.resize(rgba,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
            side='left' if i==1 else 'right';cl='u_eye-'+side+'-closure'
            hidden=pos.mean(0)+[0,-.002,-.034];shape={cl:(hidden-pos)}
            insert(b,'r6'+v.removeprefix('head_')+str(i),pos,B[2],coords,faces,rgba,shape,side,K)
            print('E6CARDS',v,i,len(pos),'verts')
