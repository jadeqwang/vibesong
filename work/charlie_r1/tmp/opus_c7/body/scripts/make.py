"""make.py TAG FIT.json [--hem HEM.json] : build build/TAG.glb (boot geometry g) + build/TAG_views.json (pose deltas U)."""
import sys,json,copy,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bf import *
from male.xcc_glb import GLB
ap=argparse.ArgumentParser();ap.add_argument('tag');ap.add_argument('fit');ap.add_argument('--src',default=str(A4/'build/ac4z.glb'))
ap.add_argument('--nogeom',action='store_true');ap.add_argument('--nopose',action='store_true');ap.add_argument('--jeans',default=None)
a=ap.parse_args()
fit=json.loads(Path(a.fit).read_text()) if a.fit!='none' else dict(g=[1,1,0,1],U={})
M=Model();F=Fitter(M)
B=HERE/'build';B.mkdir(exist_ok=True)
def norm(v,f):
    _,inv=np.unique(np.round(v,6),axis=0,return_inverse=True);inv=inv.ravel()
    face=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n=np.zeros((inv.max()+1,3))
    for k in range(3):np.add.at(n,inv[f[:,k]],face)
    return (n/np.maximum(1e-10,np.linalg.norm(n,axis=1,keepdims=True)))[inv]
b=GLB(a.src)
def patch(name,new,F_):
    pr=next(m for m in b.J['meshes'] if m['name']==name)['primitives'];assert len(pr)==1
    at=pr[0]['attributes'];old=b.get(at['POSITION']).astype(np.float64)
    assert np.allclose(old,M.boot['V'] if name=='boots_work' else M.jean['V'],atol=1e-6)
    n=b.get(at['NORMAL'])+norm(new,F_)-norm(old,F_);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
    b.put(at['POSITION'],new);b.put(at['NORMAL'],n)
g=fit['g']
if not a.nogeom and np.any(np.abs(np.array(g[:5])-[1,1,0,1,1][:len(g[:5])])>1e-9):
    patch('boots_work',F.geom(g),M.boot['F'])
if len(g)>5 and g[5]!=0 and not a.nogeom:
    patch('suit04_jeans',F.jeans(g,full=True),M.jean['F'])
b.save(str(B/f'{a.tag}.glb'))
views=json.loads((A4/'build/ac4z_views.json').read_text())
bc=[s for s in views if s['name']=='bootclose_p0'][0]
p1=[s for s in views if s['name']=='xcc_body_p1'][0]
extra=copy.deepcopy(bc);extra.update(name='bootclose_p1',yaw=p1['yaw'],pitch=p1['pitch'],roll=p1['roll']);extra['target']=[p1['target'][0],.06,p1['target'][2]]
views.append(extra)
for s in views:
    i=int(s['name'][-1])
    u=fit['U'].get(str(i),fit['U'].get(i))
    if u is not None and not a.nopose:
        s['pose']=F.pose(i,np.asarray(u)) if i==int(s['name'][-1]) else s['pose']
        # F.pose starts from the ac4z turnaround pose of view i; bootclose shares it
Path(B/f'{a.tag}_views.json').write_text(json.dumps(views,indent=1))
print('ok',a.tag)
