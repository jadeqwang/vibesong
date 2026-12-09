"""Verify the coincident panel edges and measure first-segment tangent departure."""
from collections import defaultdict
import json
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import cKDTree
from shirtparts import load, BODY, SLEEVE
from xmg_rig import Rig

def armhole(points, faces, panels):
    keys = np.round(points,6)
    def edges(selected):
        edges = set()
        for tri in faces[selected]:
            for i,j in zip(tri,np.roll(tri,-1)):
                edges.add(tuple(sorted((tuple(keys[i]),tuple(keys[j])))))
        return edges
    result=defaultdict(set)
    for a,b in edges(panels==0) & edges(panels==1):
        result[a].add(b)
        result[b].add(a)
    return result

def measure(tag):
    playing=tag.endswith('g')
    source='../astra_max3/build/am59.glb' if playing else '../opus_max4/build/om42a.glb'
    _,P,F,L=load(source)
    oldpart=np.select([np.isin(L[F[:,0]],BODY),np.isin(L[F[:,0]],SLEEVE)],[0,1],2)
    old=armhole(P,F,oldpart)
    rig=Rig('build/'+tag+'.glb',meshes=['MaxShirt'])
    m=rig.M['MaxShirt'];P=m['P'];F=m['F']
    panels=np.load('tmp/sleeve_'+tag+'_panels.npy')
    # Evaluate rest edge directions at the four underarm departures. The
    # incident segment still follows the old edge; only the outgoing one changes.
    seam=armhole(P.astype(np.float32),F,panels);angles=[]
    for point,neighbors in seam.items():
        if point not in old or not (old[point]&neighbors):continue
        before=old[point]-neighbors;after=neighbors-old[point]
        if len(before)!=1 or len(after)!=1:continue
        a=np.array(before.pop())-point;b=np.array(after.pop())-point
        cos=np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b))
        angles.append(float(np.degrees(np.arccos(np.clip(cos,-1,1)))))
    ids=[np.unique(F[panels==i]) for i in (0,1)]
    a,b=ids
    d,match=cKDTree(P[a]).query(P[b])
    sl=b[d<2e-7];body=a[match[d<2e-7]]
    poses=[json.loads(Path('../astra_body/audit/ab2/body_cam.json').read_text())[0]['pose']]
    if playing:poses.append(json.loads(Path('../astra_max3/build/am59_pose.json').read_text())['pose'])
    gaps=[]
    for pose in poses:
        X=rig.skin('MaxShirt',pose)
        gaps.append(float(np.linalg.norm(X[sl]-X[body],axis=1).max()*1e6))
    result=dict(corresponding_panel_vertices=len(sl),posed_max_gap_microns=gaps,
                departure_angles_deg=sorted(angles))
    Path('audit/sleeve_'+tag+'_weld.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':
    for tag in sys.argv[1:]:measure(tag)
