"""Measure the core interlock with the nape/crown envelope on a 2 mm XY grid."""
import json
from pathlib import Path
import numpy as np
import trimesh
from lib3d import cams, LM
def report(hp,pens):
    h=dict(np.load(hp));v=h['V'];f=h['F'];r=h['region']
    i=np.flatnonzero(r==4)[0];end=i+86*120
    core=trimesh.Trimesh(v,f[(f>=i).all(1)&(f<end).all(1)],process=False)
    scalp=trimesh.Trimesh(v,f[(r[f]!=4).all(1)],process=False)
    x,y=np.meshgrid(np.arange(-.08,.081,.002),np.arange(1.47,1.69,.002))
    origins=np.c_[x.ravel(),y.ravel(),np.full(x.size,-.30)]
    rays=np.tile([0.,0.,1.],(len(origins),1))
    def hit(mesh,back=False):
        o=origins.copy();d=rays
        if back:o[:,2]=.3;d=-rays
        pts,ids,_=mesh.ray.intersects_location(o,d,multiple_hits=False)
        z=np.full(len(o),np.nan);z[ids]=pts[:,2];return z
    c0,c1=hit(core),hit(core,True);s0,s1=hit(scalp),hit(scalp,True)
    inter=np.minimum(c1,s1)-np.maximum(c0,s0)
    overlap=np.isfinite(inter)&(inter>.001)
    lower=origins[:,1]<(v[i:end,1].min()+v[i:end,1].max())/2
    knot=v[r==4]
    result={'lower_core_columns':int(np.sum(lower&np.isfinite(c0))),
            'lower_columns_overlapping_by_1mm':int((lower&overlap).sum()),
            'median_depth_lower_intersection_mm':float(np.median(inter[lower&overlap])*1000)}
    pens=json.loads(Path(pens).read_text())
    result['profile_cap_rise_above_knot_H']={}
    for view in ['head_profile_l','head_profile_r']:
        cam=cams.cam(view);top=cam.project(knot)[0][:,1].min()
        H=LM[view]['chin']-LM[view]['top']
        result['profile_cap_rise_above_knot_H'][view]={col:round(float((top-cam.project(pens[col]['cap'])[0][0,1])/H),4) for col in ['pink','blue']}
    return result
if __name__=='__main__':
    result={t:report(d+'/hair_'+t+'.npz',d+'/pens_'+t+'.json') for t,d in [('f','../3d_astra_f/out'),('h','out')]}
    print(result);Path('out/seat.json').write_text(json.dumps(result,indent=2))
