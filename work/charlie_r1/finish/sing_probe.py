from pathlib import Path
import sys,numpy as np,cv2,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'tmp/o7'))
from mras import posed,proj,rast
import r15lib
r15lib.DEV="cpu"
tag=sys.argv[1]
d=np.load(root/f'build/{tag}_base.npz');T=d['Body/tri'];m=d['Body/tri_mat']
rows=[]
for shot in json.load(open(root/f'build/{tag}_expr_shots.json')):
    v=shot['name']
    if not v.endswith('sing'):continue
    mp=np.load(root/f'metric/ref/{v}_mp.npy');c=np.round(mp[[13,14],:2].mean(0)).astype(int)
    x,y=c;box=(x-93,y-46,x+93,y+49);X,Y,U,W=box
    rf=cv2.imread(str(root.parents[1]/'assets/concepts/charlie_turn_r1'/(v+'.png')))[Y:W,X:U]
    im=cv2.imread(str(root/f'metric/out/{tag}/{v}.png'))[Y:W,X:U]
    P=posed(d,shot,'Body');px,dep=proj(P,shot);uv=px[T];a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0]
    sel=np.flatnonzero(a[:,0]*b[:,1]-a[:,1]*b[:,0]<0)
    idx=rast(px,dep,T[sel],box);idx=sel[np.maximum(idx,0)]
    mval=m[idx];pal=np.array([[0,120,235],[0,0,0],[0,0,0],[40,200,80],[140,80,210],[200,70,40],[80,90,120],[220,190,25],[60,35,45]],'uint8')
    rows.append(np.hstack([cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST) for a in [rf,im,pal[mval]]]))
    np.savez(root/f'finish/{v}_pick.npz',idx=idx,box=box)
cv2.imwrite(str(root/'finish/sing_probe.jpg'),np.vstack(rows))
