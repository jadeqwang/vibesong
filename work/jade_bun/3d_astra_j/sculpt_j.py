"""Use the b strand surface for the gathered scalp, and retain i's frontal locks, tuft, closed core and rear wraps."""
from pathlib import Path
import json
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from hair_geometry import unit,join,subset
import trimesh
from nape import finish_nape
from rear_finish import tuck_under_knot,neck_wisps
from wisps import add_wisps
from profile_coil import coil
from lib3d import cams

def smooth(lo,hi,x):
    t=np.clip((x-lo)/(hi-lo),0,1)
    return t*t*(3-2*t)

def move(h,positions):
    """Reframe only the changed vertices. UV seams keep the source normal orientation."""
    edited=np.linalg.norm(positions-h['V'],axis=1)>1e-8
    n=trimesh.Trimesh(positions,h['F'],process=False).vertex_normals.copy()
    n*=np.sign((n*h['N']).sum(1,keepdims=True)+1e-9)
    h['N'][edited]=n[edited]
    h['flow'][edited]=unit(h['flow'][edited]-n[edited]*(n[edited]*h['flow'][edited]).sum(1,keepdims=True))
    h['V']=positions

i=dict(np.load('../3d_opus_i/out/hair_i.npz'))
b=dict(np.load('../3d_astra/out/hair_final.npz'))
f=i['F']
knot=subset(i,f[(i['region'][f]==4).all(1)])
x,y,z=knot['V'].T.copy()
v=knot['V'].copy()
v += (.031-.10*(z+.118))[:,None]*cams.cam('head_front').z
v[:,1]+=.030*(1-smooth(1.518,1.675,y))
v[:,0]*=1+.045*(1-smooth(1.630,1.675,y))
# b exposes one outer loop in profile. Seat i's loops just beneath
# that contour, leaving the middle rear wrap proud of the whorl.
bv=b['V'][b['region']==2]
levels=np.linspace(1.542,1.677,65)
def back_edge(vertices,yq):
    return np.percentile(vertices[np.argsort(abs(vertices[:,1]-yq))[:360],2],3)
target=np.array([back_edge(bv,level)-.003 for level in levels])
current=np.array([back_edge(v,level) for level in levels])
adjust=np.interp(v[:,1],levels,gaussian_filter1d(target-current,2))
rear=smooth(-.055,-.113,v[:,2])
v[:,2]+=adjust*(.52+.48*rear)
v[:,2]-=.008*rear*np.exp(-(v[:,0]/.042)**4)
v[:,0]*=1-.14*(1-smooth(-.098,-.14,v[:,2]))*(1-smooth(1.65,1.678,v[:,1]))
# Let the back winding descend a little into the gathered hair again.
v[:,1]-=.007*rear*(1-smooth(1.56,1.63,v[:,1]))
# Preserve i's coherent rear whorl and all of its winding bands. Translate
# that rear face as a unit, with a smooth join to the upper frontal tuft.
posterior=smooth(-.105,-.153,z)
rear_pose=knot['V']+np.array([0,.017,.033])
v=v*(1-posterior[:,None])+rear_pose*posterior[:,None]
kn=knot['N'].copy(); kf=knot['flow'].copy()
move(knot,v)
knot['N']=unit(knot['N']*(1-posterior[:,None])+kn*posterior[:,None])
knot['flow']=unit(knot['flow']*(1-posterior[:,None])+kf*posterior[:,None])
# Keep b's scalp and its shared ear/nape boundary intact. Restore i front
# vertices by atlas ID. The repeated temple-lock coordinates are matched in
# their original vertex order, including the two rails with matching UVs.
f=b['F']
scalp=subset(b,f[(b['region'][f]!=2).all(1)])
v=scalp['V'].copy()
x,y,z=v.T.copy()
idx=np.where((i['region']==1)&(np.arange(len(i['V']))<108141)&(np.arange(len(i['V']))>=53924))[0]
dist,j=cKDTree(i['UV'][idx]).query(scalp['UV'])
paired=(dist<1e-9)&(np.linalg.norm(i['V'][idx[j]]-v,axis=1)<.026)&(scalp['region']==1)
mapping=idx[j]
bi=np.flatnonzero(scalp['region']==3)
ii=np.flatnonzero(i['region']==3)
cursor=0
for vert in ii:
    while cursor<len(bi) and not np.array_equal(scalp['UV'][bi[cursor]],i['UV'][vert]):
        cursor+=1
    if cursor==len(bi): raise ValueError('Temple UV correspondence failed')
    mapping[bi[cursor]]=vert; paired[bi[cursor]]=True
    cursor+=1
front=smooth(.014,.047,z)*paired
v+=(i['V'][mapping]-v)*front[:,None]
# Carry the face-framing lock back to b's profile in depth while holding
# every frontal projected coordinate of the two i cheek sections.
axis=cams.cam('head_front').z
cheek=(scalp['region']==3)*smooth(.034,.065,abs(x))*(1-smooth(1.48,1.54,y))
v+=cheek[:,None]*(((scalp['V']-v)@axis)[:,None])*axis

back=smooth(.035,-.060,z)
v[:,1]-=.012*smooth(1.560,1.658,y)*back
v[:,2]+=.009*smooth(-.024,-.101,z)*(1-smooth(1.566,1.63,y))
v[:,0]*=1-.045*back*smooth(1.492,1.545,y)
ear=smooth(.058,.085,abs(x))*np.exp(-((z+.009)/.027)**4)*(1-smooth(1.48,1.509,y))
v[:,1]+=.0025*ear
nape=smooth(-.018,-.065,z)*(1-smooth(1.434,1.470,y))
v[:,1]+=.004*nape
v[:,0]*=1-.08*nape
v[:,2]+=.003*nape
old_n=scalp["N"].copy()
move(scalp,v)
scalp["N"]=unit(.80*old_n+.20*scalp["N"])
take=front>.999
scalp['N'][take]=i['N'][mapping[take]]
scalp['flow'][take]=i['flow'][mapping[take]]
scalp=finish_nape(scalp)
# Turn the lowest irregular tips toward the neck along a shallow U. Short
# variations remain in the hem; long isolated triangles tuck under it.
p=scalp['V'].copy()
x,y,z=p.T.copy()
hem=1.410+.020*np.minimum(abs(x)/.068,1.3)**1.7+.0017*np.sin(210*x+.4)
below=np.maximum(hem+.006-y,0)
blend=smooth(.005,-.016,z)*(1-smooth(.067,.084,abs(x)))
lift=blend*(below-.0048*np.tanh(below/.0048))
p[:,1]+=lift
p[:,2]+=.49*lift
p[:,0]-=.15*lift*np.sign(x)
old_n=scalp['N'].copy()
move(scalp,p)
scalp['N']=unit(.75*old_n+.25*scalp['N'])

# The face-facing rolled whorl rounds off the sticks visible in the first
# study. Its back is tucked into i's closed ball beneath the rear wraps.
whorl=subset(b,f[(b['region'][f]==2).all(1)])
v=whorl['V'].copy()
x,y,z=v.T.copy()
v[:,0]=x*1.015
v[:,1]=1.609+.99*(y-1.606)
v[:,2]=-.080+1.02*(z+.078)-.002*smooth(1.605,1.673,y)
outer=smooth(-.061,-.020,z)*smooth(1.625,1.670,y)
v[:,2]-=.008*outer
v[:,1]-=.006*outer
whorl['region'][:]=4
whorl["V"]=v  # The original welded normals keep this gently bent coil smooth.
gathered=add_wisps(coil(join(knot,whorl)))
gathered=tuck_under_knot(gathered,knot)
# Pull the rear projection in around its attachment, holding the XY shape
# of the knot fixed. The two side turns remain visible in profile.
gp=gathered['V']
gp[:,2]+=.10*np.maximum(-.049-gp[:,2],0)
h=join(gathered,neck_wisps(scalp))
np.savez('tmp/hair_j_ready.npz',**h)
Path('tmp/hair_j_ready.npz').replace('out/hair_j.npz')
kc=h['V'][h['region']==4].mean(0)
Path('out/hair_j_knot.json').write_text(json.dumps(dict(tilt=0,cy=kc[1],cz=kc[2])))
