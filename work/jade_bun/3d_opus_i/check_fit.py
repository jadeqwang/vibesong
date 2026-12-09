"""Repeat fit_c2's line and back-camera tests on the actual replacement mesh."""
import json, sys
import numpy as np
import trimesh
from lib3d import cams
h=np.load(sys.argv[1]);v=h['V'];f=h['F']; p=json.load(open(''+__import__('os').environ.get('PENS','out/pens_f.json')+''))
hair=trimesh.Trimesh(v,f,process=False)
knot=trimesh.Trimesh(v,f[(h['region'][f]==4).all(1)],process=False)
back=cams.cam('head_back').z
def hits(mesh,cap,d):
    pts,_,_=mesh.ray.intersects_location([cap],[d])
    return np.sort((pts-cap)@d)
out={}
for col in ['pink','blue']:
    line=p[col];cap=np.array(line['cap']);d=np.array(line['dir'])
    kh=hits(knot,cap,d);hh=hits(hair,cap,d)
    xyz=np.array(line['cross_xyz'])
    if len(kh)>1:
        sample=cap+np.linspace(kh[0]+.010,kh[-1]-.010,7)[:,None]*d+back*.008
        _,ids,_=knot.ray.intersects_location(sample,np.tile(back,(7,1)))
        coverage=len(np.unique(ids))/7
    else: coverage=0.
    out[col]=dict(first_mm=1000*hh[0],tip_out_mm=1000*(line['length_m']-hh[-1]),span_mm=1000*(hh[-1]-hh[0]),
                  knot_span_mm=1000*np.ptp(kh) if len(kh) else 0.,back_occlusion=coverage,
                  crossing_hidden=bool(len(hits(knot,xyz+back*.008,back))),cross_to_centre_mm=1000*np.linalg.norm(xyz-knot.vertices[np.unique(knot.faces)].mean(0)),
                  axis_skull_clear_mm=line['axis_skull_clear_mm'])
print(json.dumps(out,indent=2))
