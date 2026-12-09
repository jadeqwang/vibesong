"""Raise the pink cap along its axis and move the pink line towards the crown.
Measure the crossing, parity and occupied intervals on the final mesh."""
import sys,json,numpy as np,trimesh
from lib3d import GLB,CORE,load_mesh
h=np.load(sys.argv[1]); p=json.load(open(sys.argv[2])); mesh=trimesh.Trimesh(h['V'],h['F'],process=False)
g=GLB(CORE); v,f=load_mesh(g,'Body'); head=trimesh.Trimesh(v,f[v[f][:,:,1].min(1)>1.25],process=False)
colors=['pink','blue'];ds=[np.array(p[c]['dir']) for c in colors]
p['pink']['cap']=(np.array(p['pink']['cap'])-.011*ds[0]+[0,0,.011]).tolist()
caps=[np.array(p[c]['cap']) for c in colors]
ss=np.linalg.lstsq(np.column_stack([ds[0],-ds[1]]),caps[1]-caps[0],rcond=None)[0]
crosses=[cap+s*d for cap,s,d in zip(caps,ss,ds)]
p['axis_gap_mm']=1000*np.linalg.norm(crosses[1]-crosses[0])
for j,(name,cap,d,cross) in enumerate(zip(colors,caps,ds,crosses)):
    pen=p[name];length=pen['length_m']
    hits=np.sort((mesh.ray.intersects_location([cap],[d])[0]-cap)@d)
    points=cap+np.linspace(0,length,151)[:,None]*d
    close,dist,tri=trimesh.proximity.closest_point(head,points)
    clr=(np.sign(((points-close)*head.face_normals[tri]).sum(1))*dist).min()
    pairs=hits[:len(hits)//2*2].reshape(-1,2)
    pen.update(tip=(cap+length*d).tolist(),cross_at_m=ss[j],cross_xyz=cross.tolist(),
        first_hit_m=hits[0],last_hit_m=hits[-1],tip_out_mm=1000*(length-hits[-1]),
        span_in_hair_mm=1000*(hits[-1]-hits[0]),occupied_mm=1000*np.diff(pairs,axis=1).sum(),
        cross_inside=bool((hits<ss[j]).sum()%2),axis_skull_clear_mm=1000*clr,ray_hits_m=hits.tolist())
    print(name,'cross inside',pen['cross_inside'],'clear',clr,'tip out',pen['tip_out_mm'])
json.dump(p,open(sys.argv[3],'w'),indent=1)
