# hair3 shared helpers (numpy/cv2 only; importable from Blender python)
import numpy as np, json, os
W='/home/jade/Documents/vibesong/work/jade_r15'; H3=W+'/hair3'; R2='/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'
V5=['head_front','head_q34_l','head_q34_r','head_profile_l','head_profile_r']
V7=V5+['head_q34_high','head_q34_low']
SH={s['name']:s for s in json.load(open(os.environ.get('SHJSON',W+'/build/h9_shots.json')))}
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
def unproj(c,px,py,depth=0.0,res=1024):
    g=c['t']+np.outer((np.asarray(px,float)-res/2)*c['S']/res,c['r'])-np.outer((np.asarray(py,float)-res/2)*c['S']/res,c['u'])+np.outer(np.broadcast_to(depth,np.shape(px)).astype(float),c['d'])
    return g2b(g)
