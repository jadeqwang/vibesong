"""tmp/collab_ear/idmap.py GLB SHOTS.json NAME OUT.jpg [ORBDIR] : diagnose a junction glitch. Panels at the shot's res:
render (from ORBDIR) | primitive id colours (Body skin prims; hair not drawn) | raw albedo (unlit texture) | profile vertex gain (TEXCOORD_1.xy,TEXCOORD_2.x = gain/2)
Also saves OUT.npz (prim id, tri id, bary) for pixel queries."""
import sys,json,cv2,io,numpy as np
sys.path.insert(0,'/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_ear'); sys.path.insert(0,'/home/jade/Documents/vibesong/work/charlie_r1/tmp/p13m')
from topo import load,acc,prims
from lib import proj,zbuf
glb,shots,name,out=sys.argv[1:5]; orb=sys.argv[5] if len(sys.argv)>5 else None
sh=next(s for s in json.load(open(shots)) if s['name']==name); res=sh['res'][0]
j,b,_=load(glb); PR=prims(j); names=[n for n in PR if n.startswith('JadeSkinPaint')]
COL={'JadeSkinPaint':(200,200,200),'JadeSkinPaint_Pinna':(0,0,255),'JadeSkinPaint_Neck':(0,200,0),'JadeSkinPaint_Decal':(255,0,0),'JadeSkinPaint_Nose':(0,255,255),'JadeSkinPaint_Lip':(255,0,255)}
def tex(n):
    m=next(x for x in j['materials'] if x['name']==n); s=j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']; bv=j['bufferViews'][j['images'][s]['bufferView']]; o=bv.get('byteOffset',0)
    return cv2.imdecode(np.frombuffer(bytes(b[o:o+bv['byteLength']]),np.uint8),cv2.IMREAD_COLOR)
P=[];T=[];pid=[];UV=[];G=[];off=0;TX={}
for k,n in enumerate(names):
    p=PR[n]; a=p['attributes']; Pn=acc(j,b,a['POSITION']); I=acc(j,b,p['indices']).reshape(-1,3).astype(int)
    P.append(Pn);T.append(I+off);pid+= [k]*len(I);UV.append(acc(j,b,a['TEXCOORD_0']))
    g=np.c_[acc(j,b,a['TEXCOORD_1']),acc(j,b,a['TEXCOORD_2'])[:,:1]] if 'TEXCOORD_1' in a else np.full((len(Pn),3),.5); G.append(g); off+=len(Pn)
P=np.vstack(P);T=np.vstack(T);pid=np.array(pid);UV=np.vstack(UV);G=np.vstack(G)
px,dep=proj(P,sh,res); ib,bc,zb=zbuf(px,dep,T,(0,0,res,res)); ok=ib>=0
idim=np.full((res,res,3),40,np.uint8); alb=idim.copy(); gn=idim.copy()
tri=T[ib.clip(0)]; uv=(UV[tri]*bc[...,None]).sum(2); gg=(G[tri]*bc[...,None]).sum(2)
for k,n in enumerate(names):
    m=ok&(pid[ib.clip(0)]==k)
    if not m.any(): continue
    idim[m]=COL.get(n,(120,60,160))
    t=TX.setdefault(n,tex(n)); H,W=t.shape[:2]; u=uv[m]; x=(u[:,0]%1*W).astype(int).clip(0,W-1); y=(u[:,1]%1*H).astype(int).clip(0,H-1); alb[m]=t[y,x]
gn[ok]=(gg[ok][:,::-1]*255).clip(0,255)  # rgb gain/2 -> bgr
pan=[idim,alb,gn]
if orb: pan=[cv2.imread(f'{orb}/{name}.png')]+pan
for im,l in zip(pan,['render','prim id (grey skin, red pinna, green neck, blue decal)','albedo','prof gain/2'][-len(pan):]): cv2.putText(im,l,(5,res-8),0,.5,(255,255,255),1,cv2.LINE_AA)
cv2.imwrite(out,np.vstack([np.hstack(pan[:2]),np.hstack(pan[2:])]) if len(pan)==4 else np.hstack(pan),[cv2.IMWRITE_JPEG_QUALITY,93])
np.savez_compressed(out[:-4]+'.npz',ib=ib,bc=bc.astype(np.float32),pid=np.where(ok,pid[ib.clip(0)],-1),uv=uv.astype(np.float32))
print(names)
