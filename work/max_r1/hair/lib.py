# max hair shared helpers (numpy only; importable from Blender python). Cameras = solved ortho shots of metric/out/m1/shots.json (+ derived back view)
import numpy as np, json, os
W='/home/jade/Documents/vibesong/work/max_r1'; HD=W+'/hair'; R2='/home/jade/Documents/vibesong/assets/concepts/max_turn_r1'
V5=['head_front','head_q34_l','head_q34_r','head_profile_l','head_profile_r']
V8=V5+['head_q34_high','head_q34_low','head_high_front']
VALL=V8+['head_back']
SH={s['name']:s for s in json.load(open(W+'/metric/out/m1/shots.json'))}
_f=SH['head_front']; SH['head_back']=dict(_f,name='head_back',yaw=_f['yaw']+180.0,roll=-_f['roll'])
if os.path.exists(HD+'/out/backcam.json'): SH['head_back']=json.load(open(HD+'/out/backcam.json'))   # fitted by fitback.py (scale 1.02, +8 mm)
def cam(sh):
    if isinstance(sh,str): sh=SH[sh]
    y=np.radians(sh['yaw']); p=np.radians(sh.get('pitch',0)); d=np.array([np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p)])
    up=np.array([0,1.,0]); r=np.cross(up,d); r/=np.linalg.norm(r); u=np.cross(d,r)
    a=np.radians(sh.get('roll',0)); r2=r*np.cos(a)+u*np.sin(a); u2=-r*np.sin(a)+u*np.cos(a)
    return dict(t=np.array(sh['target']),r=r2,u=u2,d=d,S=sh['ortho'])
def b2g(v): v=np.asarray(v); return np.stack([v[...,0],v[...,2],-v[...,1]],-1)
def g2b(v): v=np.asarray(v); return np.stack([v[...,0],-v[...,2],v[...,1]],-1)
def proj(c,vb,res=1024):
    g=b2g(vb)-c['t']; return np.stack([res/2+g@c['r']/c['S']*res, res/2-g@c['u']/c['S']*res, g@c['d']],-1)
def camdir_b(c): return g2b(c['d'])   # Blender-frame unit vector from the subject toward the camera
