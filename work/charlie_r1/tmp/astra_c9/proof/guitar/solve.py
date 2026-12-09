"""Fit actual c9 visible hand against the engine acoustic fretboard. Mesh and game files are read-only."""
from pathlib import Path
import json, sys, math, os
from functools import cached_property
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[5]
sys.path.insert(0,str(ROOT/'bakeoff/common/tools'))
import fretlib as L
import fret_solve as F

class VisibleArmGLB(L.Glb):
    """The release hand is in CharlieBody's XccArm primitive, not mesh 0 assumed by SkinHand."""
    def __init__(self, file):
        super().__init__(file)
        mesh=next(m for m in self.j['meshes'] if m['name']=='CharlieBody')
        arm=next(p for p in mesh['primitives'] if self.j['materials'][p['material']]['name']=='JadeSkinPaint_XccArm')
        self.j['meshes']=[dict(mesh,primitives=[arm])]
        faces=super().acc(arm['indices']).reshape(-1,3)
        ids, local=np.unique(faces, return_inverse=True)
        self.overrides={k: super(VisibleArmGLB,self).acc(k)[ids] for k in arm['attributes'].values()}
        self.overrides[arm['indices']]=local.ravel()
    def acc(self,i):
        if i in self.overrides: return self.overrides[i]
        return super().acc(i)
L.Glb=VisibleArmGLB
model=Path(sys.argv[1]).resolve()
h=L.SkinHand(model)
# Each digit's highest-forward surface vertex within its distal phalanx's influence,
# in the anatomical direction from its middle to distal joint.
for finger in L.FINGERS+['Thumb']:
    base='LeftHand'+finger
    a,b=(h.bind[base+str(k)][:3,3] for k in (2,3))
    direction=(b-a)/np.linalg.norm(b-a)
    ids=np.flatnonzero(h.W[:,h.chain.index(base+'3')]>.55)
    if not len(ids):raise ValueError(base)
    h.tips[finger]=ids[np.argmax((h.V[ids]-b)@direction)]
print('Hand skin',len(h.V),'faces',len(h.T),'tip anchors',h.tips,flush=True)
for key,i in h.tips.items(): print(key,np.round(h.V[i],4),h.W[i].max(),flush=True)
print('Rest/bind translations',h.rest_t['LeftHandIndex1'],np.linalg.solve(h.bind['LeftHand'],h.bind['LeftHandIndex1'])[:3,3],flush=True)
# Deduplicate GLB seam vertices to give one vote per location/influence pair.
_, keep, inv=np.unique(np.column_stack([h.V,h.W]).round(7),axis=0,return_index=True,return_inverse=True)
h.V=h.V[keep];h.W=h.W[keep];h.dom=h.W.argmax(1);h.T=inv[h.T];h.tips={f:inv[k] for f,k in h.tips.items()}
h.E=np.unique(np.sort(h.T[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
h.E_len=np.linalg.norm(h.V[h.E[:,0]]-h.V[h.E[:,1]],axis=1)
print('unique skin',len(h.V),'edges',len(h.E),flush=True)
base=ROOT/'engine/assets/fret'
get=lambda f:json.loads((base/f).read_text())
G=get('guitars.json')['acoustic']
chord=sys.argv[2]
ref_file=HERE/'tmp/ref.json'
if ref_file.exists(): ref=json.loads(ref_file.read_text()); ref={k:np.asarray(v) if isinstance(v,list) else v for k,v in ref.items()}
else:
    ref=F.arm_ref(ROOT/'bakeoff/godot/out/v6/godot.pose.json','charlie');ref['pole']=ref['E_mean']+[0.,-.03,0.]
    ref_file.write_text(json.dumps({k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in ref.items()}))
class MeshSolver(F.Solver):
    def __init__(self,*args):
        super().__init__(*args)
        vh=np.c_[h.V,np.ones(len(h.V))]
        self.pre=np.concatenate([(vh@h.ibm[b].T)*h.W[:,i,None] for i,b in enumerate(h.chain)],axis=1)
    def skin(self,Gl,idx=None):
        m=np.concatenate([Gl[b][:3,:].T for b in h.chain],axis=0)
        return (self.pre if idx is None else self.pre[idx])@m
    def _ls(self,x0,lb,ub,nfev):
        # Each continuation stage refines the previous optimum.
        return super()._ls(x0,lb,ub,min(nfev,45))
s=MeshSolver(h,G,get('chords.json')[chord],ref)
x=s.solve([(40,-10,-.01,0,-.3)], ramp=(.1,.45,1.0))
_,info,P,gl,ang=s.residuals(x,detail=True)
template=get(f'pose_charlie_acoustic_{chord}.json')
template.update(hand={'p':gl['LeftHand'][:3,3].tolist(),'q':F.mat_to_quat(gl['LeftHand'][:3,:3]).tolist()},
    bones={b:F.mat_to_quat(s.local_R(b,ang)).tolist() for b in h.chain[1:]},
    elbow_pole=info['elbow'].tolist(),elbow_swivel_deg=float(np.degrees(s.swivel)),angles_deg={b:list(map(float,v)) for b,v in ang.items()},
    sample_pts=F.sample_points(s,P),solved='Charlie c9 visible mesh fit',
    qa={'tips':{f:{'err_mm':info[f]['err_mm']} for f in s.press},'min_sdf_mm':float(1000*L.neck_sdf(G,P).min()),
        'palm_sdf_mm':info['palm_sdf_mm'],'wrist_flex_deg':info['wrist_flex'],'wrist_dev_deg':info['wrist_dev'],'reach_max_fraction':info['reach_frac']})
(HERE/f'pose_charlie_acoustic_{chord}.json').write_text(json.dumps(template,separators=(',',':'))+'\n')
print('done',template['qa'],flush=True)
