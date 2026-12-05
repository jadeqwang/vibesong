# calib.py RENDERDIR [damp] : per-height outline error (drawing - model) from the front + two profile renders -> accumulates into corr.json (read by gen.py)
import sys, cv2, os; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *
sys.path.insert(0,W+'/metric'); from refprep import masks
D=sys.argv[1]; damp=float(sys.argv[2]) if len(sys.argv)>2 else 0.8
zz=np.linspace(1.37,1.63,27)
def ext(v):
    a=~masks(cv2.imread(f'{R2}/{v}.png'))['bg']; b=~masks(cv2.imread(f'{D}/{v}.png'))['bg']; c=cam(v); out=[]
    for z in zz:
        py=int(round(proj(c,np.array([[0,0,z]]))[0,1])); r=[]
        for m in (a,b):
            xs=np.nonzero(m[py-1:py+2].any(0))[0]; P=unproj(c,[xs.min(),xs.max()],[py,py]); r.append(P)
        out.append(r)
    return np.array(out)     # (nz, 2[ref,model], 2[left,right px], 3)
f=ext('head_front'); pr=ext('head_profile_r'); pl=ext('head_profile_l')
dL=f[:,0,0,0]-f[:,1,0,0]; dR=f[:,0,1,0]-f[:,1,1,0]        # x of the left / right outline: ref - model
dxs=(dR-dL)/2; dxo=(dR+dL)/2
back=lambda e:(np.max(e[:,0,:,1],1)-np.max(e[:,1,:,1],1)); front=lambda e:(np.min(e[:,0,:,1],1)-np.min(e[:,1,:,1],1))
dyb=(back(pr)+back(pl))/2; dyf=(front(pr)+front(pl))/2; dyf=np.where(zz>1.535,dyf,0.0)     # below the forelock the front outline is the face
med=lambda v:np.convolve(np.pad(v,2,mode='edge'),np.ones(5)/5,'valid')
new=dict(z=zz.tolist(),dxs=med(dxs),dxo=med(dxo),dyb=med(dyb),dyf=med(dyf))
p=H3+'/corr.json'; old=json.load(open(p)) if os.path.exists(p) else None
for k in ('dxs','dxo','dyb','dyf'):
    new[k]=(np.array(old[k]) if old else 0)+damp*np.clip(new[k],-0.012,0.012); new[k]=new[k].tolist()
json.dump(new,open(p,'w'))
print('residual mm (this render): xs %.1f off %.1f back %.1f front %.1f (mean abs)'%tuple(1000*np.mean(np.abs(v)) for v in (dxs,dxo,dyb,dyf)))
