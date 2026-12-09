"""make_hem.py SRC_TAG NEW_TAG A sig B phi sigb : tee front-hem drop (hem.Hem.deform) patched onto build/SRC_TAG.glb; views copied."""
import sys,json,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hem import *
from male.xcc_glb import GLB
src,new=sys.argv[1:3];p=[float(x) for x in sys.argv[3:8]]
B=HERE/'build';H=Hem(B/f'{src}.glb');V=H.deform(p)
def norm(v,f):
    _,inv=np.unique(np.round(v,6),axis=0,return_inverse=True);inv=inv.ravel()
    face=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n=np.zeros((inv.max()+1,3))
    for k in range(3):np.add.at(n,inv[f[:,k]],face)
    return (n/np.maximum(1e-10,np.linalg.norm(n,axis=1,keepdims=True)))[inv]
b=GLB(str(B/f'{src}.glb'))
pr=next(m for m in b.J['meshes'] if m['name']=='suit04_tee')['primitives'];assert len(pr)==1
at=pr[0]['attributes'];old=b.get(at['POSITION']).astype(np.float64);assert np.allclose(old,H.tee['V'],atol=1e-6)
F_=H.tee['F'];n=b.get(at['NORMAL'])+norm(V,F_)-norm(old,F_);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
b.put(at['POSITION'],V);b.put(at['NORMAL'],n);b.save(str(B/f'{new}.glb'))
shutil.copy(B/f'{src}_views.json',B/f'{new}_views.json')
print('ok',new,'moved',int((abs(V-old).max(1)>1e-6).sum()),'max mm',round(float(abs(V-old).max())*1e3,1))
