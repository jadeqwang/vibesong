"""tmp/p9/cheekseam.py TAG VIEW IN.png OUT.png x0,y0,x1,y1 [s1=6] [s2=24] [grow=40] [feather=15] (Opus cover 9)
Removes low-frequency tone steps (projection seams) from the main skin texture in the texels seen inside a render box of VIEW:
render box -> per-pixel triangle + barycentrics (geometry of build/TAG_base.npz, z-buffered) -> texel mask M (dilated);
new = tex - LP(s1) + LP(s2) inside M (feathered), LPs = normalised Gaussian over the grown mask (no foreign UV islands).
Keeps grain/detail finer than s1 texels; flattens tone steps between s1 and s2."""
import sys,json,numpy as np,cv2
sys.path[:0]=['/home/jade/Documents/vibesong/work/charlie_r1/hair','/home/jade/Documents/vibesong/work/charlie_r1/tools'];from preview import render
import r15lib as lib;lib.DEV='cpu';import torch
tag,view,src,dst,box=sys.argv[1:6];o=dict(a.split('=') for a in sys.argv[6:]);g=lambda k,v:float(o.get(k,v))
x0,y0,x1,y1=map(int,box.split(','))
d=np.load(f'build/{tag}_base.npz');V=d['Body/V'];T=d['Body/tri'];TL=d['Body/tri_loop'];UV=d['Body/loop_uv'];TM=d['Body/tri_mat']
S={q['name']:q for q in json.load(open('build/o510_shots.json'))};_,px,dep=lib.project(torch.tensor(V,dtype=torch.float32),lib.shot_to_cam(S[view]),1024)  # perspective camera of the review shot
_,idx,bw=render(np.c_[px.numpy(),dep.numpy()].astype(np.float32),T,1024,1024)
tex=cv2.imread(src).astype(np.float32);H,W=tex.shape[:2];M=np.zeros((H,W),np.uint8)
ys,xs=np.mgrid[y0:y1,x0:x1];ids=idx[y0:y1,x0:x1];b=bw[y0:y1,x0:x1];ok=(ids>=0)
ok[ok]&=TM[ids[ok]]==0
t=ids[ok];bb=b[ok];b3=np.c_[1-bb.sum(1),bb];uv=(UV[TL[t]]*b3[...,None]).sum(1)
px=np.clip((uv[:,0]*W).astype(int),0,W-1);py=np.clip(((1-uv[:,1])*H).astype(int),0,H-1);M[py,px]=1
print('pixels',int(ok.sum()),'texels hit',int(M.sum()))
M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
G=cv2.dilate(M,np.ones((int(g('grow',40))*2+1,)*2,np.uint8)).astype(np.float32)
def lp(s):
    num=cv2.GaussianBlur(tex*G[...,None],(0,0),s);den=cv2.GaussianBlur(G,(0,0),s);return num/np.maximum(den,1e-3)[...,None]
w=cv2.GaussianBlur(M.astype(np.float32),(0,0),g('feather',15));w=np.clip(w/max(w.max(),1e-6)*1.5,0,1)*(G>0)
out=tex+(lp(g('s2',24))-lp(g('s1',6)))*w[...,None]
cv2.imwrite(dst,np.clip(np.round(out),0,255).astype(np.uint8));cv2.imwrite(dst.replace('.png','_mask.png'),(w*255).astype(np.uint8))
print('CHEEKSEAM mean |delta| in mask',float(np.abs(out-tex)[w>.5].mean()))
