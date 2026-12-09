"""Colour f's hair by construction source in the profile/rear cameras."""
import sys, numpy as np, cv2
sys.argv=[sys.argv[0]]
import sculpt as S
from lib3d import raster_col, VIEWS
import cams
h=dict(np.load(S.E/'hair_e.npz')); n0=len(h['V'])
p=S.DEFAULT; km=h['region']==4
S.transport(h,km,S.knot,p); S.transport(h,~km,S.gather,p)
h2=S.sweep_cards(h,p); n1=len(h2['V']); h3=S.crown_return(h2); n2=len(h3['V'])
src=np.zeros(n2,int); src[:n0]=np.where(km,0,np.where(h['region'][:n0]==3,1,2)); src[n0:n1]=3; src[n1:]=4
print('check equal f', np.allclose(h3['V'],np.load('out/hair_f.npz')['V']))
np.save('out/src_f.npy',src)
cols=np.array([[40,40,220],[200,200,200],[40,200,40],[220,80,40],[0,220,220]],float) # knot red, reg3 grey, e scalp green, cards blue, crown_return yellow
F=h3['F']; fc=cols[src[F[:,0]]]
for v in ['head_profile_l','head_profile_r','head_front']:
    im=raster_col([(h3['V'],F,fc)],v); cv2.imwrite(f'tmp/diag_{v}.png',im[0:760,100:1000])
def rc(parts,view,bg=(212,210,213)):
    c=cams.cam(view); im=np.zeros((1280,1024,3),np.uint8); im[:]=bg; T=[];D=[];Cl=[]
    for V,F,col in parts:
        uv,d=c.project(V); T.append(uv[F]); D.append(d[F].mean(1))
        n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
        Cl.append(col*(0.55+0.45*np.abs(n@c.z))[:,None])
    T=np.concatenate(T);D=np.concatenate(D);Cl=np.concatenate(Cl).clip(0,255).astype(np.uint8);Ti=np.round(T*8).astype(np.int32)
    for i in np.argsort(-D): cv2.fillConvexPoly(im,Ti[i],Cl[i].tolist(),lineType=cv2.LINE_8,shift=3)
    return im
for v in ['head_profile_l','head_front']:
    im=rc([(h3['V'],F,fc)],v); cv2.imwrite(f'tmp/diag_{v}.png',im[0:760,100:1000])
