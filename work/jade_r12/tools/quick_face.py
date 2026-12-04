# CPU preview of the face warp (no GPU lock): front + 3/4 + side flat-shaded painter's render of the Face mesh after warp.F
import numpy as np, json, sys, os, importlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import warp
from PIL import Image, ImageDraw
R='/home/jade/Documents/vibesong/work/jade_r12'
T=np.load(f'{R}/base/uv/face_tris.npy'); names=json.load(open(f'{R}/base/uv/names.json'))
# file stores coords from the un-rotated probe? rebuild rotation check: nose should be at -y
P=T[:,7:16].reshape(-1,3,3).copy(); mat=T[:,0].astype(int)
if P[...,1].min()>-0.09: pass
Pw=warp.G(warp.F(P.reshape(-1,3))).reshape(-1,3,3)
col={'Face_00_SKIN':(250,222,200),'EyeWhite':(255,255,255),'EyeIris':(90,50,30)}
def view(yaw,S=640,scale=0.30,cz=1.47):
    im=Image.new('RGB',(S,S),(200,203,210)); d=ImageDraw.Draw(im)
    c,s=np.cos(np.radians(yaw)),np.sin(np.radians(yaw))
    X=Pw[...,0]*c+Pw[...,1]*s; D=-Pw[...,0]*s+Pw[...,1]*c; Z=Pw[...,2]
    n=np.cross(Pw[:,1]-Pw[:,0],Pw[:,2]-Pw[:,0]); n/= (np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
    nd=-(n[:,1]*c-n[:,0]*s)        # facing camera (camera at -y after yaw)
    order=np.argsort(-D.mean(1))
    for i in order:
        nm=names[mat[i]]; k=[k for k in col if k in nm]
        if not k: continue
        base=np.array(col[k[0]]); sh=0.72+0.28*max(nd[i],0) if k[0]=='Face_00_SKIN' else 1.0
        if k[0]=='Face_00_SKIN' and nd[i]<0: continue
        pts=[((X[i,j])/scale*S+S/2, (cz-Z[i,j])/scale*S+S/2) for j in range(3)]
        d.polygon(pts,fill=tuple((base*sh).astype(int)))
    return im
out=Image.new('RGB',(1920,640)); 
for i,y in enumerate((0,35,90)): out.paste(view(y),(i*640,0))
out.save(sys.argv[1] if len(sys.argv)>1 else f'{R}/out/quick_face.png')
