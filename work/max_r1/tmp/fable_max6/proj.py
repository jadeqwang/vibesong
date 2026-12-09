"""World (posed standing) -> registered drawing pixels for the four body cameras."""
import json,numpy as np,cv2,functools
from pathlib import Path
CAMS={c['name']:c for c in json.load(open(Path(__file__).parent/'../astra_body/audit/ab2/body_cam.json'))}
AZ={'front':'000','q34':'024','side':'085','back':'180'}
@functools.lru_cache(None)
def regs():
    from am_standing import registered
    return {v:reg for v,d,im,m,reg in registered(str(Path(__file__).parent/'../astra_max5/audit/om42a/basebody'))}
def basis(v):
    c=CAMS['body_y+'+AZ[v]];pos=np.array(c['pos']);tg=np.array(c['target']);f=tg-pos;f/=np.linalg.norm(f)
    r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f)
    a=np.radians(c['roll']);r2=r*np.cos(a)+u*np.sin(a);u2=-r*np.sin(a)+u*np.cos(a)
    return tg,r2,u2,f
def project(X,v,reg=None):
    tg,r,u,f=basis(v);s=1024/1.85;d=np.asarray(X)-tg
    px=np.stack([384+d@r*s,512-d@u*s],-1)
    k,dx,dy=reg or regs()[v];return px*k+[dx,dy]
if __name__=='__main__':
    from am_standing import registered,art
    z=np.load('tmp/probe.npz');P=z['P'];arm=np.unique(z['arm'])
    rows=[]
    for v,d,im,m,reg in registered('../astra_max5/audit/om42a/basebody'):
        p=project(P,v,reg);q=np.round(p).astype(int);ok=(q[:,0]>=0)&(q[:,0]<m.shape[1])&(q[:,1]>=0)&(q[:,1]<m.shape[0])
        inside=m[q[ok,1],q[ok,0]].mean();print(v,reg,'shirt verts inside mask',inside.round(4))
        cx=int(np.mean(np.where(d[282])[0][[0,-1]]));box=np.s_[190:400,cx-150:cx+150]
        a=art.copy();b=im.copy()
        for img in (a,b):
            for i in arm:
                cv2.circle(img,tuple(q[i]),1,(0,0,255),-1)
        rows.append(np.hstack([cv2.resize(a[box],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC),cv2.resize(b[box],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)]))
        cv2.imwrite(f'look/ov_{v}.jpg',rows[-1])
