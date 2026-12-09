"""Reference, posed rig landmarks and registered Godot masks at native turnaround scale."""
from stance import *
import cv2, argparse
NAMES=['Front','Three-quarter','Profile','Back']
DRAW=HERE.parents[3]/'assets/concepts/charlie_turn_r1/body_turn.png'
draw=cv2.imread(str(DRAW))
def class_id(im):
    B,G,R=im.astype(int).transpose(2,0,1);m=np.zeros(B.shape,np.uint8)
    m[(B<15)&(np.minimum(G,R)-B>12)]=2
    m[(R<15)&(np.minimum(G,B)-R>12)]=3
    m[(G<15)&(np.minimum(R,B)-G>9)]=4
    m[(m==0)&(R-G>12)&(G-B>7)]=1;m[:210][m[:210]==2]=0
    return m
def loadmask(folder,i):
    return class_id(cv2.imread(str(folder/f'id_xcc_body_p{i}.png')))
def pixels(folder,i):
    return cv2.imread(str(folder/f'xcc_body_p{i}.png'))
def comp(m):
    count,ids,stats,cen=cv2.connectedComponentsWithStats(m.astype('uint8'),8)
    return [ids==j for j in sorted(range(1,count),key=lambda j:cen[j,0]) if stats[j,4]>350]
def metrics(r,m,i):
    def iou(a,b):return round(float((a&b).sum()/(a|b).sum()),4)
    def row(m,y):return list(map(int,np.flatnonzero(m[y])[[0,-1]])) if m[y].any() else []
    boot=m==4;rb=r==4;bc=comp(boot)
    def sole(m):
        return np.where(m,np.arange(m.shape[0])[:,None],-1).max(0)
    a,b=sole(boot),sole(rb);ok=(a>=0)&(b>=0)
    return dict(sil=iou(m[600:]>0,r[600:]>0),jean=iou(m[600:]==3,r[600:]==3),boot=iou(boot,rb),tee=iou(m==2,r==2),boot_area=int(boot.sum()),sole_mae=round(abs(a[ok]-b[ok]).mean(),2),sole_rows=[int(np.where(b)[0].max()) for b in bc],sole_centers=[round(np.where(b)[1].mean(),1) for b in bc],jeans740=[int(b-a+1) for a,b in spans(m[740]==3)],chest320=row(m==2,320),belly380=row(m==2,380),skin_legs=int((m[600:]==1).sum()))
def landmarks(src,shots,folder,i):
    sh=shots[i]
    d=glbpose.load(str(src),meshes=['suit04_jeans','boots_work','CharlieCap','Body'])
    js=glbpose.joint_pos(d,sh['pose'])
    inf={s:dict(knee_angle=round(float(bend(js,s)),2),knee_uv=np.round(proj(js[s+'Leg'],sh),1).tolist(),ankle_uv=np.round(proj(js[s+'Foot'],sh),1).tolist(),ankle_y=round(js[s+'Foot'][1],4),thigh_m=round(np.linalg.norm(js[s+'Leg']-js[s+'UpLeg']),4),shin_m=round(np.linalg.norm(js[s+'Leg']-js[s+'Foot']),4)) for s in sides}
    parts=glbpose.posed(d,sh['pose']);cap=next(v[f].reshape(-1,3) for n,mat,v,f in parts if n=='CharlieCap')
    # Chin silhouette reference in 3D: lowest forward-facing exposed face point near midline.
    n,mat,v,f=next(p for p in parts if p[0]=='Body' and p[1]=='JadeSkinPaint');v=v[np.unique(f)]
    chin=v[(abs(v[:,0])<.023)&(v[:,2]>.055)&(v[:,1]>1.34)]
    chin=chin[np.argmin(chin[:,1])]
    cap_top=round(float(proj(cap,sh)[:,1].min()),1)
    m=loadmask(folder,i);crotch=None
    for y in range(535,700):
        # white gap only, continuous in next five rows, robust to IDs subdividing the jeans.
        if all(len(spans(m[z]==3))==2 and np.diff(np.array(spans(m[z]==3)).flatten())[1]>2 for z in range(y,y+5)):
            crotch=y;break
    vv=next(v for n,mat,v,f in parts if n=='boots_work')
    return dict(joints=inf,cap_top=cap_top,chin_uv=np.round(proj(chin,sh),1).tolist(),chin_bind=chin.round(4).tolist(),crotch=crotch,sole_y=[round(float(vv[d['meshes']['boots_work'][0]['V'][:,0]*sign>0,1].min()),5) for sign in [-1,1]])
def analyze(tag,outdir):
    old=C7/'body/r_oc75'; new=HERE/outdir
    ss=json.loads((HERE/f'build/{tag}_views.json').read_text())
    out={}
    for i in range(4):
        r=ref[i];m=loadmask(new,i)
        dd={name:metrics(r,mm,i) for name,mm in [('drawing',r),('oc7',loadmask(old,i)),('ac9',m)]}
        for nm,gl,sh,fd in [('oc7',GLB,views,old),('ac9',HERE/f'build/{tag}.glb',ss,new)]:
            dd[nm].update(landmarks(gl,sh,fd,i))
        b=pixels(old,i);a=pixels(new,i)
        dd['above_row_220']=int((a[:220]!=b[:220]).any(2).sum())
        out[NAMES[i]]=dd
    (HERE/f'build/{tag}_measurements.json').write_text(json.dumps(out,indent=1,default=float)+'\n')
    for i,d in out.items():
        print(i, {k:[d[n][k] for n in ['drawing','oc7','ac9']] for k in ['sil','jean','boot','sole_mae','sole_rows','tee','chest320','belly380']})
if __name__=='__main__':analyze(*sys.argv[1:])
