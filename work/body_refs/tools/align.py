# Head / neck / shoulder / pelvis alignment of a glb in rest pose (glTF: x = character's left(+)/right, y up, z forward).
# usage: align.py TAG GLB [bodymeshes comma]   -> prints mm offsets; appends to align.json
import sys, json, numpy as np
sys.path.insert(0, __file__.rsplit('/',1)[0]); from glbload import GLB
tag, glb = sys.argv[1], sys.argv[2]; meshes = (sys.argv[3] if len(sys.argv)>3 else 'Body').split(',')
g = GLB(glb); skin = g.J['skins'][0]; names = [g.J['nodes'][j]['name'] for j in skin['joints']]
ibm = g.get(skin['inverseBindMatrices']).reshape(-1,4,4).astype(float); J = {n: np.linalg.inv(m.T)[:3,3] for n, m in zip(names, ibm)}
Ps=[]; Hw=[]
for mn in meshes:
    m=[m for m in g.J['meshes'] if m['name']==mn][0]
    for pr in m['primitives']:
        P=g.get(pr['attributes']['POSITION']).astype(float); Jt=g.get(pr['attributes']['JOINTS_0']); Wt=g.get(pr['attributes']['WEIGHTS_0']).astype(float)
        hi=names.index('Head'); hw=(Wt*(Jt==hi)).sum(1)
        Ps.append(P); Hw.append(hw)
P=np.vstack(Ps); hw=np.concatenate(Hw)
def sec(y, d=0.004, xmax=0.13):
    s=(np.abs(P[:,1]-y)<d)&(np.abs(P[:,0])<xmax)
    q=P[s]; return np.array([(q[:,0].min()+q[:,0].max())/2, y, (q[:,2].min()+q[:,2].max())/2]), q
H=P[hw>0.99]; top=P[:,1].max()
headc=(H.min(0)+H.max(0))/2            # bbox centre of the rigid head (no hair)
# ear: lateral-most head-locked points near ear height -> mean of the 2% most lateral on each side
ear_y=None
lat=np.abs(H[:,0]); k=lat>np.quantile(lat,0.98); ear=H[k].mean(0); ear[0]=0
out=dict(head_c=headc, ear=ear)
# neck sections: centre-of-bbox at chin level - 1 cm, mid-neck, neck base (Neck joint height)
yN=J['Neck'][1]; yH=J['Head'][1]
out['neck_top']=sec(yH-0.01, xmax=0.07)[0]; out['neck_base']=sec(yN, xmax=0.09)[0]
out['sh_joint']=(J['LeftArm']+J['RightArm'])/2
out['chest']=sec(J['LeftArm'][1]-0.08, xmax=0.16)[0]       # torso section 8 cm below the shoulder joints (arms are out in T-pose)
out['pelvis']=(J['LeftUpLeg']+J['RightUpLeg'])/2
out['ankle']=(J['LeftFoot']+J['RightFoot'])/2
d={k:v.tolist() for k,v in out.items()}
nt, nb = out['neck_top'], out['neck_base']
d['neck_lean_fwd_deg']=float(np.degrees(np.arctan2(nt[2]-nb[2], nt[1]-nb[1])))
d['neck_lean_side_deg']=float(np.degrees(np.arctan2(nt[0]-nb[0], nt[1]-nb[1])))
ref=out['ankle']
for k in ('head_c','ear','neck_top','neck_base','sh_joint','chest','pelvis'):
    d[k+'_fwd_mm_vs_ankle']=round(1000*(out[k][2]-ref[2]),1); d[k+'_x_mm']=round(1000*out[k][0],1)
d['ear_fwd_of_shjoint_mm']=round(1000*(out['ear'][2]-out['sh_joint'][2]),1)
d['ear_fwd_of_pelvis_mm']=round(1000*(out['ear'][2]-out['pelvis'][2]),1)
d['headc_fwd_of_chest_mm']=round(1000*(out['head_c'][2]-out['chest'][2]),1)
d['shjoint_fwd_of_chest_mm']=round(1000*(out['sh_joint'][2]-out['chest'][2]),1)
d['chest_fwd_of_pelvis_mm']=round(1000*(out['chest'][2]-out['pelvis'][2]),1)
d['joints']={k:np.round(v,4).tolist() for k,v in J.items() if k in ('Hips','Spine','Spine1','Spine2','Neck','Head','LeftArm','RightArm','LeftUpLeg','RightUpLeg','LeftFoot','RightFoot')}
try: A=json.load(open('align.json'))
except Exception: A={}
A[tag]=d; json.dump(A,open("align.json","w"),indent=1,default=float)
for k,v in d.items():
    if k.endswith('mm') or k.endswith('deg'): print(tag,k,round(v,1))
