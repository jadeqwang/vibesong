"""Retain f's frontal hair surface and carry the gathered rear scalp into a full knot."""
import argparse
from pathlib import Path
import json
import sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from hair_geometry import join, subset
from lib3d import cams
from sweeps import comb, back_turns
sys.path.append('../3d_astra_f')
from sculpt import transport, smooth

parser=argparse.ArgumentParser()
parser.add_argument('--output',default='out/hair_h.npz')
p=parser.parse_args()
f=dict(np.load('../3d_astra_f/out/hair_f.npz'))
src=np.load('../3d_opus_g/out/src_f.npy')
g=np.load('../3d_opus_g/keep_lo/hair_g.npz')
gs=np.load('../3d_opus_g/keep_lo/hair_g_src.npy')
front=cams.cam('head_front').z

def core(v,_):
    x,y,z=v.T
    bulge=smooth((y-1.503)/.104)
    top=smooth((y-1.587)/.063)
    # Grow the side shoulders below the crest. Keep the lower seat where f interlocks.
    return np.c_[x*(1+.12*bulge),y+(.008+.012*np.exp(-(x/.040)**2))*top,z-.004*bulge-.004*top+.22*np.maximum(-.090-z,0)]

def gather(v,_):
    x,y,z=v.T
    return v+np.c_[np.zeros_like(x),.009*np.exp(-((z+.056)/.033)**2)
                    *smooth((y-1.551)/.067)*np.exp(-(abs(x)/.068)**4),np.zeros_like(z)]

def fringe(v,_):
    x,y,z=v.T
    # The frontal face and the arc stay at f's height. Lace the posterior
    # border into the rear wrap without changing their frontal coordinates.
    depth=.025*smooth((-.018-z)/.045)
    depth += smooth((y-1.629)/.035)*(.001+.057*smooth((x+.038)/.071))
    pos=v-depth[:,None]*front
    pos[:,0]*=.976
    return pos

def outline_loop(v,_):
    x,y,z=v.T
    # Give the loose strand some depth in profile while keeping its front arc.
    depth=.002+.072*smooth((x+.038)/.071)
    pos=v-depth[:,None]*front
    pos[:,0]*=.976
    return pos

faces=f['F']
edges=coo_matrix((np.ones(2*len(faces)),(np.r_[faces[:,0],faces[:,1]],np.r_[faces[:,1],faces[:,2]])),shape=(len(src),len(src)))
_,labels=connected_components(edges,directed=False)
outline=np.isin(labels,np.unique(labels[(src==4)&(f['V'][:,1]>1.675)]))&(src==4)
transport(f,src==0,core,{})
transport(f,np.isin(src,[2,3]),gather,{})
transport(f,(src==4)&~outline,fringe,{})
transport(f,outline,outline_loop,{})
def part(mask): return subset(f,faces[mask[faces].all(1)])
h=part(src==0)
marks=[('core',len(h['V']))]
# The original generated scalp and face-framing locks share a boundary.
# Keep every face, including all triangles that cross those two labels.
front_or_scalp=np.isin(src[faces],[1,2]).all(1)
source_edges=(src[faces].min(1)==1)&(src[faces].max(1)==2)
assert source_edges.sum()==782

# Give posterior scalp triangles g's strand-aligned UVs. The complete front
# triangles retain f's painted atlas and their original tangent and normal.
scalp=(src==2)[faces].all(1)
rear=scalp&(f['V'][faces,2].mean(1)<-.012)
h=join(h,subset(f,faces[front_or_scalp&~rear])); marks.append(('front_scalp',len(h['V'])))
u=f['UV'].copy()
assert len(u[src==2])==len(g['UV'][gs==2])
u[src==2]=g['UV'][gs==2]
h=join(h,subset({**f,'UV':u},faces[rear])); marks.append(('rear_scalp',len(h['V'])))
h=join(h,part(src==3)); marks.append(('src3',len(h['V'])))
h=comb(h); marks.append(('shoulder_comb',len(h['V'])))
h=join(h,part(src==4)); marks.append(('crest',len(h['V'])))
h=back_turns(h); marks.append(('back_turns',len(h['V'])))
np.savez(p.output,**h)
Path(p.output.replace('.npz','_parts.json')).write_text(json.dumps(marks))
k=h['V'][h['region']==4].mean(0)
Path(p.output.replace('.npz','_knot.json')).write_text(json.dumps(dict(tilt=0,cy=float(k[1]),cz=float(k[2])),indent=2))
