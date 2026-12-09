"""Place rigid pencils with fixed front/left-profile image angles.
Search crossings within the bun; use actual surface ray intersections and
reject axes too near the skull. Rapier checks the final polyhedra separately.
"""
import json, sys
import numpy as np
import trimesh
from scipy.spatial import cKDTree
from lib3d import cams, CORE, GLB, load_mesh
from pencil_fit import P, OWN

h=np.load(sys.argv[1]); out=sys.argv[2]
hair=trimesh.Trimesh(h['V'],h['F'],process=False)
bv,bf=load_mesh(GLB(CORE),'Body'); bf=bf[bv[bf][:,:,1].min(1)>1.25]
head=trimesh.Trimesh(bv,bf,process=False)
# Sample every head triangle at <=2 mm edge spacing. A vertex-only tree
# misses broad posterior triangles and gave a false blue-pencil clearance.
tri=bv[bf]; longest=np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=2).max(1)
sub=np.maximum(1,np.ceil(longest/.002).astype(int)); pieces=[]; normals=[]
for n in np.unique(sub):
    q=tri[sub==n]; normal=head.face_normals[sub==n]
    for i in range(n+1):
        for j in range(n+1-i):
            pieces.append(q[:,0]+(q[:,1]-q[:,0])*i/n+(q[:,2]-q[:,0])*j/n)
            normals.append(normal)
samples=np.concatenate(pieces); sample_normals=np.concatenate(normals)
skull=cKDTree(samples)
scale=1.25
length=.1939*scale
cols=['pink','blue']
def axis(front,profile):
    planes=[]
    for v,theta in [('head_front',front),('head_profile_l',profile)]:
        c=cams.cam(v); planes.append(c.x+np.tan(np.radians(theta))*c.y)
    d=np.cross(*planes); return d/np.linalg.norm(d)*-np.sign(d[1])
ds=[axis(44.,16.5),axis(-44.,-24.6)]
# Straight line cap height and cap-to-tip distance are independent of the
# ray material. Sample crossings in bulk, use the same rays for all cap heights.
options=[]
top=h['V'][:,1].max()
for col,d in zip(cols,ds):
    yy,zz=np.meshgrid(np.linspace(1.584,1.620,25),np.linspace(-.139,-.047,47))
    crosses=np.c_[np.zeros(yy.size),yy.ravel(),zz.ravel()]
    locations=[]; ray_ids=[]
    for start in range(0,len(crosses),12):
        batch=crosses[start:start+12]
        hit,idx,_=hair.ray.intersects_location(batch-.21*d,np.tile(d,(len(batch),1)))
        locations.extend(hit)
        ray_ids.extend(idx+start)
    ray=np.asarray(ray_ids)
    t=(np.asarray(locations)-crosses[ray])@d
    candidates=[]
    for i,cross in enumerate(crosses):
        hits=np.sort(t[ray==i])
        if len(hits)<2 or hits[0]>-.024 or hits[-1]<.018: continue
        for capy in np.arange(1.688,1.708,.002):
            cap=cross+d*(capy-cross[1])/d[1]; tip=cap+d*length
            ts=(cap-cross)@d
            tin=hits[0]-ts; tout=hits[-1]-ts; tipout=length-tout
            if not (.042 < tin < .142 and tout-tin>.058 and .008<tipout<.053): continue
            pts=cap+np.linspace(0,length,37)[:,None]*d
            dist,nearest=skull.query(pts)
            signed=dist*np.sign(((pts-samples[nearest])*sample_normals[nearest]).sum(1))
            if signed.min()<.009: continue
            # Keep caps above the visible front coil (about 23 mm), near the
            # painted horizontal positions, with visible wood below the back.
            cost=((capy-(top+(.020 if col=='pink' else .015)))/.005)**2
            cost+=((tipout-.016)/.014)**2
            cost+=((cross[1]-1.600)/.011)**2
            for v,w in [('front',1.),('back',.6),('profile_l',1.6)]:
                c=cams.cam('head_'+v); target=P[v][OWN[v][col][0]][0]
                cost+=w*((c.project(cap)[0][0,0]-target)/32)**2
            # Place the pencils at the front base of the coil in profile.
            cost+=((cross[2]-(-.086 if col=='pink' else -.080))/.016)**2
            candidates.append((cost,cap,tip,tin,tout,cross))
    options.append(sorted(candidates,key=lambda item:item[0])[:1600])
if any(not q for q in options): raise RuntimeError('no feasible ray')
best=None
for a in options[0]:
    if best and a[0]>best[0]: break
    for b in options[1]:
        cost=a[0]+b[0]
        if best and cost>best[0]: break
        s=np.linalg.lstsq(np.array([ds[0],-ds[1]]).T,b[1]-a[1],rcond=None)[0]
        gap=np.linalg.norm(a[1]+s[0]*ds[0]-b[1]-s[1]*ds[1])
        if not .0125<gap<.023 or any(not e[3]+.018<sj<e[4]-.014 for sj,e in zip(s,[a,b])): continue
        cost+=((gap-.015)/.007)**2
        if best is None or cost<best[0]: best=cost,a,b,gap,s
if best is None: raise RuntimeError('no feasible pair')
cost,*_,gap,ss=best
answer={'axis_gap_mm':gap*1000}
for j,(col,e,d) in enumerate(zip(cols,best[1:3],ds)):
    _,cap,tip,tin,tout,_=e
    pts=cap+np.linspace(0,length,81)[:,None]*d
    cp,dist,tri=trimesh.proximity.closest_point(head,pts)
    clearance=np.min(np.sign(((pts-cp)*head.face_normals[tri]).sum(1))*dist)
    answer[col]=dict(scale=scale,cap=cap.tolist(),tip=tip.tolist(),dir=d.tolist(),length_m=length,
        first_hit_m=tin,last_hit_m=tout,cross_at_m=ss[j],cross_xyz=(cap+ss[j]*d).tolist(),
        tip_out_mm=1000*(length-tout),span_in_hair_mm=1000*(tout-tin),axis_skull_clear_mm=clearance*1000)
json.dump(answer,open(out,'w'),indent=2)
print(json.dumps(answer,indent=1))
