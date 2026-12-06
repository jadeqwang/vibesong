"""tmp/p9/boxgrain.py TAG IN.png OUT.png VIEW:x0,y0,x1,y1 [...] [amp=.015] [s1=1.5] [s2=5] [seed=12] [feather=12] (Opus cover 9)
Adds grain_o4-style luminance grain (same factor on B,G,R, clipped +-2 std, no freckles) only to the main-skin texels seen inside the
render boxes (review-shot perspective cameras, CPU raster), feathered. For the neck below the jaw, which neckclean left smoother than the face."""
import sys,json,numpy as np,cv2,torch
sys.path[:0]=['/home/jade/Documents/vibesong/work/charlie_r1/hair','/home/jade/Documents/vibesong/work/charlie_r1/tools'];from preview import render
import r15lib as lib;lib.DEV='cpu'
tag,src,dst=sys.argv[1:4];boxes=[a for a in sys.argv[4:] if ':' in a];o=dict(a.split('=') for a in sys.argv[4:] if '=' in a);g=lambda k,v:float(o.get(k,v))
d=np.load(f'build/{tag}_base.npz');V=d['Body/V'];T=d['Body/tri'];TL=d['Body/tri_loop'];UV=d['Body/loop_uv'];TM=d['Body/tri_mat']
S={q['name']:q for q in json.load(open('build/o510_shots.json'))}
tex=cv2.imread(src).astype(np.float32);H,W=tex.shape[:2];M=np.zeros((H,W),np.uint8)
for b in boxes:
    view,bx=b.split(':');x0,y0,x1,y1=map(int,bx.split(','))
    _,px,dep=lib.project(torch.tensor(V,dtype=torch.float32),lib.shot_to_cam(S[view]),1024)
    _,idx,bw=render(np.c_[px.numpy(),dep.numpy()].astype(np.float32),T,1024,1024)
    ids=idx[y0:y1,x0:x1];bb=bw[y0:y1,x0:x1];ok=ids>=0;ok[ok]&=TM[ids[ok]]==0
    t=ids[ok];b3=np.c_[1-bb[ok].sum(1),bb[ok]];uv=(UV[TL[t]]*b3[...,None]).sum(1)
    M[np.clip(((1-uv[:,1])*H).astype(int),0,H-1),np.clip((uv[:,0]*W).astype(int),0,W-1)]=1
M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));w=cv2.GaussianBlur(M.astype(np.float32),(0,0),g('feather',12));w=np.clip(w*1.5,0,1)
n=np.random.default_rng(int(g('seed',12))).standard_normal((H,W)).astype(np.float32);b=cv2.GaussianBlur(n,(0,0),g('s1',1.5))-cv2.GaussianBlur(n,(0,0),g('s2',5));b=np.clip(b/b.std(),-2,2)
out=tex*(1+g('amp',.015)*b*w)[...,None];out=np.where((w>1e-3)[...,None],out,tex)
cv2.imwrite(dst,np.clip(np.round(out),0,255).astype(np.uint8));print('BOXGRAIN texels',int((w>.5).sum()))
