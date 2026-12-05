import numpy as np, json, cv2, sys
W='/home/jade/Documents/vibesong/work/jade_r15'; R2='/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'
sys.path.insert(0, W+'/metric')
V5=['head_front','head_q34_l','head_q34_r','head_profile_l','head_profile_r']
SH={s['name']:s for s in json.load(open(W+'/build/f6_shots.json'))}
def cam(sh):
    y=np.radians(sh['yaw']); p=np.radians(sh.get('pitch',0)); d=np.array([np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p)])
    up=np.array([0,1.,0]); r=np.cross(up,d); r/=np.linalg.norm(r); u=np.cross(d,r)
    a=np.radians(sh.get('roll',0)); r2=r*np.cos(a)+u*np.sin(a); u2=-r*np.sin(a)+u*np.cos(a)
    return dict(t=np.array(sh['target']),r=r2,u=u2,d=d,S=sh['ortho'])
def b2g(v): return np.stack([v[:,0],v[:,2],-v[:,1]],1)
def proj(c,vb,res=1024):
    g=b2g(vb)-c['t']; return np.stack([res/2+g@c['r']/c['S']*res, res/2-g@c['u']/c['S']*res, g@c['d']],1)  # px,py,depth(+ = toward camera)
def unproj_dir(c):  # blender-space direction toward camera
    d=c['d']; return np.array([d[0],-d[2],d[1]])
def ref_masks(v):
    return dict(np.load(f'{W}/metric/ref/{v}_masks.npz'))
def coverage(render_path, v):
    from refprep import masks
    im=cv2.imread(render_path); m=masks(im); F=ref_masks(v)['face']
    return float((F&m['face']).sum()/F.sum())
