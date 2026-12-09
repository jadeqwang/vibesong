"""Profile-specific complementary checks. Ear coverage uses a fixed patch of the unedited head."""
import json
from pathlib import Path
import numpy as np
from lib3d import GLB,CORE,load_mesh,cams,raster

bv,bf=load_mesh(GLB(CORE),'Body')
bf=bf[bv[bf][:,:,1].min(1)>1.25]
mid=bv[bf].mean(1)
ear=(abs(mid[:,0])>.084)&(mid[:,1]>1.424)&(mid[:,1]<1.491)&(mid[:,2]<.036)&(mid[:,2]>-.036)
res={}
for tag,folder in [('b','../3d_astra/out'),('i','../3d_opus_i/out'),('j','out')]:
    stem='final' if tag=='b' else tag
    h=np.load(Path(folder)/('hair_'+stem+'.npz'))
    p=json.loads((Path(folder)/('pens_'+stem+'.json')).read_text())
    v,f=h['V'],h['F']
    knot=(h['region']==(2 if tag=='b' else 4))[f].all(1)
    out={}
    for side in ('l','r'):
        view='head_profile_'+side
        c=cams.cam(view)
        ell=[(bv,bf[~ear],1),(bv,bf[ear],2)]
        bare=raster(ell,view)
        full=raster(ell+[(v,f,3)],view)
        hair=raster([(v,f[~knot],1)],view)>0
        ball=raster([(v,f[knot],1)],view)>0
        hi,wi=np.ptp(np.argwhere(ball),axis=0)+1
        cap=[np.array(p[k]['cap']) for k in ('pink','blue')]
        directions=[np.array(p[k]['dir']) for k in ('pink','blue')]
        proj=np.stack([c.x,c.y])
        t=np.linalg.solve(proj@np.stack([directions[0],-directions[1]]).T,proj@(cap[1]-cap[0]))
        uv=np.rint(c.project(cap[0]+directions[0]*t[0])[0][0]).astype(int)
        delta=(proj@np.stack(directions).T).T
        delta/=np.linalg.norm(delta,axis=1,keepdims=True)
        angle=np.degrees(np.arccos(np.clip(delta[0]@delta[1],-1,1)))
        out[side]=dict(scalp_projected_px=int(hair.sum()),knot_axis_aligned_w_over_h=round(float(wi/hi),3),
            ear_patch_px=int((bare==2).sum()),covered_ear_px=int(((bare==2)&(full==3)).sum()),
            projected_cross_xy=uv.tolist(),cross_in_knot_silhouette=bool(ball[uv[1],uv[0]]),
            projected_shaft_angle_deg=round(float(angle),1))
    res[tag]=out
Path('out/profile_checks.json').write_text(json.dumps(res,indent=2))
