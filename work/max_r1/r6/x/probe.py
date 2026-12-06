# r6/x/probe.py TAG : mesh ear centre (projected) vs drawn ear centre in both profiles, px and mm; also 3/4 + front ear centre for reference
import sys; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
TAG=sys.argv[1]; st=dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S=Scene(f'{W15}/build/r13d_base.npz'); b=S.D['Body']; Vb=T(st['Vb'])
DRAWN={'head_profile_l':(622,445),'head_profile_r':(450,445)}; wE=b['w_ears']
for v in ('head_profile_l','head_profile_r','head_front','head_q34_l','head_q34_r'):
    p=T(st['cam_'+v]); B=cam_basis(p[0],p[1],p[2]); tgt=T(st['camt_'+v])+p[4]*B[0]+p[5]*B[1]; cam=dict(yaw=p[0],pitch=p[1],roll=p[2],size=torch.exp(p[3]),target=tgt)
    ppm=1024/float(cam['size'])/1000
    for s in (1,-1):
        em=torch.as_tensor(wE>0.5,device=Vb.device)&((Vb[:,0]*s)>0); _,pe,_=project(Vb[em],cam,1024); mc=pe.mean(0).cpu().numpy()
        c3=Vb[em].mean(0).cpu().numpy()
        extra=''
        if v in DRAWN and ((s>0)==v.endswith('_l')): d=np.array(DRAWN[v])-mc; extra=f' drawn-mesh px {d.round(1)} mm {(d/ppm).round(1)}'
        print(v,'side',s,'mesh ear px',mc.round(1),'3D',(c3*1000).round(1),extra)
