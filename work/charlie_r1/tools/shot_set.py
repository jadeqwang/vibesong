"""Keep the same expression target across views. Solve a rigid camera and one expression weight against Charlie landmarks."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
root=Path(__file__).resolve().parents[1]
src,tag=sys.argv[1:3]
out=root/'build'
views=json.loads((out/f'{src}_shots.json').read_text())
expr=json.loads((out/f'{src}_expr_shots.json').read_text())
views=[v for v in views if v['name']!='head_front_blink']
byname={s['name']:s for s in views}
base=np.load(out/f'{src}_base.npz')
tri=base['Body/tri']; pos=base['Body/V']; delta=base['Body/keys']-base['Body/keys'][0]
names=list(base['Body/key_names']);att=np.load(out/'r13d_att.npz');ind=tri[att['tri']]; bc=att['bary'][:,:,None]
def to_shot(view,seed,key=None):
    shot=byname[seed].copy();t=np.array(shot['target'])
    P=(pos[ind]*bc).sum(1);D=(delta[names.index(key)][ind]*bc).sum(1) if key else np.zeros_like(P)
    target=np.load(root/f'metric/ref/{view}_mp.npy')[:,:2]
    # Skip the view-dependent face oval. For near-profile faces the back rim is self-occluded.
    mask=att['valid'].copy();mask[468:]=False
    mask[[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]]=False
    p0=np.array([shot['yaw'],shot['pitch'],shot['roll'],shot['ortho'],0,0,1])
    def basis(p):
        y,a,r=np.deg2rad(p[:3]); d=np.array([np.sin(y)*np.cos(a),np.sin(a),np.cos(y)*np.cos(a)])
        x=np.cross([0,1,0],d);x/=np.linalg.norm(x);u=np.cross(d,x)
        return np.stack([np.cos(r)*x+np.sin(r)*u,-np.sin(r)*x+np.cos(r)*u,d])
    def res(p):
        q=(P+D*p[6]-t)@basis(p).T
        uv=(q[:,:2]-p[4:6])*np.array([1024,-1024])/p[3]+512
        return np.r_[(uv[mask]-target[mask]).ravel(),(p[6]-1)*12]
    lo=p0+[-15,-18,-10,-.11,-.13,-.13,-.70];hi=p0+[15,18,10,.11,.13,.13,.50]
    p=least_squares(res,p0,bounds=(lo,hi),loss='soft_l1',f_scale=3).x; B=basis(p)
    shot.update(name=view,yaw=p[0],pitch=p[1],roll=p[2],ortho=p[3],target=(t+p[4]*B[0]+p[5]*B[1]).tolist(),shapes={key:float(p[6])} if key else {})
    return shot
expr.extend([to_shot('head_q34_smile','head_q34_l','x_smile'),to_shot('head_q34_sing','head_q34_l','x_sing')])
bare=to_shot('head_front_nocap','head_front');bare['shapes']={'HatOff':1.}
back=dict(byname['head_front'],name='head_back',yaw=180,pitch=0,roll=0,gaze=[0,0],target=[0,1.434,0])
extras=[bare,back,dict(byname['head_front'],name='blink_control_open'),dict(byname['head_front'],name='blink_control_closed',shapes={'x_blink':1}),dict(byname['head_front'],name='blink_control_MH',shapes={'u_eye-left-closure':1,'u_eye-right-closure':1})]
for suffix,items in [('shots',views),('expr_shots',expr),('extra_shots',extras)]:
    (out/f'{tag}_{suffix}.json').write_text(json.dumps(items,indent=1))
