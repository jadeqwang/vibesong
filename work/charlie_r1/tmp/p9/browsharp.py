"""tmp/p9/browsharp.py TAG IN.png OUT.png VIEW:x0,y0,x1,y1 [...] [amt=1.0] [s=4] [dark=25] [grow=6] (Opus cover 9)
Crisper painted brows: texels seen in the render boxes (review-shot perspective cameras, geometry of build/TAG_base.npz) that are
brow-dark (L* below a sigma-25 local mean by > dark) dilated by grow, feathered; unsharp mask on L only: L += amt*(L - G_s(L))."""
import sys,json,numpy as np,cv2,torch
sys.path[:0]=['/home/jade/Documents/vibesong/work/charlie_r1/hair','/home/jade/Documents/vibesong/work/charlie_r1/tools'];from preview import render
import r15lib as lib;lib.DEV='cpu'
tag,src,dst=sys.argv[1:4];boxes=[a for a in sys.argv[4:] if ':' in a];o=dict(a.split('=') for a in sys.argv[4:] if '=' in a);g=lambda k,v:float(o.get(k,v))
d=np.load(f'build/{tag}_base.npz');V=d['Body/V'];T=d['Body/tri'];TL=d['Body/tri_loop'];UV=d['Body/loop_uv'];TM=d['Body/tri_mat']
S={q['name']:q for q in json.load(open('build/o510_shots.json'))}
tex=cv2.imread(src);H,W=tex.shape[:2];M=np.zeros((H,W),np.uint8)
for b in boxes:
    view,bx=b.split(':');x0,y0,x1,y1=map(int,bx.split(','))
    _,px,dep=lib.project(torch.tensor(V,dtype=torch.float32),lib.shot_to_cam(S[view]),1024)
    _,idx,bw=render(np.c_[px.numpy(),dep.numpy()].astype(np.float32),T,1024,1024)
    ids=idx[y0:y1,x0:x1];bb=bw[y0:y1,x0:x1];ok=ids>=0;ok[ok]&=TM[ids[ok]]==0
    t=ids[ok];b3=np.c_[1-bb[ok].sum(1),bb[ok]];uv=(UV[TL[t]]*b3[...,None]).sum(1)
    M[np.clip(((1-uv[:,1])*H).astype(int),0,H-1),np.clip((uv[:,0]*W).astype(int),0,W-1)]=1
M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
lab=cv2.cvtColor(tex,cv2.COLOR_BGR2LAB).astype(np.float32);L=lab[:,:,0]
dk=((cv2.GaussianBlur(L,(0,0),25)-L)>g('dark',25)).astype(np.uint8)&M
gr=int(g('grow',6));w=cv2.GaussianBlur(cv2.dilate(dk,np.ones((2*gr+1,)*2,np.uint8)).astype(np.float32),(0,0),3)
lab[:,:,0]=np.clip(L+g('amt',1.0)*(L-cv2.GaussianBlur(L,(0,0),g('s',4)))*w,0,255)
new=cv2.cvtColor(np.round(lab).astype(np.uint8),cv2.COLOR_LAB2BGR);out=np.where((w>1e-3)[...,None],new,tex)  # untouched texels bit-exact
cv2.imwrite(dst,out);cv2.imwrite(dst.replace('.png','_mask.png'),(w*255).astype(np.uint8))
print('BROWSHARP texels',int((w>.5).sum()))
